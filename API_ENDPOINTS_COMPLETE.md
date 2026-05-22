# Complete Backend API Endpoints Documentation

**Last Updated:** April 17, 2026

---

## ROUTER: Attendance - Prefix: `/attendance`

### POST `/attendance/log`
- **Description:** Log member attendance manually
- **Authentication:** Required (Member role)
- **Request Body:** AttendanceLog
- **Response:** AttendanceResponse
- **Access Control:** Members can only log their own attendance

### GET `/attendance/member/{member_id}`
- **Description:** Get member's attendance records
- **Authentication:** Required (Admin/Trainer/Member)
- **Path Params:** member_id (string)
- **Response:** AttendanceListResponse
- **Access Control:** Members see own; Trainers see assigned members; Admins see all

### GET `/attendance/today`
- **Description:** Get all attendance records for today
- **Authentication:** Required (Admin/Trainer)
- **Response:** AttendanceListResponse
- **Access Control:** Trainers see assigned members; Admins see all

### POST `/attendance/scan-qr`
- **Description:** Log attendance by scanning QR code
- **Authentication:** Required (Member)
- **Request Body:** QRScanRequest
- **Response:** QRScanResponse
- **Features:** QR code validation, prevents duplicate daily check-ins

---

## ROUTER: Authentication - Prefix: `/auth`

### POST `/auth/signup`
- **Description:** Register new user account
- **Authentication:** Not Required
- **Request Body:** UserCreate (name, email, phone, password, role, optional assigned_trainer)
- **Response:** Access token + User profile
- **Features:** Email validation, duplicate prevention, role-based setup

### POST `/auth/login`
- **Description:** Authenticate user and get access token
- **Authentication:** Not Required
- **Request Body:** UserLogin (email or phone_number, password)
- **Response:** Access token + User profile
- **Features:** Supports login by email or phone

### GET `/auth/me`
- **Description:** Get current authenticated user profile
- **Authentication:** Required
- **Response:** UserResponse
- **Features:** Returns complete user profile with membership details

### PATCH `/auth/me`
- **Description:** Update user profile information
- **Authentication:** Required
- **Request Body:** ProfileUpdateRequest (name, phone_number, profile_picture_url)
- **Response:** UserResponse
- **Features:** Validates phone uniqueness, allows partial updates

### DELETE `/auth/me`
- **Description:** Soft-delete account with GDPR compliance
- **Authentication:** Required
- **Response:** Confirmation message
- **Features:** Scrubs PII, maintains referential integrity

### POST `/auth/forgot-password`
- **Description:** Initiate password reset flow
- **Authentication:** Not Required
- **Request Body:** ForgotPasswordRequest (email)
- **Response:** ForgotPasswordResponse
- **Features:** Generic response to prevent account enumeration; sends token via email (dev mode returns token)

### POST `/auth/reset-password`
- **Description:** Reset password with one-time token
- **Authentication:** Not Required
- **Request Body:** ResetPasswordRequest (token, new_password)
- **Response:** ResetPasswordResponse
- **Features:** 30-minute token expiration

### GET `/auth/verify-email/{token}`
- **Description:** Verify email address with one-time token
- **Authentication:** Not Required
- **Path Params:** token (string)
- **Response:** VerifyEmailResponse
- **Features:** 48-hour token expiration

---

## ROUTER: Availability - Prefix: `/api/availability`

### POST `/api/availability/`
- **Description:** Set trainer availability for a day/time slot
- **Authentication:** Required (Trainer)
- **Request Body:** AvailabilityCreateRequest (day_of_week, start_time, end_time)
- **Response:** AvailabilityResponse
- **Access Control:** Trainers can only set their own availability

### GET `/api/availability/{trainer_id}`
- **Description:** Get trainer's availability schedule
- **Authentication:** Not Required
- **Path Params:** trainer_id (string)
- **Response:** List[AvailabilityResponse]
- **Features:** Public endpoint for member booking reference

---

## ROUTER: Billing/Membership (Financial) - Prefix: `/membership`

