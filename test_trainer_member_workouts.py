#!/usr/bin/env python3
"""
Test script to verify the new trainer member workouts endpoint
"""
import requests
import json
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:8000"
TRAINER_EMAIL = "prasanna@gmail.com"
TRAINER_PASSWORD = "sannya123"
MEMBER_ID = "6789"  # Replace with actual member ID

# Step 1: Login as trainer
print("Step 1: Login as trainer...")
login_response = requests.post(
    f"{BASE_URL}/auth/login",
    json={"email": TRAINER_EMAIL, "password": TRAINER_PASSWORD}
)
print(f"Login Status: {login_response.status_code}")

if login_response.status_code != 200:
    print(f"Login failed: {login_response.text}")
    exit(1)

login_data = login_response.json()
access_token = login_data.get("access_token")
trainer_id = login_data.get("user", {}).get("id")
print(f"Trainer ID: {trainer_id}")
print(f"Access Token: {access_token[:20]}...")

# Step 2: Get trainer's members
print("\nStep 2: Get trainer's members...")
headers = {"Authorization": f"Bearer {access_token}"}
members_response = requests.get(
    f"{BASE_URL}/member-workouts/trainer/my-members",
    headers=headers
)
print(f"Members Status: {members_response.status_code}")
members_data = members_response.json()
print(f"Members: {json.dumps(members_data, indent=2)}")

if members_data.get("members"):
    member_id = members_data["members"][0]["id"]
    member_name = members_data["members"][0]["name"]
    print(f"Selected member: {member_name} (ID: {member_id})")
    
    # Step 3: Get member's workouts
    print(f"\nStep 3: Get member's workouts ({member_name})...")
    workouts_response = requests.get(
        f"{BASE_URL}/member-workouts/trainer/member/{member_id}/workouts",
        headers=headers
    )
    print(f"Workouts Status: {workouts_response.status_code}")
    if workouts_response.status_code == 200:
        workouts_data = workouts_response.json()
        print(f"Workouts Response: {json.dumps(workouts_data, indent=2)}")
    else:
        print(f"Error: {workouts_response.text}")
else:
    print("No members found for trainer")
