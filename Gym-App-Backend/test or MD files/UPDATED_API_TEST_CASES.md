# Updated Test Cases for Workout Assignment APIs

## Summary of Changes

**Key Changes:**
1. The `exercise_ids` field has been **removed** from all workout assignment APIs
2. When a user selects a `subtype_id`, **all exercises** under that subtype are **automatically included** in the workout
3. **NEW: Duplicate Restriction** - The same subtype can only be assigned ONCE per day per member
   - Different subtypes can be assigned on the same day (e.g., Biceps + Chest ✅)
   - Same subtype twice on same day returns **409 Conflict** error

---

## API Endpoints Updated

### 1. POST /member-workouts/assign
**Access:** Admin, Trainer

### 2. POST /member-workouts/self-assign
**Access:** Member

---

## Updated Request Formats

### POST /member-workouts/assign (Trainer Assigns)

**Old Request Format (DEPRECATED):**
```json
{
  "member_id": "string",
  "target_date": "2025-10-10",
  "category_id": "string",
  "subtype_id": "string",
  "exercise_ids": ["ex1", "ex2", "ex3"],  ❌ REMOVED
  "trainer_notes": "Focus on form"
}
```

**New Request Format (CURRENT):**
```json
{
  "member_id": "string",
  "target_date": "2025-10-10",
  "category_id": "string",
  "subtype_id": "string",
  "trainer_notes": "Focus on form"
}
```

**Behavior:** All exercises from the selected `subtype_id` are automatically added to the workout.

---

### POST /member-workouts/self-assign (Member Self-Assigns)

**Old Request Format (DEPRECATED):**
```json
{
  "target_date": "2025-10-10",
  "category_id": "string",
  "subtype_id": "string",
  "exercise_ids": ["ex1", "ex2", "ex3"]  ❌ REMOVED
}
```

**New Request Format (CURRENT):**
```json
{
  "target_date": "2025-10-10",
  "category_id": "string",
  "subtype_id": "string"
}
```

**Behavior:** All exercises from the selected `subtype_id` are automatically added to the workout.

---

## Updated Test Cases

### POST /member-workouts/assign

#### Positive Test Cases

1. **Valid Assignment - All Required Fields**
   ```json
   {
     "member_id": "670abc123def456",
     "target_date": "2025-10-15",
     "category_id": "670cat123",
     "subtype_id": "670sub456",
     "trainer_notes": "Focus on form"
   }
   ```
   - **Expected:** 201 Created
   - **Verify:** All exercises from subtype are included in workout
   - **Verify:** `assignment_type: "trainer_assigned"`