### GET `/membership/pricing`
- **Description:** Get pricing for specific tier and duration
- **Authentication:** Required
- **Query Params:** tier (string), duration (string)
- **Response:** MembershipPricingResponse
- **Features:** Supports standard/premium/elite tiers, monthly/yearly durations

### GET `/membership/pricing/all`
- **Description:** Get all available membership pricing options
- **Authentication:** Required
- **Response:** All pricing configurations
- **Features:** Returns complete pricing matrix

### GET `/membership/pricing/compare/{tier}`
- **Description:** Compare monthly vs yearly pricing for a tier
- **Authentication:** Required
- **Path Params:** tier (string)
- **Response:** MembershipComparisonResponse
- **Features:** Shows savings calculation

### POST `/membership/purchase`
- **Description:** Purchase new membership plan
- **Authentication:** Required (Member)
- **Request Body:** MembershipPlanCreate (tier, duration)
- **Response:** Confirmation with membership details and breakdown
- **Features:** Calculates pricing, sets valid_till date

### PUT `/membership/{member_id}`
- **Description:** Admin updates member's membership
- **Authentication:** Required (Admin)
- **Path Params:** member_id (string)
- **Request Body:** MembershipPlanUpdate (tier, duration)
- **Response:** Updated membership details
- **Features:** Creates notification for member; validates tier/duration

### GET `/membership/billing-history`
- **Description:** Get member's billing/payment history
- **Authentication:** Required (Member)
- **Response:** List of billing records with timestamps
- **Features:** Legacy endpoint; payments router recommended

### POST `/membership/cancel-subscription`
- **Description:** Cancel member's subscription
- **Authentication:** Required (Member)
- **Response:** Confirmation message
- **Features:** Sets is_active=False; grace period until expiration

### POST `/membership/webhook`
- **Description:** Payment gateway webhook handler
- **Authentication:** Not Required (webhook)
- **Request Body:** Webhook payload
- **Response:** Status confirmation
- **Features:** Handles payment_success events; updates valid_till

---

## ROUTER: Bookings - Prefix: `/api/bookings`

### POST `/api/bookings/`
- **Description:** Book a class slot
- **Authentication:** Required (Member)
- **Request Body:** BookingCreateRequest (class_id)
- **Response:** BookingResponse
- **Features:** Capacity checking, prevents double-booking, updates booked_members

### GET `/api/bookings/my`
- **Description:** Get member's class bookings
- **Authentication:** Required (Member)
- **Response:** MyBookingsResponse
- **Features:** Returns all confirmed bookings

---

## ROUTER: Classes - Prefix: `/api/classes`

### POST `/api/classes/`
- **Description:** Create new fitness class
- **Authentication:** Required (Admin/Trainer)
- **Request Body:** ClassCreateRequest (name, description, capacity, scheduled_at, duration)
- **Response:** ClassResponse
- **Features:** Auto-populates trainer info; sets initial status=scheduled

### GET `/api/classes/`
- **Description:** List all classes with availability
- **Authentication:** Not Required
- **Response:** ClassListResponse
- **Features:** Shows available slots, capacity info, trainer details

---

## ROUTER: Challenges - Prefix: `/api/challenges`

### GET `/api/challenges/leaderboard`
- **Description:** Get community leaderboard
- **Authentication:** Not Required
- **Response:** LeaderboardResponse
- **Features:** Shows top performers by workout completion

---

## ROUTER: Dashboard - Prefix: `/dashboard`

### GET `/dashboard/admin`
- **Description:** Get admin dashboard analytics
- **Authentication:** Required (Admin)
- **Response:** AdminDashboardResponse
- **Features:** 
  - Total members/trainers count
  - Today's attendance
  - Active memberships breakdown
  - Membership stats by type
  - Recent activities

### GET `/dashboard/trainer/{trainer_id}`
- **Description:** Get trainer dashboard with member insights
- **Authentication:** Required (Admin/Trainer)
- **Path Params:** trainer_id (string)
- **Response:** TrainerDashboardResponse
- **Features:**
  - Assigned members list
  - Last attendance for each member
  - Member progress tracking
  - Recent workout logs
- **Access Control:** Trainers see only their own dashboard

