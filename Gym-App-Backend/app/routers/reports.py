import csv
import io
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from app.core.database import get_database
from app.models import User
from app.utils.dependencies import get_current_user, require_role
from bson import ObjectId

# For PDF generation
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

router = APIRouter(prefix="/api", tags=["Reports & Analytics"])


@router.get("/progress/member-report")
async def get_member_report(
    start_date: str | None = Query(None, description="Start date YYYY-MM-DD"),
    end_date: str | None = Query(None, description="End date YYYY-MM-DD"),
    current_user: User = Depends(get_current_user),
    db=Depends(get_database),
):
    """JSON progress summary for the logged-in member (frontend-friendly)."""
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else datetime.utcnow() - timedelta(days=30)
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.utcnow()

    user_id = ObjectId(str(current_user.id))
    logs = await db.exercise_progress.find(
        {"member_id": user_id, "timestamp": {"$gte": start, "$lte": end}}
    ).sort("timestamp", -1).to_list(length=5000)

    total_logs = len(logs)
    completed_logs = sum(1 for l in logs if l.get("status") == "completed")

    # Favorite exercises by frequency.
    freq: dict[str, int] = {}
    for l in logs:
        name = l.get("exercise_name") or "Unknown"
        freq[name] = freq.get(name, 0) + 1
    favorite_exercises = [k for k, _ in sorted(freq.items(), key=lambda kv: kv[1], reverse=True)[:5]]

    progress_summary = f"Logged {total_logs} exercise entries from {start.date()} to {end.date()}."
    return {
        "total_workouts": total_logs,
        "completed_workouts": completed_logs,
        "average_duration": 0,
        "favorite_exercises": favorite_exercises,
        "progress_summary": progress_summary,
    }

@router.get("/progress/export")
async def export_workout_history(
    format: str = Query("csv", description="Export format: csv or pdf"),
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Generates a downloadable CSV or PDF file of the logged-in member's workout history."""
    # Identify user from token
    user_id_str = str(current_user.id)

    if not user_id_str:
        raise HTTPException(status_code=401, detail="User identification failed.")

    # Prepare query (handle both string and ObjectId)
    query = {"member_id": user_id_str}
    if ObjectId.is_valid(user_id_str):
        query = {"$or": [{"member_id": user_id_str}, {"member_id": ObjectId(user_id_str)}]}

    # Fetch all progress logs for this member
    cursor = db.exercise_progress.find(query).sort("timestamp", -1)
    logs = await cursor.to_list(length=5000)

    filename = f"workout_history_{datetime.now().strftime('%Y%m%d')}"

    if format.lower() == "pdf":
        if not PDF_AVAILABLE:
            raise HTTPException(status_code=500, detail="PDF generation not available. Install reportlab.")

        # Generate PDF
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 50, "Workout History Report")
        c.setFont("Helvetica", 12)
        c.drawString(100, height - 70, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        c.drawString(100, height - 90, f"Member: {current_user.name}")

        # Headers
        y = height - 120
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Date")
        c.drawString(120, y, "Time")
        c.drawString(180, y, "Exercise")
        c.drawString(280, y, "Status")
        c.drawString(350, y, "Sets")
        c.drawString(400, y, "Reps")
        c.drawString(450, y, "Weight")

        y -= 20
        c.setFont("Helvetica", 9)

        if not logs:
            c.drawString(50, y, "No workout history found.")
        else:
            for log in logs:
                if y < 50:  # New page if needed
                    c.showPage()
                    y = height - 50

                ts = log.get("timestamp")
                if isinstance(ts, datetime):
                    date_str = ts.strftime("%Y-%m-%d")
                    time_str = ts.strftime("%H:%M:%S")
                elif isinstance(ts, str):
                    parts = ts.split("T") if "T" in ts else [ts, ""]
                    date_str = parts[0]
                    time_str = parts[1].split(".")[0] if len(parts) > 1 else ""
                else:
                    date_str = str(ts)
                    time_str = ""

                c.drawString(50, y, date_str)
                c.drawString(120, y, time_str)
                c.drawString(180, y, log.get("exercise_name", "N/A")[:20])
                c.drawString(280, y, log.get("status", ""))
                c.drawString(350, y, str(log.get("sets", "")))
                c.drawString(400, y, str(log.get("reps", "")))
                c.drawString(450, y, str(log.get("weight", "")))
                y -= 15

        c.save()
        buffer.seek(0)
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}.pdf"}
        )

    # Default to CSV
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Time", "Routine ID", "Exercise", "Status", "Sets", "Reps", "Weight"])

    if not logs:
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}.csv"}
        )

    for log in logs:
        ts = log.get("timestamp")
        if isinstance(ts, datetime):
            date_str = ts.strftime("%Y-%m-%d")
            time_str = ts.strftime("%H:%M:%S")
        elif isinstance(ts, str):
            parts = ts.split("T") if "T" in ts else [ts, ""]
            date_str = parts[0]
            time_str = parts[1].split(".")[0] if len(parts) > 1 else ""
        else:
            date_str = str(ts)
            time_str = ""

        writer.writerow([
            date_str,
            time_str,
            str(log.get("routine_id")),
            log.get("exercise_name", "N/A"),
            log.get("status"),
            log.get("sets"),
            log.get("reps"),
            log.get("weight", "")
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}.csv"}
    )

