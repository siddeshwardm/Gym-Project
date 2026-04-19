# Member Workouts API - UI Design & Integration Guide

**Target Audience:** UI Designers & Frontend Developers
**AI Assistant:** Lovable AI
**Purpose:** Complete guide for building Member Workout Management interfaces

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [User Roles & Access](#user-roles--access)
3. [API Endpoints by Feature](#api-endpoints-by-feature)
4. [UI Components & Screens](#ui-components--screens)
5. [Complete API Reference](#complete-api-reference)
6. [User Flows](#user-flows)
7. [Design Guidelines](#design-guidelines)

---

## Overview

The Member Workouts system allows:
- **Trainers/Admins:** Assign workouts to members
- **Members:** Self-assign workouts from library, track progress, log sets/reps
- **All Users:** View workout history, analytics, and recommendations

### Key Concepts
- **Category:** Main muscle group (e.g., "Arms", "Chest", "Legs")
- **Subtype:** Specific focus area (e.g., "Biceps", "Triceps", "Upper Chest")
- **Exercise:** Individual exercise within a subtype (e.g., "Barbell Curl", "Push-ups")
- **Automatic Exercise Selection:** When selecting a subtype, ALL exercises are automatically included
- **⚠️ Duplicate Restriction:** Same subtype can only be assigned ONCE per day per member
  - ✅ Allowed: Multiple different subtypes on same day (e.g., Biceps + Chest)
  - ❌ Not Allowed: Same subtype twice on same day (e.g., Biceps + Biceps)

---

## User Roles & Access

| Role | Permissions |
|------|-------------|
| **Member** | Self-assign workouts, view own workouts, log exercises, complete workouts |
| **Trainer** | Assign workouts to assigned members, view member workouts, track progress |
| **Admin** | Full access - assign to any member, view all workouts, manage all data |

---

## API Endpoints by Feature

### 1. Assignment & Management (6 endpoints)
- `POST /member-workouts/assign` - Trainer/Admin assigns workout
- `POST /member-workouts/self-assign` - Member self-assigns workout
- `GET /member-workouts/my-workouts` - Get workouts with filters
- `GET /member-workouts/{workout_id}` - Get specific workout
- `PUT /member-workouts/{workout_id}` - Update workout
- `DELETE /member-workouts/{workout_id}` - Delete workout

### 2. Exercise Tracking (5 endpoints)
- `POST /member-workouts/{workout_id}/exercise/{exercise_id}/set` - Log a set
- `PUT /member-workouts/{workout_id}/exercise/{exercise_id}` - Update exercise
- `DELETE /member-workouts/{workout_id}/exercise/{exercise_id}/set/{set_number}` - Delete set
- `PUT /member-workouts/{workout_id}/complete` - Complete workout
- `PUT /member-workouts/{workout_id}/status` - Update status

### 3. Overview & Planning (5 endpoints)
- `GET /member-workouts/weekly-overview` - 7-day overview
- `GET /member-workouts/today` - Today's workouts
- `GET /member-workouts/pending` - Pending & overdue workouts
- `GET /member-workouts/calendar` - Monthly calendar view
- `GET /member-workouts/recommendations` - Smart recommendations

### 4. History & Analytics (3 endpoints)
- `GET /member-workouts/history` - Workout history (paginated)
- `GET /member-workouts/stats` - Statistics & analytics
- `GET /member-workouts/assignments` - Trainer/Admin view assignments

---

## UI Components & Screens

### Screen 1: Dashboard (Home)
**Purpose:** Quick overview of today's workouts and weekly progress

**Components:**
1. **Today's Workout Card** - Shows assigned workouts for today
2. **Weekly Progress Chart** - 7-day completion overview
3. **Quick Actions** - "Start Workout", "Browse Library", "View History"
4. **Workout Streak Badge** - Display consecutive days

**API Calls:**
- `GET /member-workouts/today` - Load today's workouts
- `GET /member-workouts/weekly-overview` - Load weekly progress

---

### Screen 2: Workout Library (Browse & Assign)
**Purpose:** Browse categories and self-assign workouts

**Components:**
1. **Category Cards Grid** - Display all workout categories
2. **Subtype Selection** - Show subtypes when category selected
3. **Exercise Preview** - Show exercises in selected subtype
4. **Date Picker** - Select target date
5. **Assign Button** - Confirm assignment

**API Calls:**
- `GET /workout-library/categories` - Load categories with subtypes
- `POST /member-workouts/self-assign` - Assign workout

---

### Screen 3: Trainer Assignment Screen
**Purpose:** Trainers assign workouts to members

**Components:**
1. **Member Selector Dropdown** - List of assigned members
2. **Category/Subtype Selector** - Two-level dropdown
3. **Date Picker** - Target date
4. **Trainer Notes Input** - Optional instructions
5. **Exercise Preview Panel** - Shows exercises that will be assigned
6. **Assign Button** - Create assignment

**API Calls:**
- `GET /users?role=member` - Get member list
- `GET /workout-library/categories` - Load categories
- `POST /member-workouts/assign` - Create assignment

---

### Screen 4: Active Workout (Exercise Tracking)
**Purpose:** Track exercise performance in real-time

**Components:**
1. **Workout Header** - Category → Subtype name, date
2. **Exercise List** - All exercises with defaults
3. **Exercise Card** (for each exercise):
   - Exercise name & description
   - Default: X sets × Y reps @ Z kg
   - "Log Set" button
   - Completed sets list
   - "Mark Complete" checkbox
   - Notes input
4. **Progress Bar** - Exercises completed / Total
5. **Complete Workout Button** - Finish workout

**API Calls:**
- `GET /member-workouts/{workout_id}` - Load workout details
- `POST /member-workouts/{workout_id}/exercise/{exercise_id}/set` - Log each set
- `PUT /member-workouts/{workout_id}/exercise/{exercise_id}` - Update exercise
- `PUT /member-workouts/{workout_id}/complete` - Complete workout

---

### Screen 5: My Workouts (List View)
**Purpose:** View all workouts with filters

**Components:**
1. **Filter Bar:**
   - Status dropdown (All, Assigned, In Progress, Completed)
   - Date range picker
   - Assignment type (All, Trainer-assigned, Self-selected)
2. **Workout Cards List:**
   - Category → Subtype
   - Target date
   - Status badge
   - Exercise count
   - Assigned by (if trainer-assigned)
3. **Action Buttons:**
   - "Start" (if assigned)
   - "Continue" (if in progress)
   - "View" (if completed)
   - "Delete" (if allowed)

**API Calls:**
- `GET /member-workouts/my-workouts?status=X&date_from=Y&date_to=Z&assignment_type=W`

---

### Screen 6: Weekly Overview (Calendar)
**Purpose:** 7-day at-a-glance view

**Components:**
1. **Week Navigation** - Previous/Next week buttons
2. **7 Day Cards** (one for each day):
   - Date
   - Workout badges (Category → Subtype)
   - Status indicators (✅ completed, ⏳ in progress, 📋 pending)
   - Empty state: "Rest Day"
3. **Weekly Summary:**
   - Total assigned: X
   - Completed: Y
   - In progress: Z
   - Pending: W

**API Calls:**
- `GET /member-workouts/weekly-overview?week_offset=0`

---

### Screen 7: Monthly Calendar
**Purpose:** Full month workout planning view

**Components:**
1. **Month Selector** - Dropdown (YYYY-MM format)
2. **Calendar Grid** - 30/31 day boxes
3. **Each Day Box:**
   - Date number
   - Workout count badge
   - Status summary (e.g., "2 completed, 1 pending")
   - Color coding by status
4. **Monthly Stats Card:**
   - Total workouts: X
   - Completed: Y
   - Rest days: Z

**API Calls:**
- `GET /member-workouts/calendar?month=2025-10`

---

### Screen 8: Workout History
**Purpose:** View past completed workouts

**Components:**
1. **Pagination Controls** - Page size selector, prev/next
2. **History Cards:**
   - Category → Subtype
   - Completion date
   - Exercises completed count
   - Total sets logged
   - Member feedback (if any)
   - "View Details" button
3. **Empty State:** "No completed workouts yet"

**API Calls:**
- `GET /member-workouts/history?limit=10&offset=0`

---

### Screen 9: Pending Workouts
**Purpose:** View overdue and upcoming workouts

**Components:**
1. **4 Sections:**
   - **Overdue (Red):** Past due date
   - **Today (Orange):** Due today
   - **Upcoming (Blue):** Future workouts
   - **In Progress (Green):** Started but not completed
2. **Each Workout Card:**
   - Category → Subtype
   - Target date
   - Days overdue/until
   - Progress bar (for in-progress)
   - "Start" or "Continue" button

**API Calls:**
- `GET /member-workouts/pending?overdue_only=false`

---

### Screen 10: Recommendations
**Purpose:** Smart suggestions based on workout history

**Components:**
1. **Analysis Summary:**
   - "Last 7 days: You completed X workouts"
   - Most trained category
   - Not trained categories
2. **Recommendation Cards:**
   - Category → Subtype
   - Reason (e.g., "Not trained in 12 days")
   - Last trained date
   - "Assign This Workout" button
3. **Rest Day Indicator:** "You've worked hard! Consider a rest day."

**API Calls:**
- `GET /member-workouts/recommendations`

---

### Screen 11: Statistics Dashboard
**Purpose:** Analytics and performance metrics

**Components:**
1. **Key Metrics Cards:**
   - Total workouts
   - Completion rate (%)
   - Workout streak
   - Average sets per workout
2. **Category Breakdown Chart:** Pie/bar chart
3. **Date Range Filter:** From/To date pickers
4. **Trend Graph:** Workouts over time

**API Calls:**
- `GET /member-workouts/stats?date_from=2025-01-01&date_to=2025-10-11`

---

### Screen 12: Trainer View - Member Workouts
**Purpose:** Trainers view member progress

**Components:**
1. **Member Selector** - Dropdown of assigned members
2. **Filter Tabs:**
   - Assigned by me
   - All assignments
   - By status
3. **Member Stats Summary:**
   - Weekly compliance
   - Last workout date
   - Total workouts completed
4. **Workout List** - Similar to "My Workouts"

**API Calls:**
- `GET /member-workouts/assignments?member_id=X&assigned_by_me=true`
- `GET /member-workouts/stats?member_id=X`

---

## Complete API Reference

### 1. POST /member-workouts/assign
**Purpose:** Trainer/Admin assigns workout to member
**Access:** Admin, Trainer
**All exercises from selected subtype are automatically included**

#### Request
```json
{
  "member_id": "670abc123def456",
  "target_date": "2025-10-15",
  "category_id": "670cat123",
  "subtype_id": "670sub456",
  "trainer_notes": "Focus on form, go slow"
}
```

#### Response (201 Created)
```json
{
  "workout_id": "670workout789",
  "member_id": "670abc123def456",
  "member_name": "John Doe",
  "assigned_by": "670trainer001",
  "assigned_by_name": "Trainer Mike",
  "assignment_type": "trainer_assigned",
  "assigned_date": "2025-10-11T10:30:00Z",
  "target_date": "2025-10-15T00:00:00Z",
  "category_id": "670cat123",
  "category_name": "Arms",
  "subtype_id": "670sub456",
  "subtype_name": "Biceps",
  "exercises": [
    {
      "exercise_id": "670ex001",
      "exercise_name": "Barbell Curl",
      "description": "Stand with feet shoulder-width apart...",
      "default_sets": 3,
      "default_reps": 12,
      "default_weight": null,
      "completed_sets": [],
      "is_completed": false,
      "notes": null
    },
    {
      "exercise_id": "670ex002",
      "exercise_name": "Hammer Curl",
      "description": "Hold dumbbells with neutral grip...",
      "default_sets": 3,
      "default_reps": 15,
      "default_weight": null,
      "completed_sets": [],
      "is_completed": false,
      "notes": null
    }
  ],
  "status": "assigned",
  "completion_date": null,
  "trainer_notes": "Focus on form, go slow",
  "member_feedback": null
}
```

#### UI Implementation
```typescript
// When "Assign Workout" button clicked
const assignWorkout = async () => {
  try {
    const response = await fetch('/member-workouts/assign', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        member_id: selectedMemberId,
        target_date: selectedDate,
        category_id: selectedCategoryId,
        subtype_id: selectedSubtypeId,
        trainer_notes: trainerNotes
      })
    });

    if (response.ok) {
      const workout = await response.json();
      showSuccessToast(`Workout assigned to ${workout.member_name}`);
      // Navigate to member's workout view or show confirmation
    } else if (response.status === 409) {
      // Duplicate subtype error
      const error = await response.json();
      showErrorToast(error.detail); // Shows: "Workout already assigned: Arms → Biceps is already scheduled for 2025-10-15..."
      // Suggest: "Try selecting a different subtype or date"
    }
  } catch (error) {
    showErrorToast('Failed to assign workout');
  }
};
```

#### UI Elements Needed
- **Member Dropdown:** Searchable, shows name + avatar
- **Date Picker:** Calendar widget, disable past dates
- **Category Selector:** Card grid with icons
- **Subtype Selector:** Dropdown or radio buttons
- **Exercise Preview Panel:** Read-only list showing what will be assigned
- **Trainer Notes Textarea:** Optional, placeholder: "Add notes for the member..."
- **Assign Button:** Primary CTA, disabled until all required fields filled
- **⚠️ Duplicate Warning:** Show warning if selecting subtype already assigned for that date
  - Message: "This member already has [Subtype] scheduled for this date"
  - Actions: "Change Date" or "Choose Different Subtype"

---

### 2. POST /member-workouts/self-assign
**Purpose:** Member self-assigns workout from library
**Access:** Member
**All exercises from selected subtype are automatically included**

#### Request
```json
{
  "target_date": "2025-10-15",
  "category_id": "670cat123",
  "subtype_id": "670sub456"
}
```

#### Response (201 Created)
```json
{
  "workout_id": "670workout999",
  "member_id": "670member123",
  "member_name": "John Doe",
  "assigned_by": "670member123",
  "assigned_by_name": "John Doe",
  "assignment_type": "self_selected",
  "assigned_date": "2025-10-11T14:20:00Z",
  "target_date": "2025-10-15T00:00:00Z",
  "category_id": "670cat123",
  "category_name": "Chest",
  "subtype_id": "670sub456",
  "subtype_name": "Upper Chest",
  "exercises": [
    {
      "exercise_id": "670ex010",
      "exercise_name": "Incline Barbell Press",
      "description": "Lie on incline bench at 30-45 degrees...",
      "default_sets": 4,
      "default_reps": 10,
      "default_weight": null,
      "completed_sets": [],
      "is_completed": false,
      "notes": null
    }
  ],
  "status": "assigned",
  "completion_date": null,
  "trainer_notes": null,
  "member_feedback": null
}
```

#### UI Implementation
```typescript
const selfAssignWorkout = async () => {
  try {
    const response = await fetch('/member-workouts/self-assign', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${memberToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        target_date: selectedDate,
        category_id: selectedCategoryId,
        subtype_id: selectedSubtypeId
      })
    });

    if (response.ok) {
      const workout = await response.json();
      showSuccessToast('Workout added to your schedule!');
      // Option: Navigate to "Start Workout" or "My Workouts"
      navigateTo(`/workouts/${workout.workout_id}`);
    } else if (response.status === 409) {
      // Duplicate subtype error
      const error = await response.json();
      showErrorDialog({
        title: 'Workout Already Scheduled',
        message: error.detail,
        actions: [
          { text: 'Change Date', onClick: () => openDatePicker() },
          { text: 'Choose Different Workout', onClick: () => resetSubtype() },
          { text: 'Cancel', onClick: () => closeDialog() }
        ]
      });
    }
  } catch (error) {
    showErrorToast('Failed to add workout');
  }
};
```

#### UI Elements Needed
- **Category Grid:** Visual cards with icons/images
- **Subtype Pills:** Selectable badges under category
- **Exercise Preview:** Expandable section showing all exercises
- **Date Picker:** Defaults to today, can select future
- **Info Box:** "All exercises from this subtype will be added"
- **Add to Schedule Button:** Primary CTA
- **Quick Action:** "Start Now" button (assigns for today and opens workout)

---

### 3. GET /member-workouts/my-workouts
**Purpose:** Get member's workouts with filters
**Access:** Member (own), Trainer (assigned members), Admin (all)

#### Request
```
GET /member-workouts/my-workouts?status=in_progress&date_from=2025-10-01&date_to=2025-10-31&assignment_type=trainer_assigned
```

#### Query Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| status | string | No | Filter by status: "assigned", "in_progress", "completed" |
| date_from | date | No | Start date (YYYY-MM-DD) |
| date_to | date | No | End date (YYYY-MM-DD) |
| assignment_type | string | No | Filter: "trainer_assigned" or "self_selected" |

#### Response (200 OK)
```json
{
  "workouts": [
    {
      "workout_id": "670workout001",
      "member_id": "670member123",
      "member_name": "John Doe",
      "assigned_by": "670trainer001",
      "assigned_by_name": "Trainer Mike",
      "assignment_type": "trainer_assigned",
      "assigned_date": "2025-10-10T09:00:00Z",
      "target_date": "2025-10-12T00:00:00Z",
      "category_id": "670cat123",
      "category_name": "Back",
      "subtype_id": "670sub789",
      "subtype_name": "Lats",
      "exercises": [
        {
          "exercise_id": "670ex020",
          "exercise_name": "Pull-ups",
          "description": "...",
          "default_sets": 4,
          "default_reps": 10,
          "default_weight": null,
          "completed_sets": [
            {
              "set_number": 1,
              "actual_reps": 10,
              "actual_weight": null,
              "completed_at": "2025-10-12T10:15:00Z"
            }
          ],
          "is_completed": false,
          "notes": null
        }
      ],
      "status": "in_progress",
      "completion_date": null,
      "trainer_notes": "Focus on full range of motion",
      "member_feedback": null
    }
  ],
  "total": 1
}
```

#### UI Implementation
```typescript
const [filters, setFilters] = useState({
  status: 'all',
  dateFrom: null,
  dateTo: null,
  assignmentType: 'all'
});

const fetchWorkouts = async () => {
  const params = new URLSearchParams();
  if (filters.status !== 'all') params.append('status', filters.status);
  if (filters.dateFrom) params.append('date_from', filters.dateFrom);
  if (filters.dateTo) params.append('date_to', filters.dateTo);
  if (filters.assignmentType !== 'all') params.append('assignment_type', filters.assignmentType);

  const response = await fetch(`/member-workouts/my-workouts?${params}`, {
    headers: { 'Authorization': `Bearer ${token}` }
  });

  const data = await response.json();
  setWorkouts(data.workouts);
  setTotalCount(data.total);
};
```

#### UI Elements Needed
- **Filter Bar:**
  - Status dropdown: All, Assigned, In Progress, Completed
  - Date range picker with presets (This Week, This Month, Last 30 Days)
  - Assignment type toggle: All / Trainer-assigned / Self-selected
  - "Clear Filters" button
- **Workout Cards:**
  - Header: "Category → Subtype"
  - Badge: Status (color-coded)
  - Date: Target date with relative time ("2 days ago", "Tomorrow")
  - Progress: "3/5 exercises completed"
  - Footer: Assignment info + action button
- **Empty State:** "No workouts found" with CTA to browse library
- **Loading State:** Skeleton cards

---

### 4. GET /member-workouts/{workout_id}
**Purpose:** Get specific workout details
**Access:** Member (owner), Trainer (assigned members), Admin

#### Request
```
GET /member-workouts/670workout123
```

#### Response (200 OK)
```json
{
  "workout_id": "670workout123",
  "member_id": "670member456",
  "member_name": "Sarah Johnson",
  "assigned_by": "670trainer001",
  "assigned_by_name": "Coach Mike",
  "assignment_type": "trainer_assigned",
  "assigned_date": "2025-10-08T08:00:00Z",
  "target_date": "2025-10-11T00:00:00Z",
  "category_id": "670cat456",
  "category_name": "Legs",
  "subtype_id": "670sub789",
  "subtype_name": "Quads",
  "exercises": [
    {
      "exercise_id": "670ex100",
      "exercise_name": "Barbell Squats",
      "description": "Stand with barbell on shoulders...",
      "default_sets": 4,
      "default_reps": 8,
      "default_weight": 60,
      "completed_sets": [
        {
          "set_number": 1,
          "actual_reps": 8,
          "actual_weight": 60,
          "completed_at": "2025-10-11T10:05:00Z"
        },
        {
          "set_number": 2,
          "actual_reps": 7,
          "actual_weight": 60,
          "completed_at": "2025-10-11T10:10:00Z"
        }
      ],
      "is_completed": false,
      "notes": "Felt good, might increase weight next time"
    },
    {
      "exercise_id": "670ex101",
      "exercise_name": "Leg Press",
      "description": "...",
      "default_sets": 3,
      "default_reps": 12,
      "default_weight": 100,
      "completed_sets": [],
      "is_completed": false,
      "notes": null
    }
  ],
  "status": "in_progress",
  "completion_date": null,
  "trainer_notes": "Focus on depth in squats",
  "member_feedback": null
}
```

#### UI Implementation
```typescript
const WorkoutDetailScreen = ({ workoutId }) => {
  const [workout, setWorkout] = useState(null);

  useEffect(() => {
    fetchWorkoutDetails();
  }, [workoutId]);

  const fetchWorkoutDetails = async () => {
    const response = await fetch(`/member-workouts/${workoutId}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const data = await response.json();
    setWorkout(data);
  };

  return (
    <div>
      <WorkoutHeader workout={workout} />
      <ExerciseList exercises={workout.exercises} />
      <CompleteWorkoutButton workoutId={workoutId} />
    </div>
  );
};
```

#### UI Elements Needed
- **Workout Header:**
  - Title: "Category → Subtype"
  - Status badge
  - Target date
  - Assigned by info
  - Trainer notes (if present)
- **Exercise Cards:** (for each exercise)
  - Exercise name + description (collapsible)
  - Default prescription: "4 sets × 8 reps @ 60kg"
  - Completed sets list with timestamps
  - "Log Set" button
  - Notes textarea
  - Checkbox: "Mark exercise complete"
- **Progress Indicator:** "2/5 exercises completed"
- **Action Buttons:**
  - "Complete Workout" (primary)
  - "Delete Workout" (if allowed, secondary/danger)
- **Sticky Footer:** Quick actions always visible

---

### 5. POST /member-workouts/{workout_id}/exercise/{exercise_id}/set
**Purpose:** Log a completed set for an exercise
**Access:** Member (owner only)

#### Request
```
POST /member-workouts/670workout123/exercise/670ex100/set
```

```json
{
  "set_number": 1,
  "actual_reps": 10,
  "actual_weight": 25.5
}
```

#### Response (200 OK)
```json
{
  "message": "Set logged successfully",
  "exercise": {
    "exercise_id": "670ex100",
    "exercise_name": "Barbell Curl",
    "description": "...",
    "default_sets": 3,
    "default_reps": 12,
    "default_weight": 20,
    "completed_sets": [
      {
        "set_number": 1,
        "actual_reps": 10,
        "actual_weight": 25.5,
        "completed_at": "2025-10-11T15:30:45Z"
      }
    ],
    "is_completed": false,
    "notes": null
  }
}
```

#### UI Implementation
```typescript
const LogSetModal = ({ workoutId, exerciseId, setNumber }) => {
  const [reps, setReps] = useState('');
  const [weight, setWeight] = useState('');

  const handleLogSet = async () => {
    const response = await fetch(
      `/member-workouts/${workoutId}/exercise/${exerciseId}/set`,
      {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          set_number: setNumber,
          actual_reps: parseInt(reps),
          actual_weight: weight ? parseFloat(weight) : null
        })
      }
    );

    if (response.ok) {
      showSuccessToast('Set logged!');
      closeModal();
      refreshWorkout(); // Reload workout data
    }
  };

  return (
    <Modal>
      <h3>Log Set {setNumber}</h3>
      <Input
        type="number"
        label="Reps"
        value={reps}
        onChange={(e) => setReps(e.target.value)}
        placeholder="e.g., 12"
      />
      <Input
        type="number"
        label="Weight (kg)"
        value={weight}
        onChange={(e) => setWeight(e.target.value)}
        placeholder="Optional"
      />
      <Button onClick={handleLogSet}>Log Set</Button>
    </Modal>
  );
};
```

#### UI Elements Needed
- **Log Set Modal/Sheet:**
  - Set number indicator: "Set 1 of 3"
  - Default reminder: "Default: 12 reps @ 20kg"
  - Number input: Reps (required)
  - Number input: Weight (optional, decimal allowed)
  - Timestamp: Auto-captured on save
  - Buttons: "Log Set" (primary), "Cancel" (secondary)
- **Quick Log Button:** "+" icon on exercise card
- **Recent Sets Display:** Show last 3 sets for reference
- **Success Feedback:** Checkmark animation + haptic feedback

---

### 6. PUT /member-workouts/{workout_id}/complete
**Purpose:** Mark entire workout as completed
**Access:** Member (owner only)

#### Request
```
PUT /member-workouts/670workout123/complete
```

```json
{
  "member_feedback": "Great workout! Felt strong today."
}
```

#### Response (200 OK)
```json
{
  "workout_id": "670workout123",
  "member_id": "670member456",
  "status": "completed",
  "completion_date": "2025-10-11T16:00:00Z",
  "member_feedback": "Great workout! Felt strong today.",
  "exercises": [
    {
      "exercise_id": "670ex100",
      "exercise_name": "Barbell Squats",
      "is_completed": true,
      ...
    }
  ],
  ...
}
```

#### UI Implementation
```typescript
const completeWorkout = async () => {
  // Show confirmation dialog first
  const confirmed = await showConfirmDialog({
    title: 'Complete Workout?',
    message: 'Mark this workout as completed?',
    confirmText: 'Complete',
    cancelText: 'Not Yet'
  });

  if (!confirmed) return;

  // Optional: Ask for feedback
  const feedback = await showFeedbackDialog();

  const response = await fetch(
    `/member-workouts/${workoutId}/complete`,
    {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        member_feedback: feedback
      })
    }
  );

  if (response.ok) {
    showSuccessAnimation(); // Confetti or celebration
    showSuccessToast('Workout completed! 🎉');
    navigateTo('/workouts/history');
  }
};
```

#### UI Elements Needed
- **Complete Button:**
  - Fixed at bottom of screen
  - Prominent, primary color
  - Disabled until at least some exercises logged (optional)
  - Text: "Complete Workout" with checkmark icon
- **Confirmation Dialog:**
  - Warning if exercises not fully completed
  - "Are you sure? X exercises not completed"
- **Feedback Modal:**
  - Textarea: "How did it go?"
  - Emoji selector for mood (optional)
  - Skip button
- **Success Animation:**
  - Confetti or checkmark animation
  - Summary card: "X exercises, Y sets, Z total reps"
  - CTA: "View History" or "What's Next?"

---

### 7. GET /member-workouts/weekly-overview
**Purpose:** 7-day workout overview
**Access:** Member (own), Trainer (assigned members), Admin

#### Request
```
GET /member-workouts/weekly-overview?week_offset=0&member_id=670member123
```

#### Query Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| member_id | string | No | Required for trainer/admin, auto-filled for members |
| week_offset | integer | No | 0=current week, -1=last week, 1=next week |

#### Response (200 OK)
```json
{
  "week_start": "2025-10-06",
  "week_end": "2025-10-12",
  "member_id": "670member123",
  "member_name": "John Doe",
  "summary": {
    "total_assigned": 5,
    "completed": 3,
    "in_progress": 1,
    "pending": 1
  },
  "daily_workouts": [
    {
      "date": "2025-10-06",
      "workouts": [
        {
          "workout_id": "670workout001",
          "category_name": "Arms",
          "subtype_name": "Biceps",
          "status": "completed",
          "assignment_type": "trainer_assigned",
          "exercise_count": 5,
          "completed_exercises": 5,
          "completion_date": "2025-10-06T18:30:00Z"
        }
      ]
    },
    {
      "date": "2025-10-07",
      "workouts": []
    },
    {
      "date": "2025-10-08",
      "workouts": [
        {
          "workout_id": "670workout002",
          "category_name": "Chest",
          "subtype_name": "Upper",
          "status": "completed",
          "assignment_type": "self_selected",
          "exercise_count": 6,
          "completed_exercises": 6,
          "completion_date": "2025-10-08T17:00:00Z"
        }
      ]
    },
    {
      "date": "2025-10-09",
      "workouts": []
    },
    {
      "date": "2025-10-10",
      "workouts": [
        {
          "workout_id": "670workout003",
          "category_name": "Legs",
          "subtype_name": "Quads",
          "status": "in_progress",
          "assignment_type": "trainer_assigned",
          "exercise_count": 7,
          "completed_exercises": 3,
          "completion_date": null
        }
      ]
    },
    {
      "date": "2025-10-11",
      "workouts": [
        {
          "workout_id": "670workout004",
          "category_name": "Back",
          "subtype_name": "Lats",
          "status": "assigned",
          "assignment_type": "trainer_assigned",
          "exercise_count": 5,
          "completed_exercises": 0,
          "completion_date": null
        }
      ]
    },
    {
      "date": "2025-10-12",
      "workouts": []
    }
  ]
}
```

#### UI Implementation
```typescript
const WeeklyOverview = () => {
  const [weekOffset, setWeekOffset] = useState(0);
  const [overview, setOverview] = useState(null);

  const fetchOverview = async () => {
    const response = await fetch(
      `/member-workouts/weekly-overview?week_offset=${weekOffset}`,
      { headers: { 'Authorization': `Bearer ${token}` } }
    );
    setOverview(await response.json());
  };

  useEffect(() => {
    fetchOverview();
  }, [weekOffset]);

  return (
    <div>
      <WeekNavigation
        onPrevious={() => setWeekOffset(weekOffset - 1)}
        onNext={() => setWeekOffset(weekOffset + 1)}
        onToday={() => setWeekOffset(0)}
        currentRange={`${overview?.week_start} - ${overview?.week_end}`}
      />

      <WeeklySummary summary={overview?.summary} />

      <div className="week-grid">
        {overview?.daily_workouts.map(day => (
          <DayCard key={day.date} day={day} />
        ))}
      </div>
    </div>
  );
};
```

#### UI Elements Needed
- **Week Navigation:**
  - Previous/Next week arrows
  - "Today" button to jump to current week
  - Week range display: "Oct 6 - Oct 12, 2025"
- **Weekly Summary Card:**
  - 4 metrics with icons
  - Progress bar: Completed vs Total
  - Color coding: Green (completed), Orange (in progress), Red (pending)
- **7 Day Cards Grid:**
  - Day name + date
  - Empty state: "Rest Day" with rest icon
  - Workout badges: "Arms → Biceps" with status indicator
  - Click to view workout details
- **Status Indicators:**
  - ✅ Completed (green)
  - ⏳ In Progress (orange)
  - 📋 Pending (blue/gray)
- **Responsive:** Desktop: 7 columns, Mobile: Vertical list

---

### 8. GET /member-workouts/today
**Purpose:** Get today's scheduled workouts
**Access:** Member (own), Trainer (assigned members), Admin

#### Request
```
GET /member-workouts/today?member_id=670member123
```

#### Response (200 OK)
```json
{
  "date": "2025-10-11",
  "member_id": "670member123",
  "member_name": "John Doe",
  "workouts": [
    {
      "workout_id": "670workout555",
      "category_name": "Shoulders",
      "subtype_name": "Lateral Delts",
      "status": "assigned",
      "exercises": [
        {
          "exercise_id": "670ex200",
          "exercise_name": "Lateral Raises",
          ...
        }
      ],
      ...
    }
  ],
  "has_workouts": true,
  "suggestion": "You have 1 pending workout for today: Shoulders → Lateral Delts"
}
```

#### UI Implementation
```typescript
const TodayScreen = () => {
  const [todayData, setTodayData] = useState(null);

  useEffect(() => {
    fetchToday();
    // Refresh every 5 minutes or on screen focus
    const interval = setInterval(fetchToday, 300000);
    return () => clearInterval(interval);
  }, []);

  const fetchToday = async () => {
    const response = await fetch('/member-workouts/today', {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    setTodayData(await response.json());
  };

  if (!todayData?.has_workouts) {
    return <EmptyState message="No workouts scheduled for today" />;
  }

  return (
    <div>
      <h2>Today's Workouts - {todayData.date}</h2>
      {todayData.suggestion && (
        <SuggestionBanner message={todayData.suggestion} />
      )}
      {todayData.workouts.map(workout => (
        <TodayWorkoutCard key={workout.workout_id} workout={workout} />
      ))}
    </div>
  );
};
```

#### UI Elements Needed
- **Header:**
  - Large date: "Today, October 11"
  - Greeting: "Good morning, John!"
- **Suggestion Banner:** (if present)
  - Info icon
  - Motivational message
  - Dismissible
- **Workout Cards:**
  - Category → Subtype header
  - Exercise count
  - Status indicator
  - CTA button:
    - "Start Workout" (if assigned)
    - "Continue" (if in progress)
    - "View" (if completed)
- **Empty State:**
  - Icon + message: "No workouts for today"
  - Suggestions: "Browse library" or "Rest day - check recommendations"
- **Quick Actions FAB:**
  - "Add Workout" floating button

---

### 9. GET /member-workouts/pending
**Purpose:** Get pending and overdue workouts
**Access:** Member (own), Trainer (assigned members), Admin

#### Request
```
GET /member-workouts/pending?overdue_only=false
```

#### Response (200 OK)
```json
{
  "member_id": "670member123",
  "member_name": "John Doe",
  "overdue_workouts": [
    {
      "workout_id": "670workout111",
      "target_date": "2025-10-08",
      "days_overdue": 3,
      "category_name": "Core",
      "subtype_name": "Abs",
      "status": "assigned",
      "assignment_type": "trainer_assigned"
    }
  ],
  "today_workouts": [
    {
      "workout_id": "670workout222",
      "target_date": "2025-10-11",
      "category_name": "Back",
      "subtype_name": "Lower Back",
      "status": "assigned",
      "assignment_type": "self_selected"
    }
  ],
  "upcoming_workouts": [
    {
      "workout_id": "670workout333",
      "target_date": "2025-10-13",
      "days_until": 2,
      "category_name": "Arms",
      "subtype_name": "Triceps",
      "status": "assigned",
      "assignment_type": "trainer_assigned"
    }
  ],
  "in_progress_workouts": [
    {
      "workout_id": "670workout444",
      "target_date": "2025-10-10",
      "category_name": "Legs",
      "subtype_name": "Hamstrings",
      "status": "in_progress",
      "assignment_type": "self_selected",
      "exercise_count": 6,
      "completed_exercises": 2
    }
  ]
}
```

#### UI Implementation
```typescript
const PendingWorkouts = () => {
  const [pending, setPending] = useState(null);

  useEffect(() => {
    fetchPending();
  }, []);

  const fetchPending = async () => {
    const response = await fetch('/member-workouts/pending', {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    setPending(await response.json());
  };

  return (
    <div>
      {pending.overdue_workouts.length > 0 && (
        <Section title="Overdue" color="red" icon="⚠️">
          {pending.overdue_workouts.map(w => (
            <OverdueCard key={w.workout_id} workout={w} />
          ))}
        </Section>
      )}

      {pending.today_workouts.length > 0 && (
        <Section title="Due Today" color="orange" icon="📅">
          {pending.today_workouts.map(w => (
            <TodayCard key={w.workout_id} workout={w} />
          ))}
        </Section>
      )}

      {pending.in_progress_workouts.length > 0 && (
        <Section title="In Progress" color="green" icon="▶️">
          {pending.in_progress_workouts.map(w => (
            <InProgressCard key={w.workout_id} workout={w} />
          ))}
        </Section>
      )}

      {pending.upcoming_workouts.length > 0 && (
        <Section title="Upcoming" color="blue" icon="📆">
          {pending.upcoming_workouts.map(w => (
            <UpcomingCard key={w.workout_id} workout={w} />
          ))}
        </Section>
      )}
    </div>
  );
};
```

#### UI Elements Needed
- **4 Collapsible Sections:** Each with count badge
- **Overdue Cards (Red theme):**
  - Urgent indicator
  - "X days overdue" badge
  - "Start Now" button
- **Today Cards (Orange theme):**
  - Clock icon
  - "Due today" badge
  - "Start" button
- **In Progress Cards (Green theme):**
  - Progress bar: "2/6 exercises"
  - "Continue" button
  - Last activity timestamp
- **Upcoming Cards (Blue theme):**
  - "In X days" badge
  - "View Details" button
- **Empty State:** "All caught up! 🎉"
- **Filters:** Toggle "Overdue Only"

---

### 10. GET /member-workouts/recommendations
**Purpose:** Get smart workout recommendations
**Access:** Member (own), Trainer (assigned members), Admin

#### Request
```
GET /member-workouts/recommendations
```

#### Response (200 OK)
```json
{
  "member_id": "670member123",
  "member_name": "John Doe",
  "analysis": {
    "last_7_days_completed": [
      "Arms → Biceps",
      "Chest → Upper",
      "Back → Lats"
    ],
    "not_trained_categories": [
      "Legs",
      "Shoulders",
      "Core"
    ],
    "most_trained_category": "Arms",
    "least_trained_category": "Chest"
  },
  "recommendations": [
    {
      "category_name": "Legs",
      "subtype_name": "Quads",
      "reason": "Not trained in last 14 days",
      "last_trained": "2025-09-27",
      "days_since": 14
    },
    {
      "category_name": "Shoulders",
      "subtype_name": "Lateral Delts",
      "reason": "Not trained in last 7 days",
      "last_trained": null,
      "days_since": null
    }
  ],
  "rest_day_recommendation": false,
  "message": "You've completed 3 workouts in last 7 days. Consider training Legs or Shoulders next."
}
```

#### UI Implementation
```typescript
const RecommendationsScreen = () => {
  const [recommendations, setRecommendations] = useState(null);

  useEffect(() => {
    fetchRecommendations();
  }, []);

  const fetchRecommendations = async () => {
    const response = await fetch('/member-workouts/recommendations', {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    setRecommendations(await response.json());
  };

  const assignRecommended = async (categoryId, subtypeId) => {
    // Quick assign from recommendation
    const response = await fetch('/member-workouts/self-assign', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        target_date: getTodayDate(),
        category_id: categoryId,
        subtype_id: subtypeId
      })
    });

    if (response.ok) {
      showSuccessToast('Workout added!');
    }
  };

  return (
    <div>
      <AnalysisSummary analysis={recommendations.analysis} />
      <MessageCard message={recommendations.message} />
      {recommendations.rest_day_recommendation && (
        <RestDayAlert />
      )}
      <RecommendationsList
        recommendations={recommendations.recommendations}
        onAssign={assignRecommended}
      />
    </div>
  );
};
```

#### UI Elements Needed
- **Analysis Card:**
  - Section: "Last 7 Days Activity"
  - List of completed workouts
  - Highlight: Most/least trained categories
- **Insight Message:**
  - Prominent card with personalized message
  - Icon based on activity level
- **Rest Day Alert:** (if applicable)
  - Warning icon
  - Message: "You've been working hard! Consider rest."
  - Option to dismiss or view recovery tips
- **Recommendation Cards:**
  - Category → Subtype name
  - Reason badge (e.g., "Not trained in 14 days")
  - Priority indicator (color-coded)
  - "Assign for Today" button
  - "Schedule for Later" button
- **Not Trained Categories:** Visual list with icons
- **Refresh Button:** Update recommendations

---

### 11. GET /member-workouts/stats
**Purpose:** Get workout statistics and analytics
**Access:** Member (own), Trainer (assigned members), Admin

#### Request
```
GET /member-workouts/stats?date_from=2025-09-01&date_to=2025-10-11
```

#### Response (200 OK)
```json
{
  "member_id": "670member123",
  "member_name": "John Doe",
  "date_from": "2025-09-01",
  "date_to": "2025-10-11",
  "total_workouts": 25,
  "completed_workouts": 20,
  "in_progress": 3,
  "assigned": 2,
  "total_exercises_completed": 150,
  "average_sets_per_workout": 12.5,
  "most_trained_category": "Arms",
  "least_trained_category": "Legs",
  "workout_streak": 5,
  "category_breakdown": {
    "Arms": 8,
    "Chest": 6,
    "Back": 4,
    "Legs": 2,
    "Shoulders": 3,
    "Core": 2
  }
}
```

#### UI Implementation
```typescript
const StatsScreen = () => {
  const [stats, setStats] = useState(null);
  const [dateRange, setDateRange] = useState({
    from: getFirstDayOfMonth(),
    to: getTodayDate()
  });

  const fetchStats = async () => {
    const params = new URLSearchParams({
      date_from: dateRange.from,
      date_to: dateRange.to
    });

    const response = await fetch(`/member-workouts/stats?${params}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    setStats(await response.json());
  };

  useEffect(() => {
    fetchStats();
  }, [dateRange]);

  return (
    <div>
      <DateRangePicker
        from={dateRange.from}
        to={dateRange.to}
        onChange={setDateRange}
        presets={['This Week', 'This Month', 'Last 30 Days', 'All Time']}
      />

      <MetricsGrid>
        <MetricCard
          title="Total Workouts"
          value={stats.total_workouts}
          icon="💪"
        />
        <MetricCard
          title="Completion Rate"
          value={`${Math.round((stats.completed_workouts / stats.total_workouts) * 100)}%`}
          icon="✅"
        />
        <MetricCard
          title="Workout Streak"
          value={`${stats.workout_streak} days`}
          icon="🔥"
        />
        <MetricCard
          title="Avg Sets/Workout"
          value={stats.average_sets_per_workout}
          icon="📊"
        />
      </MetricsGrid>

      <CategoryBreakdownChart data={stats.category_breakdown} />

      <InsightCards stats={stats} />
    </div>
  );
};
```

#### UI Elements Needed
- **Date Range Filter:**
  - Date picker with start/end dates
  - Quick presets: This Week, This Month, Last 30 Days, All Time
  - Apply button
- **Metrics Grid:** 4-6 key metric cards
  - Total workouts
  - Completion rate (with percentage)
  - Workout streak (fire icon if active)
  - Exercises completed
  - Average sets per workout
  - Most trained category
- **Category Breakdown:**
  - Pie chart or bar chart
  - Color-coded by category
  - Interactive: Click to filter
- **Insight Cards:**
  - "Most Trained": Arms (8 workouts)
  - "Needs Attention": Legs (2 workouts)
  - Status distribution: Completed vs In Progress vs Pending
- **Export Button:** "Download Report" (PDF/CSV)

---

### 12. GET /member-workouts/history
**Purpose:** Get paginated workout history
**Access:** Member (own), Trainer (assigned members), Admin

#### Request
```
GET /member-workouts/history?limit=10&offset=0
```

#### Response (200 OK)
```json
{
  "workouts": [
    {
      "workout_id": "670workout999",
      "category_name": "Back",
      "subtype_name": "Lats",
      "completion_date": "2025-10-10T18:00:00Z",
      "exercises": [...],
      "status": "completed",
      "member_feedback": "Great session!"
    }
  ],
  "total": 45,
  "limit": 10,
  "offset": 0
}
```

#### UI Implementation
```typescript
const HistoryScreen = () => {
  const [history, setHistory] = useState({ workouts: [], total: 0 });
  const [page, setPage] = useState(0);
  const limit = 10;

  const fetchHistory = async () => {
    const response = await fetch(
      `/member-workouts/history?limit=${limit}&offset=${page * limit}`,
      { headers: { 'Authorization': `Bearer ${token}` } }
    );
    setHistory(await response.json());
  };

  useEffect(() => {
    fetchHistory();
  }, [page]);

  return (
    <div>
      <h2>Workout History</h2>
      {history.workouts.map(workout => (
        <HistoryCard key={workout.workout_id} workout={workout} />
      ))}
      <Pagination
        current={page}
        total={Math.ceil(history.total / limit)}
        onChange={setPage}
      />
    </div>
  );
};
```

#### UI Elements Needed
- **History Cards:**
  - Category → Subtype header
  - Completion date (relative: "2 days ago")
  - Exercise count badge
  - Member feedback (if present)
  - "View Details" button
- **Pagination:**
  - Page numbers
  - Previous/Next buttons
  - "Showing X-Y of Z workouts"
  - Page size selector: 10, 25, 50
- **Empty State:** "No completed workouts yet. Start your first workout!"
- **Search/Filter:** (optional)
  - Search by category/subtype
  - Filter by date range

---

## User Flows

### Flow 1: Member Self-Assigns and Completes Workout

```
1. Member opens app
2. Navigates to "Browse Library"
3. Sees category cards (Arms, Chest, Legs, etc.)
4. Taps "Arms" category
5. Sees subtype options (Biceps, Triceps, Forearms)
6. Taps "Biceps"
7. Sees exercise preview (all exercises listed)
8. Selects date (defaults to today)
9. Taps "Add to Schedule" button
   → API: POST /member-workouts/self-assign
10. Success message: "Workout added!"
11. Redirects to "Today" screen
12. Sees new workout card
13. Taps "Start Workout"
    → API: GET /member-workouts/{workout_id}
14. Sees exercise list with defaults
15. For first exercise (Barbell Curl):
    - Taps "Log Set 1"
    - Enters: 12 reps, 20kg
    - Taps "Log"
    → API: POST /member-workouts/{workout_id}/exercise/{exercise_id}/set
16. Repeats for 3 sets
17. Taps "Mark Complete" checkbox
    → API: PUT /member-workouts/{workout_id}/exercise/{exercise_id}
18. Repeats for all exercises
19. Taps "Complete Workout" button
20. Enters feedback: "Great workout!"
21. Taps "Complete"
    → API: PUT /member-workouts/{workout_id}/complete
22. Sees success animation
23. Redirected to history or dashboard
```

### Flow 2: Trainer Assigns Workout to Member

```
1. Trainer logs in
2. Navigates to "Assign Workout"
3. Selects member from dropdown
   → API: GET /users?role=member
4. Sees member info card
5. Selects date (e.g., tomorrow)
6. Selects category: "Legs"
7. Selects subtype: "Quads"
8. Sees exercise preview (all exercises from Quads)
9. Enters trainer notes: "Focus on depth, use proper form"
10. Taps "Assign Workout"
    → API: POST /member-workouts/assign
11. Success message: "Workout assigned to John Doe"
12. Option to:
    - Assign another workout
    - View member's schedule
    - Send notification to member
```

### Flow 3: Member Views Weekly Overview

```
1. Member opens "Weekly Overview"
   → API: GET /member-workouts/weekly-overview?week_offset=0
2. Sees 7-day grid (Mon-Sun)
3. Monday: "Arms → Biceps" (completed ✅)
4. Tuesday: Empty (Rest day)
5. Wednesday: "Chest → Upper" (completed ✅)
6. Thursday: Empty
7. Friday: "Legs → Quads" (in progress ⏳)
8. Saturday: "Back → Lats" (pending 📋)
9. Sunday: Empty
10. Sees summary: "5 assigned, 2 completed, 1 in progress, 2 pending"
11. Taps "Previous Week" to see last week
    → API: GET /member-workouts/weekly-overview?week_offset=-1
12. Reviews past performance
13. Taps "Next Week" to plan ahead
```

### Flow 4: Member Checks Recommendations

```
1. Member opens "Recommendations"
   → API: GET /member-workouts/recommendations
2. Sees analysis:
   - "Last 7 days: 4 workouts completed"
   - "Most trained: Arms (2 workouts)"
   - "Not trained: Legs, Shoulders, Core"
3. Sees recommendations:
   - Recommendation 1: "Legs → Quads"
     Reason: "Not trained in 10 days"
     Button: "Assign for Today"
   - Recommendation 2: "Shoulders → Lateral Delts"
     Reason: "Not trained in 7 days"
4. Taps "Assign for Today" on Legs workout
   → API: POST /member-workouts/self-assign (auto-filled with today's date)
5. Success: "Legs workout added to today's schedule!"
6. Option to start workout immediately
```

---

## Design Guidelines

### Color Scheme

**Status Colors:**
- 🟢 **Completed:** Green (#10B981)
- 🟠 **In Progress:** Orange (#F59E0B)
- 🔵 **Assigned/Pending:** Blue (#3B82F6)
- 🔴 **Overdue:** Red (#EF4444)

**Category Colors:** (assign unique colors to each category)
- Arms: Blue
- Chest: Red
- Back: Purple
- Legs: Green
- Shoulders: Orange
- Core: Yellow

### Typography

- **Headers:** Bold, 24-32px
- **Subheaders:** Semi-bold, 18-20px
- **Body:** Regular, 14-16px
- **Small Text:** Regular, 12-14px
- **Numbers/Metrics:** Bold or Medium

### Icons

Use consistent icon library (e.g., Heroicons, Feather Icons):
- 💪 Workout/Exercise
- 📅 Calendar/Date
- ✅ Completed
- ⏳ In Progress
- 📋 Pending
- 🔥 Streak
- 📊 Stats/Chart
- ➕ Add
- ✏️ Edit
- 🗑️ Delete
- 👤 User
- 🏋️ Trainer

### Responsive Breakpoints

- **Mobile:** < 768px (Stack vertically, full-width cards)
- **Tablet:** 768px - 1024px (2-column layout)
- **Desktop:** > 1024px (3-column grid, sidebar navigation)

### Loading States

- **Skeleton Screens:** For cards and lists
- **Spinners:** For button actions
- **Progress Bars:** For data loading
- **Shimmer Effect:** Optional for premium feel

### Empty States

Each screen needs friendly empty state:
- Illustration or icon
- Helpful message
- Clear CTA button
- Example: "No workouts yet. Browse library to get started!"

### Accessibility

- **ARIA labels:** All interactive elements
- **Keyboard navigation:** Tab order, focus states
- **Color contrast:** WCAG AA minimum (4.5:1)
- **Screen reader:** Meaningful labels
- **Touch targets:** Minimum 44×44px

### Animations

- **Page transitions:** Smooth fade/slide (300ms)
- **Button press:** Scale down slightly
- **Success:** Confetti or checkmark animation
- **Loading:** Pulse or rotate
- **Micro-interactions:** Hover effects, ripples

---

## API Base URL & Authentication

### Base URL
```
https://api.yourgym.com/v1
```

### Authentication
All requests require Bearer token:
```javascript
headers: {
  'Authorization': 'Bearer <JWT_TOKEN>',
  'Content-Type': 'application/json'
}
```

### Error Handling
```json
{
  "detail": "Error message here",
  "status_code": 400
}
```

Common status codes:
- 200: Success
- 201: Created
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 500: Server Error

---

## Prompt for Lovable AI

```
I need you to build a comprehensive Member Workouts Management system with the following features:

**Core Features:**
1. Dashboard showing today's workouts and weekly progress
2. Workout library browser with category/subtype selection
3. Trainer assignment interface for assigning workouts to members
4. Active workout screen with real-time exercise tracking and set logging
5. My Workouts list view with filtering (status, date range, assignment type)
6. Weekly overview calendar (7-day view)
7. Monthly calendar for workout planning
8. Pending workouts screen (overdue, today, upcoming, in-progress)
9. Smart recommendations based on workout history
10. Statistics dashboard with analytics
11. Workout history with pagination
12. Trainer view for monitoring member progress

**User Roles:**
- Member: Self-assign workouts, track exercises, view own data
- Trainer: Assign workouts to members, view member progress
- Admin: Full access to all features

**Key Workflow:**
When a user selects a subtype (e.g., "Biceps"), ALL exercises under that subtype are automatically included in the workout. No manual exercise selection is required.

**Design Requirements:**
- Modern, clean UI with card-based layouts
- Responsive design (mobile-first)
- Status color coding: Green (completed), Orange (in progress), Blue (pending), Red (overdue)
- Smooth animations and transitions
- Loading states and empty states for all screens
- Accessible with keyboard navigation and screen reader support

**Technical Requirements:**
- Use the API endpoints provided in the integration guide
- Handle authentication with Bearer tokens
- Implement proper error handling and user feedback
- Use optimistic UI updates where appropriate
- Pagination for large lists
- Date pickers for scheduling
- Form validation

**UI Components Needed:**
- Category/Subtype selector cards
- Exercise tracking cards with set logging
- Weekly/monthly calendar views
- Filter bars with dropdowns and date pickers
- Metric cards for statistics
- Progress bars and indicators
- Action buttons (Start, Continue, Complete, Delete)
- Modal/sheet for logging sets
- Success animations for workout completion

Please implement all 12 screens with full API integration following the designs and flows specified in the guide.
```

---

**End of Guide**

This guide provides everything needed for UI designers and developers to build the complete Member Workouts system. All API endpoints, request/response formats, UI elements, user flows, and design guidelines are included.