### GET `/dashboard/member/{member_id}`
- **Description:** Get member dashboard with progress
- **Authentication:** Required (Member/Trainer/Admin)
- **Path Params:** member_id (string)
- **Response:** MemberDashboardResponse
- **Features:**
  - Workout completion stats
  - Attendance count
  - Membership status
  - Days remaining in plan
- **Access Control:** Members see own; Trainers see assigned; Admins see all

---

## ROUTER: Member Workouts - Prefix: `/member-workouts`

### POST `/member-workouts/assign`
- **Description:** Trainer/Admin assigns workout to member
- **Authentication:** Required (Admin/Trainer)
- **Request Body:** WorkoutAssignRequest (member_id, category_id, subtype_id, target_date, trainer_notes)
- **Response:** MemberWorkoutResponse
- **Features:** 
  - Duplicate check (same subtype on same date)
  - Auto-populates exercises from subtype
  - Creates notification for member
  - Validates member, category, subtype existence

### POST `/member-workouts/self-assign`
- **Description:** Member self-selects workout
- **Authentication:** Required (Member)
- **Request Body:** WorkoutSelfAssignRequest (category_id, subtype_id, target_date)
- **Response:** MemberWorkoutResponse
- **Features:** Same duplicate prevention as trainer assignment

### GET `/member-workouts/my-workouts`
- **Description:** Get member's assigned workouts
- **Authentication:** Required (Member)
- **Response:** WorkoutListResponse
- **Features:** Returns all workouts, sorted by date

### GET `/member-workouts/today`
- **Description:** Get today's workouts for member
- **Authentication:** Required (Member)
- **Query Params:** Optional member_id for trainer viewing
- **Response:** TodayWorkoutResponse
- **Features:**
  - Filtered for today
  - Includes suggestion message
  - Shows exercise count
  - Indicates if workouts exist

### GET `/member-workouts/weekly-overview`
- **Description:** Get 7-day workout overview
- **Authentication:** Required (Admin/Trainer/Member)
- **Query Params:** member_id (optional), week_offset (default 0)
- **Response:** WeeklyOverviewResponse
- **Features:**
  - Day-by-day breakdown
  - Status summary (completed/in_progress/pending)
  - Exercise completion counts
  - Weekly stats

### GET `/member-workouts/pending`
- **Description:** Get pending and in-progress workouts
- **Authentication:** Required (Admin/Trainer/Member)
- **Query Params:** member_id (optional), overdue_only (boolean)
- **Response:** PendingWorkoutsResponse
- **Features:**
  - Groups by overdue/today/upcoming/in_progress
  - Shows days overdue or until due date
  - Includes exercise progress

### GET `/member-workouts/calendar`
- **Description:** Get calendar view of workouts for month
- **Authentication:** Required (Admin/Trainer/Member)
- **Query Params:** member_id (optional), month (YYYY-MM format required)
- **Response:** CalendarResponse
- **Features:**
  - Day-by-day breakdown
  - Status summary per day
  - Workout names for each day
  - Monthly stats (total, completed, pending, rest days)

### GET `/member-workouts/recommendations`
- **Description:** Get smart workout recommendations
- **Authentication:** Required (Admin/Trainer/Member)
- **Query Params:** member_id (optional)
- **Response:** RecommendationsResponse
- **Features:**
  - Analyzes last 7 days
  - Identifies untrained categories
  - Tracks most/least trained
  - Suggests rest days if needed
  - Provides personalized message

### GET `/member-workouts/history`
- **Description:** Get completed workout history with pagination
- **Authentication:** Required (Admin/Trainer/Member)
- **Query Params:** member_id (optional), limit (1-100, default 10), offset (default 0)
- **Response:** WorkoutHistoryResponse
- **Features:**
  - Paginated results
  - Sorted newest first
  - Shows completion dates
  - Includes trainer notes

### GET `/member-workouts/stats`
- **Description:** Get comprehensive workout statistics
- **Authentication:** Required (Admin/Trainer/Member)
- **Query Params:** member_id (optional), date_from, date_to
- **Response:** WorkoutStatsResponse
- **Features:**
  - Total/completed/in_progress/assigned counts
  - Exercises completed
  - Average sets per workout
  - Category breakdown
  - Workout streak calculation