@router.get("/admin/financial-reports")
async def get_admin_financial_reports(
    start_date: str | None = Query(None, description="Start date YYYY-MM-DD"),
    end_date: str | None = Query(None, description="End date YYYY-MM-DD"),
    current_user: dict = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """JSON financial analytics (frontend-friendly)."""
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else datetime.utcnow() - timedelta(days=30)
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.utcnow()
    
    # Total revenue in period
    payments = await db.payments.find({"created_at": {"$gte": start, "$lte": end}}).to_list(length=None)
    total_revenue = float(sum(p.get("amount", 0) for p in payments))

    # New members in period
    new_members = await db.users.count_documents({"role": "member", "created_at": {"$gte": start, "$lte": end}})

    # Active subscriptions
    active_subscriptions = await db.subscriptions.count_documents({"status": "active"})

    avg_subscription_value = (total_revenue / active_subscriptions) if active_subscriptions > 0 else 0.0

    # Backwards-compatible MRR (Sum of all active membership amounts)
    pipeline_mrr = [
        {"$match": {"membership_plan.is_active": True}},
        {"$group": {"_id": None, "total": {"$sum": "$membership_plan.amount"}}}
    ]
    mrr_result = await db.users.aggregate(pipeline_mrr).to_list(1)
    mrr = mrr_result[0]["total"] if mrr_result else 0

    # 2. Churn Rate (Inactive Members / Total Members)
    total_members = await db.users.count_documents({"role": "member"})
    inactive = await db.users.count_documents({"role": "member", "membership_plan.is_active": {"$ne": True}})
    churn = (inactive / total_members * 100) if total_members > 0 else 0

    # 3. Peak Attendance Hours
    pipeline_peak = [
        {"$match": {"timestamp": {"$exists": True}}},
        {"$project": {"hour": {"$hour": {"$toDate": "$timestamp"}}}},
        {"$group": {"_id": "$hour", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    attendance = await db.attendance.aggregate(pipeline_peak).to_list(24)
    
    return {
        # Frontend expected keys
        "total_revenue": round(total_revenue, 2),
        "new_members": int(new_members),
        "active_subscriptions": int(active_subscriptions),
        "avg_subscription_value": round(avg_subscription_value, 2),
        "churn_rate": round(churn, 2),
        # Extra keys kept for existing consumers
        "monthly_recurring_revenue": round(mrr, 2),
        "peak_attendance": [{"hour": f"{h['_id']}:00", "count": h["count"]} for h in attendance],
        "period": {"start_date": start.strftime("%Y-%m-%d"), "end_date": end.strftime("%Y-%m-%d")},
    }


@router.get("/admin/revenue-report")
async def get_revenue_report(
    period: str | None = Query(None, description="daily/weekly/monthly/yearly (JSON mode)"),
    format: str | None = Query(None, description="Export format: csv or pdf"),
    start_date: str = Query(None, description="Start date YYYY-MM-DD"),
    end_date: str = Query(None, description="End date YYYY-MM-DD"),
    current_user: dict = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Generate revenue report (JSON series or CSV/PDF export)."""
    # Parse dates
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else datetime.utcnow() - timedelta(days=30)
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.utcnow()

    # Get payments in date range
    payments = await db.payments.find({
        "created_at": {"$gte": start, "$lte": end}
    }).sort("created_at", -1).to_list(length=None)

    if period:
        period = period.lower()
        buckets: dict[str, float] = {}
        for p in payments:
            ts = p.get("created_at")
            if not isinstance(ts, datetime):
                continue
            if period == "daily":
                label = ts.strftime("%Y-%m-%d")
            elif period == "weekly":
                label = f"{ts.strftime('%Y')}-W{ts.isocalendar().week:02d}"
            elif period == "monthly":
                label = ts.strftime("%Y-%m")
            elif period == "yearly":
                label = ts.strftime("%Y")
            else:
                raise HTTPException(status_code=400, detail="Invalid period")
            buckets[label] = buckets.get(label, 0.0) + float(p.get("amount", 0))

        labels = sorted(buckets.keys())
        revenue = [round(buckets[l], 2) for l in labels]
        return {"revenue": revenue, "labels": labels}

    filename = f"revenue_report_{start.strftime('%Y%m%d')}_{end.strftime('%Y%m%d')}"

    if (format or "csv").lower() == "pdf":
        if not PDF_AVAILABLE:
            raise HTTPException(status_code=500, detail="PDF generation not available. Install reportlab.")

        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 50, "Revenue Report")
        c.setFont("Helvetica", 12)
        c.drawString(100, height - 70, f"Period: {start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')}")

        total_revenue = sum(p.get("amount", 0) for p in payments)
        c.drawString(100, height - 90, f"Total Revenue: ${total_revenue:.2f}")

        y = height - 120
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Date")
        c.drawString(120, y, "Member")
        c.drawString(220, y, "Amount")
        c.drawString(280, y, "Status")

        y -= 20
        c.setFont("Helvetica", 9)

        for payment in payments:
            if y < 50:
                c.showPage()
                y = height - 50

            date_str = payment.get("created_at", "").strftime("%Y-%m-%d") if isinstance(payment.get("created_at"), datetime) else str(payment.get("created_at", ""))
            member_id = str(payment.get("member_id", ""))
            amount = f"${payment.get('amount', 0):.2f}"
            status = payment.get("payment_status", "")

            c.drawString(50, y, date_str)
            c.drawString(120, y, member_id[:20])
            c.drawString(220, y, amount)
            c.drawString(280, y, status)
            y -= 15

        c.save()
        buffer.seek(0)
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}.pdf"}
        )

    # CSV (default)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Member ID", "Amount", "Status", "Transaction ID"])

    for payment in payments:
        date_str = payment.get("created_at", "").strftime("%Y-%m-%d") if isinstance(payment.get("created_at"), datetime) else str(payment.get("created_at", ""))
        writer.writerow([
            date_str,
            str(payment.get("member_id", "")),
            payment.get("amount", 0),
            payment.get("payment_status", ""),
            payment.get("transaction_id", "")
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}.csv"}
    )


@router.get("/admin/attendance-report")
async def get_attendance_report(
    start_date: str = Query(None, description="Start date YYYY-MM-DD"),
    end_date: str = Query(None, description="End date YYYY-MM-DD"),
    current_user: dict = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """JSON attendance report (frontend-friendly)."""
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else datetime.utcnow() - timedelta(days=30)
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.utcnow()

    attendances = await db.attendance.find({
        "timestamp": {"$gte": start, "$lte": end}
    }).sort("timestamp", -1).to_list(length=None)

    total_members = await db.users.count_documents({"role": "member"})
    checkins_by_member: dict[str, int] = {}
    peak_by_hour: dict[int, int] = {}
    for att in attendances:
        member_id = str(att.get("member_id", ""))
        checkins_by_member[member_id] = checkins_by_member.get(member_id, 0) + 1
        ts = att.get("timestamp")
        if isinstance(ts, datetime):
            peak_by_hour[ts.hour] = peak_by_hour.get(ts.hour, 0) + 1

    peak_hours = [f"{h:02d}:00" for h, _ in sorted(peak_by_hour.items(), key=lambda kv: kv[1], reverse=True)[:3]]

    # Member attendance details (best-effort names)
    details = []
    for member_id, count in sorted(checkins_by_member.items(), key=lambda kv: kv[1], reverse=True)[:200]:
        member_name = "Unknown"
        if ObjectId.is_valid(member_id):
            u = await db.users.find_one({"_id": ObjectId(member_id)}, {"name": 1})
            if u and u.get("name"):
                member_name = u["name"]
        details.append(
            {
                "member_id": member_id,
                "member_name": member_name,
                "attendance_rate": 0,
                "check_ins": count,
            }
        )

    avg_attendance_rate = 0
    if total_members > 0:
        avg_attendance_rate = round(len(attendances) / total_members, 2)

    return {
        "total_members": int(total_members),
        "average_attendance_rate": avg_attendance_rate,
        "peak_hours": peak_hours,
        "member_attendance_details": details,
    }


@router.get("/admin/attendance-export")
async def export_attendance_report(
    format: str = Query("csv", description="Export format: csv or pdf"),
    start_date: str = Query(None, description="Start date YYYY-MM-DD"),
    end_date: str = Query(None, description="End date YYYY-MM-DD"),
    current_user: dict = Depends(require_role("admin")),
    db=Depends(get_database),
):
    """Export attendance report to CSV/PDF."""
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else datetime.utcnow() - timedelta(days=30)
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.utcnow()

    attendances = await db.attendance.find({"timestamp": {"$gte": start, "$lte": end}}).sort("timestamp", -1).to_list(length=None)
    filename = f"attendance_report_{start.strftime('%Y%m%d')}_{end.strftime('%Y%m%d')}"

    if format.lower() == "pdf":
        if not PDF_AVAILABLE:
            raise HTTPException(status_code=500, detail="PDF generation not available. Install reportlab.")

        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        _, height = letter

        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 50, "Attendance Report")
        c.setFont("Helvetica", 12)
        c.drawString(100, height - 70, f"Period: {start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')}")
        c.drawString(100, height - 90, f"Total Check-ins: {len(attendances)}")

        y = height - 120
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Date")
        c.drawString(120, y, "Time")
        c.drawString(180, y, "Member ID")
        y -= 20
        c.setFont("Helvetica", 9)

        for att in attendances:
            if y < 50:
                c.showPage()
                y = height - 50
            ts = att.get("timestamp")
            if isinstance(ts, datetime):
                date_str = ts.strftime("%Y-%m-%d")
                time_str = ts.strftime("%H:%M:%S")
            else:
                date_str = str(ts)
                time_str = ""
            c.drawString(50, y, date_str)
            c.drawString(120, y, time_str)
            c.drawString(180, y, str(att.get("member_id", "")))
            y -= 15

        c.save()
        buffer.seek(0)
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}.pdf"},
        )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Time", "Member ID"])
    for att in attendances:
        ts = att.get("timestamp")
        if isinstance(ts, datetime):
            date_str = ts.strftime("%Y-%m-%d")
            time_str = ts.strftime("%H:%M:%S")
        else:
            date_str = str(ts)
            time_str = ""
        writer.writerow([date_str, time_str, str(att.get("member_id", ""))])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}.csv"},
    )


@router.get("/admin/members-export")
async def export_members(
    format: str = Query("csv", description="Export format: csv or pdf"),
    role: str | None = Query(None),
    current_user: dict = Depends(require_role("admin")),
    db=Depends(get_database),
):
    """Export members/users list (CSV/PDF)."""
    query: dict = {}
    if role:
        query["role"] = role

    users = await db.users.find(query, {"email": 1, "name": 1, "role": 1, "phone_number": 1, "created_at": 1}).sort("created_at", -1).to_list(length=None)
    filename = f"users_{datetime.utcnow().strftime('%Y%m%d')}"

    if format.lower() == "pdf":
        if not PDF_AVAILABLE:
            raise HTTPException(status_code=500, detail="PDF generation not available. Install reportlab.")

        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        _, height = letter
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 50, "Users Export")
        y = height - 80
        c.setFont("Helvetica", 9)
        for u in users:
            if y < 50:
                c.showPage()
                y = height - 50
            c.drawString(50, y, f"{u.get('role','')}\t{u.get('name','')}\t{u.get('email','')}")
            y -= 12
        c.save()
        buffer.seek(0)
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}.pdf"},
        )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Role", "Name", "Email", "Phone", "Created At"])
    for u in users:
        writer.writerow(
            [
                str(u.get("_id", "")),
                u.get("role", ""),
                u.get("name", ""),
                u.get("email", ""),
                u.get("phone_number", ""),
                u.get("created_at", ""),
            ]
        )
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}.csv"},
    )


@router.get("/reports/history")
async def get_report_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db=Depends(get_database),
):
    """
    Placeholder report history endpoint used by the frontend.

    This project streams exports directly and does not persist generated report rows yet.
    """
    return {"reports": [], "total": 0}
