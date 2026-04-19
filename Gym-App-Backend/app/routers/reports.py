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
    current_user: dict = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Detailed analytics for Admin: MRR, Churn Rate, and Peak Attendance."""
    
    # 1. MRR Calculation (Sum of all active membership amounts)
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
        "monthly_recurring_revenue": round(mrr, 2),
        "churn_rate": f"{round(churn, 2)}%",
        "peak_attendance": [{"hour": f"{h['_id']}:00", "count": h['count']} for h in attendance]
    }


@router.get("/admin/revenue-report")
async def get_revenue_report(
    format: str = Query("csv", description="Export format: csv or pdf"),
    start_date: str = Query(None, description="Start date YYYY-MM-DD"),
    end_date: str = Query(None, description="End date YYYY-MM-DD"),
    current_user: dict = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Generate revenue report for gym payments."""
    # Parse dates
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else datetime.utcnow() - timedelta(days=30)
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.utcnow()

    # Get payments in date range
    payments = await db.payments.find({
        "created_at": {"$gte": start, "$lte": end}
    }).sort("created_at", -1).to_list(length=None)

    filename = f"revenue_report_{start.strftime('%Y%m%d')}_{end.strftime('%Y%m%d')}"

    if format.lower() == "pdf":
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

    # CSV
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
    format: str = Query("csv", description="Export format: csv or pdf"),
    start_date: str = Query(None, description="Start date YYYY-MM-DD"),
    end_date: str = Query(None, description="End date YYYY-MM-DD"),
    current_user: dict = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Generate attendance report."""
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else datetime.utcnow() - timedelta(days=30)
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.utcnow()

    attendances = await db.attendance.find({
        "timestamp": {"$gte": start, "$lte": end}
    }).sort("timestamp", -1).to_list(length=None)

    filename = f"attendance_report_{start.strftime('%Y%m%d')}_{end.strftime('%Y%m%d')}"

    if format.lower() == "pdf":
        if not PDF_AVAILABLE:
            raise HTTPException(status_code=500, detail="PDF generation not available. Install reportlab.")

        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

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
            headers={"Content-Disposition": f"attachment; filename={filename}.pdf"}
        )

    # CSV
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

        writer.writerow([
            date_str,
            time_str,
            str(att.get("member_id", ""))
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}.csv"}
    )