### GET `/member-workouts/assignments`
- **Description:** Trainer/Admin view all workout assignments
- **Authentication:** Required (Admin/Trainer)
- **Query Params:** member_id (optional), status (optional), assigned_by_me (boolean)
- **Response:** WorkoutListResponse
- **Features:**
  - Trainers see assigned members' workouts
  - Admins see all
  - Optional status filtering

### GET `/member-workouts/{workout_id}`
- **Description:** Get specific workout details
- **Authentication:** Required (Admin/Trainer/Member)
- **Path Params:** workout_id (string)
- **Response:** MemberWorkoutResponse
- **Features:** Full exercise list with completed sets

### PUT `/member-workouts/{workout_id}`
- **Description:** Update workout assignment
- **Authentication:** Required (Admin/Trainer)
- **Path Params:** workout_id (string)
- **Request Body:** WorkoutUpdateRequest (target_date, trainer_notes)
- **Response:** MemberWorkoutResponse
- **Features:** Only assigning trainer or admin can update

### GET `/member-workouts/notifications`
- **Description:** Get workout-related notifications
- **Authentication:** Required (Member)
- **Query Params:** unread_only (boolean, optional)
- **Response:** List[dict]
- **Features:** Sorted newest first; defaults to 50 limit

### PUT `/member-workouts/notifications/mark-read`
- **Description:** Mark all notifications as read
- **Authentication:** Required (Member)
- **Response:** Confirmation message
- **Features:** Updates unread to read status

### GET `/member-workouts/export/csv`
- **Description:** Export workout history to CSV
- **Authentication:** Required (Member)
- **Response:** CSV file stream
- **Features:** Downloads completed workouts; for external analysis

### DELETE `/member-workouts/{workout_id}`
- **Description:** Delete workout assignment
- **Authentication:** Required (Admin/Trainer)
- **Path Params:** workout_id (string)
- **Response:** Confirmation message
- **Features:** Only trainer/admin who assigned can delete

### POST `/member-workouts/{workout_id}/exercise/{exercise_id}/set`
- **Description:** Log completed set for exercise
- **Authentication:** Required (Member)
- **Path Params:** workout_id, exercise_id (strings)
- **Request Body:** CompletedSetCreate (set_number, actual_reps, actual_weight, completed_at)
- **Response:** CompletedSetResponse
- **Features:** Tracks individual set performance

### PUT `/member-workouts/{workout_id}/exercise/{exercise_id}`
- **Description:** Update exercise in workout
- **Authentication:** Required (Member)
- **Path Params:** workout_id, exercise_id (strings)
- **Request Body:** ExerciseUpdateRequest (default_reps, default_weight, notes)
- **Response:** AssignedExerciseResponse
- **Features:** Allows adjusting exercise parameters

### DELETE `/member-workouts/{workout_id}/exercise/{exercise_id}/set/{set_number}`
- **Description:** Delete a completed set
- **Authentication:** Required (Member)
- **Path Params:** workout_id, exercise_id, set_number (strings/numbers)
- **Response:** Confirmation message
- **Features:** Removes specific set record

### PUT `/member-workouts/{workout_id}/complete`
- **Description:** Mark workout as completed
- **Authentication:** Required (Member)
- **Path Params:** workout_id (string)
- **Request Body:** WorkoutCompleteRequest (member_feedback optional)
- **Response:** MemberWorkoutResponse with completion_date
- **Features:** Sets status=completed; records completion timestamp

---

## ROUTER: Messages - Prefix: `/api/messages`

### POST `/api/messages/`
- **Description:** Send direct message to user
- **Authentication:** Required (Member/Trainer)
- **Request Body:** MessageCreateRequest (receiver_id, content)
- **Response:** MessageResponse
- **Features:** Auto-creates notification for receiver

---

## ROUTER: Notifications - Prefix: `/api/notifications`

### GET `/api/notifications/`
- **Description:** Get user notifications
- **Authentication:** Required (Admin/Trainer/Member)
- **Response:** List[NotificationResponse]
- **Features:** Max 100 results; includes type and read status

