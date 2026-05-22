from __future__ import annotations

import asyncio
import json
import subprocess
import re
import uuid
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Optional

from bson import ObjectId
import requests
from pymongo import MongoClient

from app.core.config import settings


ROOT = Path(__file__).resolve().parent
TOKEN_FILE = ROOT / "token.txt"


@dataclass
class AuthAccount:
    label: str
    role: str
    token: str
    me: dict[str, Any]


def load_token_entries() -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    current_label = ""
    current_role = ""

    for raw_line in TOKEN_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line:
            continue

        label_match = re.match(r"^[^A-Z]*(ADMIN|TRAINER|MEMBER):\s*(.+)$", line)
        if label_match:
            current_role = label_match.group(1).lower()
            current_label = label_match.group(2).strip()
            continue

        if line.startswith("Token:"):
            entries.append(
                {
                    "role": current_role,
                    "label": current_label,
                    "token": line.split("Token:", 1)[1].strip(),
                }
            )

    return entries


def brief_json(data: Any, limit: int = 260) -> str:
    try:
        text = json.dumps(data, default=str, ensure_ascii=True)
    except Exception:
        text = str(data)
    if len(text) > limit:
        return text[: limit - 3] + "..."
    return text


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def log_result(results: list[dict[str, Any]], name: str, resp, expect: Optional[int] = None) -> None:
    status = resp.status_code
    try:
        payload = resp.json()
    except Exception:
        payload = resp.text

    ok = (expect is None and 200 <= status < 300) or (expect == status)
    results.append({"name": name, "status": status, "ok": ok, "payload": payload})
    flag = "PASS" if ok else "FAIL"
    print(f"[{flag}] {name} -> {status} {brief_json(payload)}")


def collection_counts(db, names: list[str]) -> dict[str, int]:
    return {name: db[name].count_documents({}) for name in names}


def wait_for_server(base_url: str, timeout_seconds: int = 60) -> None:
    deadline = time.time() + timeout_seconds
    last_error: Optional[Exception] = None
    while time.time() < deadline:
        try:
            resp = requests.get(f"{base_url}/health", timeout=5)
            if resp.status_code == 200:
                return
        except Exception as exc:  # pragma: no cover - best effort readiness probe
            last_error = exc
        time.sleep(1)
    raise RuntimeError(f"Server did not become ready: {last_error}")


class APIClient:
    def __init__(self, base_url: str, session: requests.Session):
        self.base_url = base_url.rstrip("/")
        self.session = session

    def _url(self, path: str) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            return path
        return f"{self.base_url}{path}"

    def get(self, path: str, **kwargs):
        return self.session.get(self._url(path), **kwargs)

    def post(self, path: str, **kwargs):
        return self.session.post(self._url(path), **kwargs)

    def put(self, path: str, **kwargs):
        return self.session.put(self._url(path), **kwargs)

    def delete(self, path: str, **kwargs):
        return self.session.delete(self._url(path), **kwargs)

    def patch(self, path: str, **kwargs):
        return self.session.patch(self._url(path), **kwargs)