2. **Assignment Without Optional trainer_notes**
   ```json
   {
     "member_id": "670abc123def456",
     "target_date": "2025-10-15",
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 201 Created
   - **Verify:** trainer_notes is null/empty

3. **Assignment for Today**
   ```json
   {
     "member_id": "670abc123def456",
     "target_date": "2025-10-11",
     "category_id": "670cat123",
     "subtype_id": "670sub456",
     "trainer_notes": "Today's workout"
   }
   ```
   - **Expected:** 201 Created
   - **Verify:** Shows in `/today` endpoint

4. **Assignment for Future Date**
   ```json
   {
     "member_id": "670abc123def456",
     "target_date": "2025-10-20",
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 201 Created
   - **Verify:** Scheduled for future date

#### Negative Test Cases

5. **Missing Required Field - member_id**
   ```json
   {
     "target_date": "2025-10-15",
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 400 Bad Request
   - **Error:** "member_id is required"

6. **Missing Required Field - category_id**
   ```json
   {
     "member_id": "670abc123def456",
     "target_date": "2025-10-15",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 400 Bad Request

7. **Missing Required Field - subtype_id**
   ```json
   {
     "member_id": "670abc123def456",
     "target_date": "2025-10-15",
     "category_id": "670cat123"
   }
   ```
   - **Expected:** 400 Bad Request

8. **Invalid member_id Format**
   ```json
   {
     "member_id": "invalid_id",
     "target_date": "2025-10-15",
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 400 Bad Request
   - **Error:** "Invalid ObjectId format"

9. **Non-existent member_id**
   ```json
   {
     "member_id": "670999999999999",
     "target_date": "2025-10-15",
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 404 Not Found
   - **Error:** "Member not found"

10. **Non-existent category_id**
    ```json
    {
      "member_id": "670abc123def456",
      "target_date": "2025-10-15",
      "category_id": "670999999999",
      "subtype_id": "670sub456"
    }
    ```
    - **Expected:** 404 Not Found
    - **Error:** "Category not found"

11. **Non-existent subtype_id**
    ```json
    {
      "member_id": "670abc123def456",
      "target_date": "2025-10-15",
      "category_id": "670cat123",
      "subtype_id": "670999999999"
    }
    ```
    - **Expected:** 404 Not Found
    - **Error:** "Subtype not found"

12. **Invalid Date Format**
    ```json
    {
      "member_id": "670abc123def456",
      "target_date": "10-15-2025",
      "category_id": "670cat123",
      "subtype_id": "670sub456"
    }
    ```
    - **Expected:** 400 Bad Request
    - **Error:** "Invalid date format, use YYYY-MM-DD"

13. **Subtype With No Exercises**
    - **Scenario:** subtype_id points to a subtype with empty exercises array
    - **Expected:** 400 Bad Request
    - **Error:** "No exercises found in this subtype"

14. **Duplicate Subtype Assignment - Same Day**
    ```json
    {
      "member_id": "670abc123def456",
      "target_date": "2025-10-15",
      "category_id": "670cat123",
      "subtype_id": "670sub456"
    }
    ```
    - **Scenario:** Assign "Biceps" to member for Oct 15, then try to assign "Biceps" again for same date
    - **Expected:** 409 Conflict
    - **Error:** "Workout already assigned: Arms → Biceps is already scheduled for 2025-10-15. Please choose a different subtype or date."

15. **Multiple Subtypes Same Day - Allowed**
    ```json
    // First assignment
    {
      "member_id": "670abc123def456",
      "target_date": "2025-10-15",
      "category_id": "670cat_arms",
      "subtype_id": "670sub_biceps"
    }

    // Second assignment
    {
      "member_id": "670abc123def456",
      "target_date": "2025-10-15",
      "category_id": "670cat_chest",
      "subtype_id": "670sub_upper"
    }
    ```
    - **Scenario:** Assign "Biceps" and "Chest" to same member for same day
    - **Expected:** Both succeed (201 Created)
    - **Verify:** Member has 2 workouts for Oct 15

16. **Same Subtype Different Dates - Allowed**
    ```json
    // First assignment
    {
      "member_id": "670abc123def456",
      "target_date": "2025-10-15",
      "category_id": "670cat123",
      "subtype_id": "670sub456"
    }

    // Second assignment
    {
      "member_id": "670abc123def456",
      "target_date": "2025-10-16",
      "category_id": "670cat123",
      "subtype_id": "670sub456"
    }
    ```
    - **Scenario:** Assign same "Biceps" subtype for Oct 15 and Oct 16
    - **Expected:** Both succeed (201 Created)
    - **Verify:** Member has "Biceps" workout on both dates

#### Authorization Test Cases

14. **Unauthorized - No Token**
    - **Expected:** 401 Unauthorized

15. **Forbidden - Member Role Attempting to Assign**
    - **User Role:** member
    - **Expected:** 403 Forbidden
    - **Error:** "Only trainers and admins can assign workouts"

16. **Valid - Trainer Role**
    - **User Role:** trainer
    - **Expected:** 201 Created

17. **Valid - Admin Role**
    - **User Role:** admin
    - **Expected:** 201 Created

---

### POST /member-workouts/self-assign

#### Positive Test Cases

1. **Valid Self-Assignment**
   ```json
   {
     "target_date": "2025-10-15",
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 201 Created
   - **Verify:** `assignment_type: "self_selected"`
   - **Verify:** `assigned_by` equals member's own ID
   - **Verify:** All exercises from subtype included

2. **Self-Assignment for Today**
   ```json
   {
     "target_date": "2025-10-11",
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 201 Created
   - **Verify:** Appears in `/today` endpoint

3. **Self-Assignment for Future Date**
   ```json
   {
     "target_date": "2025-10-25",
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 201 Created

4. **Multiple Self-Assignments Different Days**
   - **Scenario:** Create 3 workouts with different target_date values
   - **Expected:** All created successfully
   - **Verify:** Each has unique workout_id

5. **Same Subtype Multiple Times**
   - **Scenario:** Assign same category/subtype for different dates
   - **Expected:** Separate workout records created

#### Negative Test Cases

6. **Missing Required Field - target_date**
   ```json
   {
     "category_id": "670cat123",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 400 Bad Request

7. **Missing Required Field - category_id**
   ```json
   {
     "target_date": "2025-10-15",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 400 Bad Request

8. **Missing Required Field - subtype_id**
   ```json
   {
     "target_date": "2025-10-15",
     "category_id": "670cat123"
   }
   ```
   - **Expected:** 400 Bad Request

9. **Invalid category_id**
   ```json
   {
     "target_date": "2025-10-15",
     "category_id": "670999999999",
     "subtype_id": "670sub456"
   }
   ```
   - **Expected:** 404 Not Found

10. **Invalid subtype_id**
    ```json
    {
      "target_date": "2025-10-15",
      "category_id": "670cat123",
      "subtype_id": "670999999999"
    }
    ```
    - **Expected:** 404 Not Found

11. **Invalid Date Format**
    ```json
    {
      "target_date": "2025/10/15",
      "category_id": "670cat123",
      "subtype_id": "670sub456"
    }
    ```
    - **Expected:** 400 Bad Request

12. **Malformed ObjectId**
    ```json
    {
      "target_date": "2025-10-15",
      "category_id": "12345",
      "subtype_id": "670sub456"
    }
    ```
    - **Expected:** 400 Bad Request

13. **Subtype With No Exercises**
    - **Scenario:** subtype_id has empty exercises array
    - **Expected:** 400 Bad Request
    - **Error:** "No exercises found in this subtype"

14. **Duplicate Subtype Self-Assignment - Same Day**
    ```json
    {
      "target_date": "2025-10-15",
      "category_id": "670cat123",
      "subtype_id": "670sub456"
    }
    ```
    - **Scenario:** Member self-assigns "Biceps" for Oct 15, then tries to self-assign "Biceps" again for same date
    - **Expected:** 409 Conflict
    - **Error:** "Workout already assigned: Arms → Biceps is already scheduled for 2025-10-15. Please choose a different subtype or date."

15. **Multiple Subtypes Same Day - Allowed**
    ```json
    // First self-assignment
    {
      "target_date": "2025-10-15",
      "category_id": "670cat_arms",
      "subtype_id": "670sub_biceps"
    }

    // Second self-assignment
    {
      "target_date": "2025-10-15",
      "category_id": "670cat_chest",
      "subtype_id": "670sub_upper"
    }
    ```
    - **Scenario:** Member self-assigns "Biceps" and "Chest" for same day
    - **Expected:** Both succeed (201 Created)
    - **Verify:** Member has 2 workouts for Oct 15

16. **Same Subtype Different Dates - Allowed**
    - **Scenario:** Self-assign "Biceps" for Oct 15 and Oct 16
    - **Expected:** Both succeed (201 Created)

17. **Trainer-Assigned + Self-Assigned Same Subtype Same Day**
    - **Scenario:** Trainer assigns "Biceps" for Oct 15, then member tries to self-assign "Biceps" for same date
    - **Expected:** 409 Conflict
    - **Note:** Restriction applies regardless of assignment type

#### Authorization Test Cases

14. **Unauthorized - No Token**
    - **Expected:** 401 Unauthorized

15. **Valid - Member Role**
    - **User Role:** member
    - **Expected:** 201 Created

16. **Expired Token**
    - **Expected:** 401 Unauthorized

---

## Edge Cases

### Data Integrity Tests

1. **Verify All Exercises Included**
   - **Test:** Assign workout with subtype that has 10 exercises
   - **Verify:** Response contains all 10 exercises with correct details

2. **Verify Exercise Details Populated**
   - **Verify Fields:**
     - exercise_id
     - exercise_name
     - description
     - default_sets
     - default_reps
     - default_weight (may be null)
     - completed_sets (empty array)
     - is_completed (false)
     - notes (null)

3. **Verify Denormalized Data**
   - **Verify:** category_name matches category document
   - **Verify:** subtype_name matches subtype document

4. **Verify Timestamps**
   - **Verify:** assigned_date is current UTC time
   - **Verify:** target_date matches input

5. **Initial Status**
   - **Verify:** status = "assigned"
   - **Verify:** completion_date = null

### Performance Tests

6. **Large Subtype (50+ Exercises)**
   - **Scenario:** Assign subtype with 50 exercises
   - **Expected:** All exercises included, response time < 3 seconds

7. **Concurrent Assignments**
   - **Scenario:** 5 trainers assign workouts simultaneously
   - **Expected:** No race conditions, all succeed

### Special Character Tests

8. **trainer_notes with Special Characters**
   ```json
   {
     "member_id": "670abc123def456",
     "target_date": "2025-10-15",
     "category_id": "670cat123",
     "subtype_id": "670sub456",
     "trainer_notes": "Focus on form! 💪 Use 20-25kg weights. Don't rush - quality > quantity."
   }
   ```
   - **Expected:** 201 Created, special chars stored correctly

9. **Very Long trainer_notes**
   - **Scenario:** trainer_notes with 5000 characters
   - **Expected:** 400 Bad Request OR truncate (based on validation rules)

---

## Integration Test Scenarios

### Cross-API Workflows

1. **Assign Then View Today**
   - **Flow:**
     1. POST /member-workouts/assign for today
     2. GET /member-workouts/today
   - **Verify:** Workout appears with all exercises

2. **Self-Assign Then View My Workouts**
   - **Flow:**
     1. POST /member-workouts/self-assign
     2. GET /member-workouts/my-workouts
   - **Verify:** Workout appears with assignment_type = "self_selected"

3. **Multiple Assignments Same Day**
   - **Flow:**
     1. Trainer assigns "Arms → Biceps" for Monday
     2. Member self-assigns "Chest → Upper" for same Monday
   - **Verify:** Both workouts exist independently

4. **Assign Then Log Exercise**
   - **Flow:**
     1. POST /member-workouts/assign
     2. POST /member-workouts/{workout_id}/exercise/{exercise_id}/set
   - **Verify:** Set logged successfully, status changes to "in_progress"

5. **Self-Assign Then Complete**
   - **Flow:**
     1. POST /member-workouts/self-assign
     2. PUT /member-workouts/{workout_id}/complete
   - **Verify:** status = "completed", completion_date set

---

## Test Data Requirements

To execute these tests, prepare:

### Valid Test Data
- **Members:** At least 3 member accounts with valid ObjectIds
- **Trainers:** 2 trainer accounts
- **Admins:** 1 admin account
- **Categories:** 3-5 workout categories with valid ObjectIds
- **Subtypes:** Each category should have 2-3 subtypes
- **Exercises:** Each subtype should have 5-10 exercises
- **Empty Subtype:** 1 subtype with no exercises (for negative testing)

### JWT Tokens
- Valid member token
- Valid trainer token
- Valid admin token
- Expired token

### Date Values
- Today's date (2025-10-11)
- Past date (2025-10-01)
- Future date (2025-10-20)
- Invalid formats ("10/11/2025", "2025/10/11")

---

## Expected Response Format

### Successful Assignment Response (201 Created)

```json
{
  "workout_id": "670workout123",
  "member_id": "670member456",
  "member_name": "John Doe",
  "assigned_by": "670trainer789",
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
      "description": "Standard barbell bicep curl",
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
      "description": "Dumbbell hammer curls",
      "default_sets": 3,
      "default_reps": 15,
      "default_weight": null,
      "completed_sets": [],
      "is_completed": false,
      "notes": null
    }
    // ... all other exercises from the subtype
  ],
  "status": "assigned",
  "completion_date": null,
  "trainer_notes": "Focus on form",
  "member_feedback": null
}
```

---

## Summary of Benefits

### Before (With exercise_ids)
❌ Users had to manually select individual exercises
❌ Risk of missing exercises from a subtype
❌ More complex API requests
❌ Inconsistent workout assignments

### After (Auto-include all exercises)
✅ Simplified API - fewer fields required
✅ Consistent workouts - all exercises included automatically
✅ Better user experience - just select subtype
✅ Reduced errors - no invalid exercise IDs
✅ Easier testing - fewer edge cases

---

## Notes for Developers

1. **Backward Compatibility:** The `exercise_ids` field is **completely removed**. Old API clients sending this field will have it ignored (if using Optional) or rejected (if validation is strict).

2. **Empty Subtypes:** Handle subtypes with no exercises gracefully with 400 error.

3. **Exercise Count:** There is no limit on exercise count. All exercises in a subtype are included.

4. **Future Enhancements:** If users need custom exercise selection, consider adding a separate endpoint like `/custom-assign` that accepts exercise_ids.

---

**Last Updated:** 2025-10-11
**API Version:** v2 (exercise_ids removed)