### POST `/api/notifications/broadcast`
- **Description:** Admin broadcasts notification to all active members
- **Authentication:** Required (Admin)
- **Query Params:** message (string), notification_type (optional)
- **Response:** Confirmation with count of recipients
- **Features:** Creates bulk notifications; useful for announcements

---

## ROUTER: Payments - Prefix: `/api/payments`

### POST `/api/payments/webhook`
- **Description:** Payment gateway webhook handler
- **Authentication:** Not Required (webhook)
- **Request Body:** Webhook payload with type and data
- **Response:** Status confirmation
- **Features:** Handles payment_success events; records transaction

### GET `/api/payments/billing-history`
- **Description:** Get member's payment history
- **Authentication:** Required (Member)
- **Response:** BillingHistoryResponse
- **Features:** Lists all payments with amounts, status, transaction IDs; max 100

### POST `/api/payments/cancel-subscription`
- **Description:** Cancel active subscription
- **Authentication:** Required (Member)
- **Request Body:** CancelSubscriptionRequest
- **Response:** Confirmation message
- **Features:** Sets status=cancelled; auto_renew=False

---

## ROUTER: Progress - Prefix: `/progress`

### POST `/progress/log`
- **Description:** Log exercise progress for routine
- **Authentication:** Required (Member)
- **Request Body:** ExerciseProgressCreate (routine_id, exercise_id, sets, reps, weight, status, notes)
- **Response:** ExerciseProgressResponse
- **Features:** 
  - Validates routine/exercise ownership
  - Status: completed/skipped/in_progress
  - Timestamps automatically

### GET `/progress/member/{member_id}`
- **Description:** Get member's progress logs
- **Authentication:** Required (Admin/Trainer/Member)
- **Path Params:** member_id (string)
- **Response:** ProgressListResponse
- **Features:**
  - Members see own only
  - Trainers see assigned members
  - Sorted newest first

### GET `/progress/routine/{routine_id}`
- **Description:** Get progress for specific routine
- **Authentication:** Required (Admin/Trainer/Member)
- **Path Params:** routine_id (string)
- **Response:** ProgressListResponse
- **Features:** Validates routine ownership/access

### GET `/progress/exercise/{exercise_id}`
- **Description:** Get all progress for specific exercise
- **Authentication:** Required (Admin/Trainer/Member)
- **Path Params:** exercise_id (string)
- **Response:** ProgressListResponse
- **Features:**
  - Members: own progress only
  - Trainers: assigned members only
  - Admins: all progress

### PUT `/progress/{progress_id}`
- **Description:** Update logged progress
- **Authentication:** Required (Member)
- **Path Params:** progress_id (string)
- **Request Body:** ExerciseProgressUpdate (sets, reps, weight, status, notes)
- **Response:** ExerciseProgressResponse
- **Features:** Members can only update own logs

---

## ROUTER: QR Code - Prefix: `/qr-code`

### POST `/qr-code/generate`
- **Description:** Generate new QR code for attendance
- **Authentication:** Required (Admin)
- **Response:** QRCodeResponse
- **Features:**
  - Deactivates previous QR codes
  - Returns QR code data and token
  - Valid until next generation

### GET `/qr-code/current`
- **Description:** Get currently active QR code
- **Authentication:** Required (Admin)
- **Response:** QRCodeResponse
- **Features:** Returns existing code or 404 if none exists

---

## ROUTER: Reports & Analytics - Prefix: `/api`

### GET `/api/progress/export`
- **Description:** Export member's workout history to CSV/PDF
- **Authentication:** Required
- **Query Params:** format (csv/pdf, default csv)
- **Response:** File stream (CSV or PDF)
- **Features:**
  - Date, time, exercise name, status, sets, reps, weight
  - Handles datetime formatting
  - Downloads with timestamped filename

### GET `/api/admin/financial-reports`
- **Description:** Financial analytics for admin dashboard
- **Authentication:** Required (Admin)
- **Response:** Financial metrics
- **Features:**
  - MRR (Monthly Recurring Revenue)
  - Churn rate percentage
  - Peak attendance hours