async def main() -> None:
    mongo = MongoClient(
        settings.mongodb_url,
        serverSelectionTimeoutMS=10000,
        connectTimeoutMS=10000,
        socketTimeoutMS=10000,
    )
    db = mongo[settings.database_name]

    print("Collection counts:")
    for name, count in collection_counts(
        db,
        [
            "users",
            "workout_categories",
            "member_workouts",
            "routines_new",
            "exercise_progress",
            "attendance",
            "classes",
            "bookings",
            "availability",
            "payments",
            "subscriptions",
            "messages",
            "notifications",
            "qr_codes",
            "challenges",
        ],
    ).items():
        print(f"  {name}: {count}")

    server_port = 8765
    base_url = f"http://127.0.0.1:{server_port}"
    server_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(server_port),
            "--log-level",
            "warning",
        ],
        cwd=ROOT,
    )
    client = APIClient(base_url, requests.Session())

    try:
        wait_for_server(base_url)
        temp_tag = uuid.uuid4().hex[:8]

        def create_account(role: str, label: str, suffix: str) -> AuthAccount:
            email = f"api-{role}-{temp_tag}-{suffix}@example.com"
            password = f"{role.capitalize()}Pass123!"
            signup_resp = client.post(
                f"{base_url}/auth/signup",
                json={"role": role, "name": label, "email": email, "password": password},
            )
            if signup_resp.status_code not in (200, 201):
                raise RuntimeError(f"Failed to sign up {role} account: {signup_resp.status_code} {brief_json(signup_resp.text)}")

            login_resp = client.post(f"{base_url}/auth/login", json={"email": email, "password": password})
            if login_resp.status_code != 200:
                raise RuntimeError(f"Failed to log in {role} account: {login_resp.status_code} {brief_json(login_resp.text)}")

            token = login_resp.json()["access_token"]
            me_resp = client.get(f"{base_url}/auth/me", headers=auth_headers(token))
            if me_resp.status_code != 200:
                raise RuntimeError(f"Failed to resolve {role} account: {me_resp.status_code} {brief_json(me_resp.text)}")

            return AuthAccount(label=label, role=role, token=token, me=me_resp.json())

        admin = create_account("admin", f"API Admin {temp_tag}", "admin")
        trainer = create_account("trainer", f"API Trainer {temp_tag}", "trainer1")
        trainer2 = create_account("trainer", f"API Trainer2 {temp_tag}", "trainer2")
        member1 = create_account("member", f"API Member1 {temp_tag}", "member1")
        member2 = create_account("member", f"API Member2 {temp_tag}", "member2")

        print("\nResolved accounts:")
        for acc in [admin, trainer, trainer2, member1, member2]:
            print(f"  {acc.role}: {acc.me['name']} ({acc.me['id']})")

        member1_id = member1.me["id"]
        member2_id = member2.me["id"]
        trainer_id = trainer.me["id"]
        admin_id = admin.me["id"]

        original_member1 = db.users.find_one({"_id": ObjectId(member1_id)})
        original_member2 = db.users.find_one({"_id": ObjectId(member2_id)})
        member1_original_assigned = original_member1.get("assigned_trainer") if original_member1 else None
        member2_original_assigned = original_member2.get("assigned_trainer") if original_member2 else None
        member1_original_membership = original_member1.get("membership_plan") if original_member1 else None
        member2_original_membership = original_member2.get("membership_plan") if original_member2 else None

        # The codebase uses both string and ObjectId trainer references in different routes.
        db.users.update_one({"_id": ObjectId(member1_id)}, {"$set": {"assigned_trainer": ObjectId(trainer_id)}})
        db.users.update_one({"_id": ObjectId(member2_id)}, {"$set": {"assigned_trainer": ObjectId(trainer_id)}})

        results: list[dict[str, Any]] = []
        cleanup_ids: dict[str, list[ObjectId]] = {
            "workout_categories": [],
            "classes": [],
            "bookings": [],
            "availability": [],
            "messages": [],
            "notifications": [],
            "payments": [],
            "subscriptions": [],
            "exercise_progress": [],
            "member_workouts": [],
            "routines_new": [],
            "qr_codes": [],
            "attendance": [],
        }

        temp_tag = uuid.uuid4().hex[:8]
        temp_email = f"api-test-{temp_tag}@example.com"
        temp_password = "TestPass123!"

        print("\nRunning API sweep...")

        log_result(results, "GET /", client.get(f"{base_url}/"))
        log_result(results, "GET /health", client.get(f"{base_url}/health"))

        signup_resp = client.post(
            f"{base_url}/auth/signup",
            json={
                "role": "member",
                "name": f"API Test {temp_tag}",
                "email": temp_email,
                "password": temp_password,
            },
        )
        log_result(results, "POST /auth/signup", signup_resp, expect=200)
        temp_user_id = signup_resp.json().get("id") if signup_resp.status_code == 200 else None

        login_resp = client.post(f"{base_url}/auth/login", json={"email": temp_email, "password": temp_password})
        log_result(results, "POST /auth/login", login_resp)
        temp_token = login_resp.json().get("access_token") if login_resp.status_code == 200 else None

        if temp_token:
            log_result(results, "GET /auth/me (temp user)", client.get(f"{base_url}/auth/me", headers=auth_headers(temp_token)))
            log_result(
                results,
                "PATCH /auth/me",
                client.patch(
                    f"{base_url}/auth/me",
                    headers=auth_headers(temp_token),
                    json={
                        "name": f"API Tester {temp_tag}",
                        "phone_number": "5551234567",
                        "profile_picture_url": "https://example.com/avatar.png",
                    },
                ),
            )
            log_result(results, "POST /auth/forgot-password", client.post(f"{base_url}/auth/forgot-password", json={"email": temp_email}))
            log_result(
                results,
                "POST /auth/reset-password (invalid token)",
                client.post(f"{base_url}/auth/reset-password", json={"token": "invalid-token", "new_password": "NewPass123!"}),
                expect=400,
            )
            log_result(
                results,
                "GET /auth/verify-email/{token} (invalid)",
                client.get(f"{base_url}/auth/verify-email/invalid-token"),
                expect=400,
            )
            log_result(results, "DELETE /auth/me", client.delete(f"{base_url}/auth/me", headers=auth_headers(temp_token)))
            log_result(
                results,
                "POST /auth/login (deleted temp user)",
                client.post(f"{base_url}/auth/login", json={"email": temp_email, "password": temp_password}),
                expect=401,
            )

        log_result(
            results,
            "GET /membership/pricing",
            client.get(f"{base_url}/membership/pricing", params={"tier": "premium", "duration": "yearly"}, headers=auth_headers(member1.token)),
        )
        log_result(results, "GET /membership/pricing/all", client.get(f"{base_url}/membership/pricing/all", headers=auth_headers(member1.token)))
        log_result(results, "GET /membership/pricing/compare/{tier}", client.get(f"{base_url}/membership/pricing/compare/elite", headers=auth_headers(member1.token)))
        log_result(
            results,
            "POST /membership/purchase",
            client.post(f"{base_url}/membership/purchase", headers=auth_headers(member1.token), json={"tier": "premium", "duration": "monthly"}),
        )
        log_result(results, "GET /membership/member/{member_id} (self)", client.get(f"{base_url}/membership/member/{member1_id}", headers=auth_headers(member1.token)))
        log_result(results, "GET /membership/member/{member_id} (trainer)", client.get(f"{base_url}/membership/member/{member2_id}", headers=auth_headers(trainer.token)))
        log_result(
            results,
            "PUT /membership/{member_id} (admin)",
            client.put(
                f"{base_url}/membership/{member1_id}",
                headers=auth_headers(admin.token),
                json={"member_id": member1_id, "tier": "elite", "duration": "yearly"},
            ),
        )

        category_resp = client.post(
            f"{base_url}/workout-library/category",
            headers=auth_headers(admin.token),
            json={"name": f"API Test Category {temp_tag}", "description": "Temporary API test category"},
        )
        log_result(results, "POST /workout-library/category", category_resp)
        category_id = category_resp.json().get("id") if category_resp.status_code == 200 else None
        if category_id:
            cleanup_ids["workout_categories"].append(ObjectId(category_id))

        subtype1_id = None
        subtype2_id = None
        exercise1_id = None
        exercise2_id = None

        if category_id:
            subtype1_resp = client.post(
                f"{base_url}/workout-library/category/{category_id}/subtype",
                headers=auth_headers(admin.token),
                json={"name": f"Upper {temp_tag}"},
            )
            log_result(results, "POST /workout-library/category/{category_id}/subtype #1", subtype1_resp)
            subtype1_id = subtype1_resp.json().get("id") if subtype1_resp.status_code == 200 else None

            subtype2_resp = client.post(
                f"{base_url}/workout-library/category/{category_id}/subtype",
                headers=auth_headers(admin.token),
                json={"name": f"Lower {temp_tag}"},
            )
            log_result(results, "POST /workout-library/category/{category_id}/subtype #2", subtype2_resp)
            subtype2_id = subtype2_resp.json().get("id") if subtype2_resp.status_code == 200 else None

            if subtype1_id:
                exercise1_resp = client.post(
                    f"{base_url}/workout-library/category/{category_id}/subtype/{subtype1_id}/exercise",
                    headers=auth_headers(admin.token),
                    json={
                        "name": f"Incline Press {temp_tag}",
                        "description": "Temp exercise",
                        "default_sets": 3,
                        "default_reps": 10,
                        "muscle_groups": ["chest"],
                        "equipment": ["barbell"],
                    },
                )
                log_result(results, "POST /workout-library/category/{category_id}/subtype/{subtype_id}/exercise #1", exercise1_resp)
                exercise1_id = exercise1_resp.json().get("id") if exercise1_resp.status_code == 200 else None

            if subtype2_id:
                exercise2_resp = client.post(
                    f"{base_url}/workout-library/category/{category_id}/subtype/{subtype2_id}/exercise",
                    headers=auth_headers(admin.token),
                    json={
                        "name": f"Row Pull {temp_tag}",
                        "description": "Temp exercise",
                        "default_sets": 4,
                        "default_reps": 12,
                        "muscle_groups": ["back"],
                        "equipment": ["machine"],
                    },
                )
                log_result(results, "POST /workout-library/category/{category_id}/subtype/{subtype_id}/exercise #2", exercise2_resp)
                exercise2_id = exercise2_resp.json().get("id") if exercise2_resp.status_code == 200 else None

            if subtype1_id and exercise1_id:
                log_result(
                    results,
                    "PUT /workout-library/category/{category_id}",
                    client.put(
                        f"{base_url}/workout-library/category/{category_id}",
                        headers=auth_headers(admin.token),
                        json={"name": f"API Test Category {temp_tag} Renamed", "description": "Updated description"},
                    ),
                )
                log_result(
                    results,
                    "PUT /workout-library/category/{category_id}/subtype/{subtype_id}",
                    client.put(
                        f"{base_url}/workout-library/category/{category_id}/subtype/{subtype1_id}",
                        headers=auth_headers(admin.token),
                        json={"name": f"Upper Renamed {temp_tag}"},
                    ),
                )
                log_result(
                    results,
                    "PUT /workout-library/category/{category_id}/subtype/{subtype_id}/exercise/{exercise_id}",
                    client.put(
                        f"{base_url}/workout-library/category/{category_id}/subtype/{subtype1_id}/exercise/{exercise1_id}",
                        headers=auth_headers(admin.token),
                        json={
                            "name": f"Incline Press Updated {temp_tag}",
                            "description": "Updated temp exercise",
                            "default_sets": 5,
                            "default_reps": 8,
                            "muscle_groups": ["chest", "shoulders"],
                            "equipment": ["barbell", "bench"],
                        },
                    ),
                )
                log_result(results, "GET /workout-library/categories", client.get(f"{base_url}/workout-library/categories", headers=auth_headers(member1.token)))
                log_result(results, "GET /workout-library/category/{category_id}", client.get(f"{base_url}/workout-library/category/{category_id}", headers=auth_headers(member1.token)))
                log_result(
                    results,
                    "GET /workout-library/search",
                    client.get(f"{base_url}/workout-library/search", headers=auth_headers(member1.token), params={"q": f"Incline Press Updated {temp_tag}", "limit": 5}),
                )
                log_result(
                    results,
                    "PUT /workout-library/.../media",
                    client.put(
                        f"{base_url}/workout-library/category/{category_id}/subtype/{subtype1_id}/exercise/{exercise1_id}/media",
                        headers=auth_headers(admin.token),
                        files={"file": ("test.png", b"not-a-real-image", "image/png")},
                    ),
                    expect=500,
                )

        today = date.today()
        tomorrow = today + timedelta(days=1)
        next_day = today + timedelta(days=2)

        workout1_id = None
        workout2_id = None
        workout3_id = None

        if category_id and subtype1_id and subtype2_id:
            assign1 = client.post(
                "/member-workouts/assign",
                headers=auth_headers(trainer.token),
                json={
                    "member_id": member2_id,
                    "target_date": today.isoformat(),
                    "category_id": category_id,
                    "subtype_id": subtype1_id,
                    "trainer_notes": "Trainer assignment for API test",
                },
            )
            log_result(results, "POST /member-workouts/assign (trainer)", assign1)
            workout1_id = assign1.json().get("workout_id") if assign1.status_code == 200 else None

            assign2 = client.post(
                "/member-workouts/assign",
                headers=auth_headers(admin.token),
                json={
                    "member_id": member2_id,
                    "target_date": today.isoformat(),
                    "category_id": category_id,
                    "subtype_id": subtype2_id,
                    "trainer_notes": "Admin assignment for API test",
                },
            )
            log_result(results, "POST /member-workouts/assign (admin)", assign2)
            workout2_id = assign2.json().get("workout_id") if assign2.status_code == 200 else None

            self_assign = client.post(
                "/member-workouts/self-assign",
                headers=auth_headers(member2.token),
                json={
                    "target_date": tomorrow.isoformat(),
                    "category_id": category_id,
                    "subtype_id": subtype1_id,
                },
            )
            log_result(results, "POST /member-workouts/self-assign", self_assign)
            workout3_id = self_assign.json().get("workout_id") if self_assign.status_code == 200 else None

            duplicate_self = client.post(
                "/member-workouts/self-assign",
                headers=auth_headers(member2.token),
                json={
                    "target_date": today.isoformat(),
                    "category_id": category_id,
                    "subtype_id": subtype1_id,
                },
            )
            log_result(results, "POST /member-workouts/self-assign (duplicate)", duplicate_self, expect=409)

            log_result(results, "GET /member-workouts/my-workouts (member)", client.get("/member-workouts/my-workouts", headers=auth_headers(member2.token)))
            log_result(results, "GET /member-workouts/my-workouts (trainer)", client.get("/member-workouts/my-workouts", headers=auth_headers(trainer.token)))
            log_result(results, "GET /member-workouts/my-workouts (admin)", client.get("/member-workouts/my-workouts", headers=auth_headers(admin.token)))
            log_result(results, "GET /member-workouts/today (member)", client.get("/member-workouts/today", headers=auth_headers(member2.token)))
            log_result(
                results,
                "GET /member-workouts/today (trainer)",
                client.get("/member-workouts/today", headers=auth_headers(trainer.token), params={"member_id": member2_id}),
            )
            log_result(results, "GET /member-workouts/weekly-overview", client.get("/member-workouts/weekly-overview", headers=auth_headers(member2.token)))
            log_result(results, "GET /member-workouts/pending", client.get("/member-workouts/pending", headers=auth_headers(member2.token)))
            log_result(
                results,
                "GET /member-workouts/calendar",
                client.get("/member-workouts/calendar", headers=auth_headers(member2.token), params={"month": today.strftime("%Y-%m")}),
            )
            log_result(results, "GET /member-workouts/recommendations", client.get("/member-workouts/recommendations", headers=auth_headers(member2.token)))
            log_result(results, "GET /member-workouts/history", client.get("/member-workouts/history", headers=auth_headers(member2.token)))
            log_result(results, "GET /member-workouts/stats", client.get("/member-workouts/stats", headers=auth_headers(member2.token)))
            log_result(results, "GET /member-workouts/assignments", client.get("/member-workouts/assignments", headers=auth_headers(trainer.token)))

            if workout1_id and exercise1_id:
                log_result(results, "GET /member-workouts/{workout_id}", client.get(f"/member-workouts/{workout1_id}", headers=auth_headers(member2.token)))
                log_result(
                    results,
                    "PUT /member-workouts/{workout_id}",
                    client.put(
                        f"/member-workouts/{workout1_id}",
                        headers=auth_headers(trainer.token),
                        json={"target_date": next_day.isoformat(), "trainer_notes": "Updated workout"},
                    ),
                )
                log_result(
                    results,
                    "POST /member-workouts/{workout_id}/exercise/{exercise_id}/set",
                    client.post(
                        f"/member-workouts/{workout1_id}/exercise/{exercise1_id}/set",
                        headers=auth_headers(member2.token),
                        json={"actual_reps": [10, 8], "actual_weight": 25},
                    ),
                )
                log_result(
                    results,
                    "PUT /member-workouts/{workout_id}/exercise/{exercise_id}",
                    client.put(
                        f"/member-workouts/{workout1_id}/exercise/{exercise1_id}",
                        headers=auth_headers(member2.token),
                        json={"is_completed": True, "notes": "Felt good"},
                    ),
                )
                log_result(
                    results,
                    "DELETE /member-workouts/{workout_id}/exercise/{exercise_id}/set/{set_number}",
                    client.delete(
                        f"/member-workouts/{workout1_id}/exercise/{exercise1_id}/set/1",
                        headers=auth_headers(member2.token),
                    ),
                )
                log_result(
                    results,
                    "PUT /member-workouts/{workout_id}/status",
                    client.put(
                        f"/member-workouts/{workout1_id}/status",
                        headers=auth_headers(member2.token),
                        json={"status": "in_progress"},
                    ),
                )
                log_result(
                    results,
                    "PUT /member-workouts/{workout_id}/complete",
                    client.put(
                        f"/member-workouts/{workout1_id}/complete",
                        headers=auth_headers(member2.token),
                        json={"member_feedback": "Completed by API test"},
                    ),
                )
                log_result(results, "DELETE /member-workouts/{workout_id}", client.delete(f"/member-workouts/{workout1_id}", headers=auth_headers(admin.token)))

            if workout2_id is None:
                assign2 = client.post(
                    "/member-workouts/assign",
                    headers=auth_headers(admin.token),
                    json={
                        "member_id": member2_id,
                        "target_date": today.isoformat(),
                        "category_id": category_id,
                        "subtype_id": subtype2_id,
                        "trainer_notes": "Replacement assignment",
                    },
                )
                workout2_id = assign2.json().get("workout_id") if assign2.status_code == 200 else None

            if workout2_id:
                client.put(
                    f"/member-workouts/{workout2_id}/status",
                    headers=auth_headers(member2.token),
                    json={"status": "completed"},
                )

        qr_generate = client.post("/qr-code/generate", headers=auth_headers(admin.token))
        log_result(results, "POST /qr-code/generate", qr_generate)
        qr_token = qr_generate.json().get("qr_token") if qr_generate.status_code == 200 else None
        log_result(results, "GET /qr-code/current", client.get("/qr-code/current", headers=auth_headers(admin.token)))

        log_result(results, "POST /attendance/log", client.post("/attendance/log", headers=auth_headers(member1.token), json={"member_id": member1_id}))
        if qr_token:
            log_result(
                results,
                "POST /attendance/scan-qr",
                client.post("/attendance/scan-qr", headers=auth_headers(member2.token), json={"qr_token": qr_token}),
            )
        log_result(results, "GET /attendance/member/{member_id} (self)", client.get(f"/attendance/member/{member1_id}", headers=auth_headers(member1.token)))
        log_result(results, "GET /attendance/member/{member_id} (trainer)", client.get(f"/attendance/member/{member1_id}", headers=auth_headers(trainer.token)))
        log_result(results, "GET /attendance/today", client.get("/attendance/today", headers=auth_headers(trainer.token)))

        class_resp = client.post(
            "/api/classes/",
            headers=auth_headers(trainer.token),
            json={
                "name": f"API Test Class {temp_tag}",
                "description": "Temporary test class",
                "capacity": 2,
                "scheduled_at": (datetime.utcnow() + timedelta(days=2)).isoformat() + "Z",
                "duration": 45,
            },
        )
        log_result(results, "POST /api/classes/", class_resp)
        class_id = class_resp.json().get("class_id") if class_resp.status_code == 200 else None
        if class_id:
            cleanup_ids["classes"].append(ObjectId(class_id))

        log_result(results, "GET /api/classes/", client.get("/api/classes/"))
        if class_id:
            booking_resp = client.post("/api/bookings/", headers=auth_headers(member2.token), json={"class_id": class_id})
            log_result(results, "POST /api/bookings/", booking_resp)
            booking_id = booking_resp.json().get("booking_id") if booking_resp.status_code == 200 else None
            if booking_id:
                cleanup_ids["bookings"].append(ObjectId(booking_id))
            log_result(results, "GET /api/bookings/my", client.get("/api/bookings/my", headers=auth_headers(member2.token)))

        availability_resp = client.post(
            "/api/availability/",
            headers=auth_headers(trainer.token),
            json={"day_of_week": "Monday", "start_time": "09:00", "end_time": "17:00"},
        )
        log_result(results, "POST /api/availability/", availability_resp)
        availability_id = availability_resp.json().get("availability_id") if availability_resp.status_code == 200 else None
        if availability_id:
            cleanup_ids["availability"].append(ObjectId(availability_id))
        log_result(results, "GET /api/availability/{trainer_id}", client.get(f"/api/availability/{trainer_id}"))

        msg_resp = client.post(
            "/api/messages/",
            headers=auth_headers(member2.token),
            json={"receiver_id": trainer_id, "content": f"Hello from API test {temp_tag}"},
        )
        log_result(results, "POST /api/messages/", msg_resp)
        message_id = msg_resp.json().get("message_id") if msg_resp.status_code == 200 else None
        if message_id:
            cleanup_ids["messages"].append(ObjectId(message_id))

        notification_id = db.notifications.insert_one(
            {
                "user_id": ObjectId(member1_id),
                "message": f"API test notification {temp_tag}",
                "type": "info",
                "is_read": False,
                "created_at": datetime.utcnow(),
            }
        ).inserted_id
        cleanup_ids["notifications"].append(notification_id)
        log_result(results, "GET /api/notifications/", client.get("/api/notifications/", headers=auth_headers(member1.token)))

        log_result(
            results,
            "POST /api/payments/webhook",
            client.post(
                "/api/payments/webhook",
                json={
                    "type": "payment_success",
                    "data": {"member_id": member1_id, "amount": 49.99, "transaction_id": f"txn_{temp_tag}"},
                },
            ),
        )
        payment_doc = db.payments.find_one({"transaction_id": f"txn_{temp_tag}"})
        if payment_doc:
            cleanup_ids["payments"].append(payment_doc["_id"])

        db.subscriptions.insert_one(
            {
                "member_id": ObjectId(member1_id),
                "status": "active",
                "tier": "premium",
                "auto_renew": True,
                "created_at": datetime.utcnow(),
            }
        )
        active_sub = db.subscriptions.find_one({"member_id": ObjectId(member1_id), "status": "active"})
        if active_sub:
            cleanup_ids["subscriptions"].append(active_sub["_id"])
        log_result(results, "POST /api/payments/cancel-subscription", client.post("/api/payments/cancel-subscription", headers=auth_headers(member1.token), json={"reason": "API test"}))
        log_result(results, "GET /api/payments/billing-history", client.get("/api/payments/billing-history", headers=auth_headers(member1.token)))

        routine_id = db.routines_new.insert_one(
            {
                "member_id": ObjectId(member1_id),
                "trainer_id": trainer_id,
                "category_id": ObjectId(category_id) if category_id else None,
                "category_name": "API Test",
                "subtype_ids": [ObjectId(subtype1_id)] if subtype1_id else [],
                "subtype_names": ["Upper"],
                "exercises": [
                    {
                        "exercise_id": ObjectId(exercise1_id) if exercise1_id else ObjectId(),
                        "exercise_name": "Routine Exercise",
                        "sets": 3,
                        "reps": 10,
                        "weight": 25.0,
                    }
                ],
                "status": "assigned",
                "created_by": ObjectId(trainer_id),
                "created_by_role": "trainer",
                "created_at": datetime.utcnow(),
            }
        ).inserted_id
        cleanup_ids["routines_new"].append(routine_id)

        routine_doc = db.routines_new.find_one({"_id": routine_id})
        routine_exercise_id = str(routine_doc["exercises"][0]["exercise_id"])
        progress_resp = client.post(
            "/api/progress/log",
            headers=auth_headers(member1.token),
            json={
                "routine_id": str(routine_id),
                "exercise_id": routine_exercise_id,
                "sets": 3,
                "reps": 10,
                "weight": 25.0,
                "status": "completed",
                "notes": "API test progress",
            },
        )
        log_result(results, "POST /progress/log", progress_resp)
        progress_id = progress_resp.json().get("id") if progress_resp.status_code == 200 else None
        if progress_id:
            cleanup_ids["exercise_progress"].append(ObjectId(progress_id))

        log_result(results, "GET /api/progress/member/{member_id}", client.get(f"/api/progress/member/{member1_id}", headers=auth_headers(member1.token)))
        log_result(results, "GET /api/progress/routine/{routine_id}", client.get(f"/api/progress/routine/{routine_id}", headers=auth_headers(member1.token)))
        log_result(results, "GET /api/progress/exercise/{exercise_id}", client.get(f"/api/progress/exercise/{routine_exercise_id}", headers=auth_headers(member1.token)))
        if progress_id:
            log_result(results, "PUT /api/progress/{progress_id}", client.put(f"/api/progress/{progress_id}", headers=auth_headers(member1.token), json={"reps": 12, "status": "in_progress", "notes": "Updated"}))
            log_result(results, "DELETE /api/progress/{progress_id}", client.delete(f"/api/progress/{progress_id}", headers=auth_headers(member1.token)))

        log_result(results, "GET /api/progress/export", client.get("/api/progress/export", headers=auth_headers(member1.token)))
        log_result(results, "GET /api/admin/financial-reports", client.get("/api/admin/financial-reports", headers=auth_headers(admin.token)))

        if db.challenges.count_documents({}) == 0:
            db.challenges.insert_one({"leaderboard": {"member1": 100, "member2": 80}, "created_at": datetime.utcnow()})
        log_result(results, "GET /api/challenges/leaderboard", client.get("/api/challenges/leaderboard"))

        if exercise1_id:
            log_result(
                results,
                "DELETE /workout-library/.../exercise/{exercise_id}",
                client.delete(
                    f"/workout-library/category/{category_id}/subtype/{subtype1_id}/exercise/{exercise1_id}",
                    headers=auth_headers(admin.token),
                ),
            )
        if exercise2_id:
            client.delete(
                f"/workout-library/category/{category_id}/subtype/{subtype2_id}/exercise/{exercise2_id}",
                headers=auth_headers(admin.token),
            )
        if subtype1_id:
            client.delete(f"/workout-library/category/{category_id}/subtype/{subtype1_id}", headers=auth_headers(admin.token))
        if subtype2_id:
            client.delete(f"/workout-library/category/{category_id}/subtype/{subtype2_id}", headers=auth_headers(admin.token))
        if category_id:
            log_result(results, "DELETE /workout-library/category/{category_id}", client.delete(f"/workout-library/category/{category_id}", headers=auth_headers(admin.token)))

        for collection_name, ids in cleanup_ids.items():
            for _id in ids:
                db[collection_name].delete_one({"_id": _id})

        if original_member1 is not None:
            db.users.update_one(
                {"_id": ObjectId(member1_id)},
                {"$set": {"assigned_trainer": member1_original_assigned, "membership_plan": member1_original_membership}},
            )
        if original_member2 is not None:
            db.users.update_one(
                {"_id": ObjectId(member2_id)},
                {"$set": {"assigned_trainer": member2_original_assigned, "membership_plan": member2_original_membership}},
            )

        if temp_user_id and db.users.find_one({"_id": ObjectId(temp_user_id)}):
            db.users.delete_one({"_id": ObjectId(temp_user_id)})

        passed = sum(1 for r in results if r["ok"])
        failed = [r for r in results if not r["ok"]]

        print("\nSummary:")
        print(f"  Passed: {passed}")
        print(f"  Failed: {len(failed)}")
        if failed:
            print("\nFailed endpoints:")
            for item in failed:
                print(f"  - {item['name']} -> {item['status']} {brief_json(item['payload'])}")
    finally:
        try:
            client.session.close()
        except Exception:
            pass
        try:
            server_proc.terminate()
            server_proc.wait(timeout=15)
        except Exception:
            try:
                server_proc.kill()
            except Exception:
                pass
        mongo.close()


if __name__ == "__main__":
    asyncio.run(main())