### GET `/api/admin/revenue-report`
- **Description:** Generate revenue report for date range
- **Authentication:** Required (Admin)
- **Query Params:** format (csv/pdf), start_date (YYYY-MM-DD), end_date (YYYY-MM-DD)
- **Response:** File stream (CSV or PDF)
- **Features:**
  - Payment listings
  - Total revenue calculation
  - Date range filtering

### GET `/api/admin/attendance-report`
- **Description:** Generate attendance report for date range
- **Authentication:** Required (Admin)
- **Query Params:** format (csv/pdf), start_date (YYYY-MM-DD), end_date (YYYY-MM-DD)
- **Response:** File stream (CSV or PDF)
- **Features:**
  - Member check-in records
  - Date/time breakdown
  - Attendance summaries

---

## ROUTER: Social/Engagement - Prefix: `/api`

### POST `/api/messages`
- **Description:** Send direct message to trainer or member
- **Authentication:** Required (Member/Trainer)
- **Request Body:** MessageCreate (receiver_id, content)
- **Response:** Confirmation message
- **Features:** Creates notification for receiver

### POST `/api/bulk-message`
- **Description:** Admin sends message to all active members
- **Authentication:** Required (Admin)
- **Query Params:** content (string)
- **Response:** Confirmation with count
- **Features:** Creates notifications for all members

### GET `/api/messages/{user_id}`
- **Description:** Get message history with specific user
- **Authentication:** Required (Member/Trainer)
- **Path Params:** user_id (string)
- **Response:** List of messages
- **Features:**
  - Bidirectional conversation
  - Sorted oldest first
  - Converts IDs to strings

### GET `/api/challenges/leaderboard`
- **Description:** Get community leaderboard by workout completion
- **Authentication:** Not Required
- **Response:** Top 10 performers
- **Features:** Aggregates by member, shows total workouts completed

---

## ROUTER: Workout Library - Prefix: `/workout-library`

### POST `/workout-library/category`
- **Description:** Create new workout category
- **Authentication:** Required (Admin)
- **Request Body:** CategoryCreate (name, description)
- **Response:** CategoryResponse
- **Features:** Empty subtypes array initially; tracks creator

### GET `/workout-library/categories`
- **Description:** Get all categories with subtypes and exercises
- **Authentication:** Required (Admin/Trainer/Member)
- **Response:** CategoryListResponse
- **Features:** Full nested structure with all exercises

### GET `/workout-library/category/{category_id}`
- **Description:** Get specific category details
- **Authentication:** Required (Admin/Trainer/Member)
- **Path Params:** category_id (string)
- **Response:** CategoryResponse
- **Features:** Returns category with all nested subtypes/exercises

### PUT `/workout-library/category/{category_id}`
- **Description:** Update category information
- **Authentication:** Required (Admin)
- **Path Params:** category_id (string)
- **Request Body:** CategoryUpdate (name optional, description optional)
- **Response:** CategoryResponse
- **Features:** Partial updates allowed

### DELETE `/workout-library/category/{category_id}`
- **Description:** Delete category
- **Authentication:** Required (Admin)
- **Path Params:** category_id (string)
- **Response:** Confirmation message
- **Features:** Cascades to subtypes/exercises

### POST `/workout-library/category/{category_id}/subtype`
- **Description:** Create subtype under category
- **Authentication:** Required (Admin)
- **Path Params:** category_id (string)
- **Request Body:** SubtypeCreate (name)
- **Response:** SubtypeResponse
- **Features:** Empty exercises array initially

### PUT `/workout-library/category/{category_id}/subtype/{subtype_id}`
- **Description:** Update subtype
- **Authentication:** Required (Admin)
- **Path Params:** category_id, subtype_id (strings)
- **Request Body:** SubtypeUpdate (name)
- **Response:** SubtypeResponse
- **Features:** Updates name in nested array

### DELETE `/workout-library/category/{category_id}/subtype/{subtype_id}`
- **Description:** Delete subtype
- **Authentication:** Required (Admin)
- **Path Params:** category_id, subtype_id (strings)
- **Response:** Confirmation message
- **Features:** Removes from parent category

### POST `/workout-library/category/{category_id}/subtype/{subtype_id}/exercise`
- **Description:** Create exercise under subtype
- **Authentication:** Required (Admin)
- **Path Params:** category_id, subtype_id (strings)
- **Request Body:** ExerciseCreate (name, description, default_sets, default_reps, media_url, thumbnail_url, muscle_groups[], equipment[])
- **Response:** ExerciseResponse
- **Features:** Full exercise metadata stored

### PUT `/workout-library/category/{category_id}/subtype/{subtype_id}/exercise/{exercise_id}/media`
- **Description:** Upload media (video/image) for exercise
- **Authentication:** Required (Admin)
- **Path Params:** category_id, subtype_id, exercise_id (strings)
- **Request Body:** File upload (multipart)
- **Response:** ExerciseResponse with media URLs
- **Features:** Uploads to Cloudinary; updates media_url and thumbnail_url

### GET `/workout-library/search`
- **Description:** Search exercises across library
- **Authentication:** Required (Admin/Trainer/Member)
- **Query Params:** q (text search), muscle_group, equipment, category_id, limit (1-100, default 50)
- **Response:** SearchResponse
- **Features:**
  - Text search on name/description (regex)
  - Filter by muscle group
  - Filter by equipment
  - Optional category filter
  - Returns flattened results with hierarchy info

### PUT `/workout-library/category/{category_id}/subtype/{subtype_id}/exercise/{exercise_id}`
- **Description:** Update exercise details
- **Authentication:** Required (Admin)
- **Path Params:** category_id, subtype_id, exercise_id (strings)
- **Request Body:** ExerciseUpdate (name, description, default_sets, default_reps, media_url, thumbnail_url, muscle_groups[], equipment[])
- **Response:** ExerciseResponse
- **Features:** All fields optional; partial updates

### DELETE `/workout-library/category/{category_id}/subtype/{subtype_id}/exercise/{exercise_id}`
- **Description:** Delete exercise
- **Authentication:** Required (Admin)
- **Path Params:** category_id, subtype_id, exercise_id (strings)
- **Response:** Confirmation message
- **Features:** Removes from exercises array

---

## Authentication & Authorization Summary

### Required Roles by Function:
- **Public:** Signup, Login, Email Verification, Password Reset, Leaderboard, Classes List, Availability Get
- **Member:** Attendance log, View own profile, Progress log, Self-assign workouts, View own messages, Export data
- **Trainer:** View assigned members, Assign workouts, Create classes, Set availability, View progress of assigned members
- **Admin:** All endpoints, User management, Financial reports, Broadcast notifications, Workout library management, QR code generation
- **Admin/Trainer:** Attendance viewing, Dashboard access, Workout assignment

### Access Control Patterns:
1. **Own Data:** Members can only view/edit their own data (attendance, progress, profile)
2. **Assigned Members:** Trainers can only view/manage their assigned members
3. **Full Access:** Admins can view/manage all users and system data
4. **Role Validation:** Each endpoint validates user role before execution

---

## Webhook Endpoints (No Authentication)
- `POST /membership/webhook` - Payment gateway events
- `POST /api/payments/webhook` - Payment events

---

## File Export Formats Supported
- **CSV:** All export endpoints support CSV format
- **PDF:** Reports require reportlab; gracefully handles if unavailable

---

## Common Response Patterns

### Pagination Responses:
- `total` - Total count of items
- `limit` - Items per page (if paginated)
- `offset` - Number of items skipped (if paginated)

### Error Responses:
- 400: Bad Request (invalid input)
- 403: Forbidden (insufficient permissions)
- 404: Not Found (resource doesn't exist)
- 409: Conflict (duplicate/constraint violation)
- 500: Server Error (PDF generation, etc.)

### Date Formats:
- Timestamps: ISO 8601 (datetime objects)
- Date queries: YYYY-MM-DD
- Month queries: YYYY-MM

---

## Performance Notes
- Most list endpoints return max 100-5000 items
- Pagination available for history/stats endpoints
- Aggregation pipelines used for analytics
- Indexes recommended on: member_id, trainer_id, status, timestamp

---

**Total Endpoints Documented:** 85+

