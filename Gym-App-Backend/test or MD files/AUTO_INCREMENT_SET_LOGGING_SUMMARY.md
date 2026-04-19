# Auto-Increment Set Logging - Implementation Summary

## Overview
Updated the set logging API to support auto-increment set numbers and bulk set logging in a single request.

---

## Key Features

### 1. Auto-Increment Set Numbers
- **No manual set_number required** - System automatically assigns sequential set numbers
- First call creates set 1, second call creates set 2, and so on
- Set numbers are based on existing completed sets count

### 2. Dual Mode Support
The API now supports two logging modes in a single endpoint:

#### **Mode 1: Single Set Logging**
```json
POST /member-workouts/{workout_id}/exercise/{exercise_id}/set
{
  "actual_reps": 10,
  "actual_weight": 25
}
```
- Logs one set at a time
- Auto-increments to next set number
- Ideal for real-time logging during workout

#### **Mode 2: Bulk Set Logging**
```json
POST /member-workouts/{workout_id}/exercise/{exercise_id}/set
{
  "actual_reps": [10, 12, 10],
  "actual_weight": 25
}
```
- Logs multiple sets in one API call
- All sets use the same weight (if provided)
- Creates sequential set numbers (e.g., sets 1, 2, 3)
- Ideal for logging completed workout after finishing

---

## Schema Changes

### Updated: `CompletedSetCreate` Schema

**File:** `app/schemas/member_workout.py` (lines 15-27)

```python
class CompletedSetCreate(BaseModel):
    """
    Schema for logging completed sets.

    Supports two modes:
    1. Single set: {"actual_reps": 10, "actual_weight": 25}
       - Auto-increments to next set number
    2. Bulk sets: {"actual_reps": [10, 12, 10], "actual_weight": 25}
       - Creates multiple sets with sequential numbers
       - All sets use the same weight (if provided)
    """
    actual_reps: int | List[int]  # Can be single int or list of ints
    actual_weight: Optional[float] = None
```

**Key Changes:**
- ❌ Removed: `set_number` field (now auto-generated)
- ✅ Updated: `actual_reps` now accepts `int | List[int]`
- ✅ Added: Documentation for both modes

---

## API Endpoint Updates

### POST `/member-workouts/{workout_id}/exercise/{exercise_id}/set`

**File:** `app/routers/member_workout.py` (lines 522-628)

#### Request Body

**Single Set Mode:**
```json
{
  "actual_reps": 10,
  "actual_weight": 25.5
}
```

**Bulk Set Mode:**
```json
{
  "actual_reps": [10, 12, 10],
  "actual_weight": 25.5
}
```

#### Response

```json
{
  "message": "3 set(s) logged successfully",  // Dynamic message
  "sets_logged": 3,                            // Number of sets created
  "set_numbers": [1, 2, 3],                    // Which set numbers were assigned
  "exercise": {
    "exercise_id": "670ex123",
    "exercise_name": "Bicep Curls",
    "description": "Standard bicep curls",
    "default_sets": 3,
    "default_reps": 12,
    "default_weight": null,
    "completed_sets": [
      {
        "set_number": 1,
        "actual_reps": 10,
        "actual_weight": 25.5,
        "completed_at": "2025-10-11T10:30:00"
      },
      {
        "set_number": 2,
        "actual_reps": 12,
        "actual_weight": 25.5,
        "completed_at": "2025-10-11T10:30:00"
      },
      {
        "set_number": 3,
        "actual_reps": 10,
        "actual_weight": 25.5,
        "completed_at": "2025-10-11T10:30:00"
      }
    ],
    "is_completed": false,
    "notes": null
  }
}
```

#### Auto-Increment Logic

```python
# Get existing completed sets
existing_sets = workout["exercises"][exercise_index].get("completed_sets", [])
next_set_number = len(existing_sets) + 1

# Create new sets with sequential numbers
for i, reps in enumerate(reps_list):
    completed_set = {
        "set_number": next_set_number + i,
        "actual_reps": reps,
        "actual_weight": request.actual_weight,
        "completed_at": current_time
    }
```

---

## Use Cases & Examples

### ✅ Use Case 1: Real-Time Logging (Single Set Mode)

**Scenario:** Member logs each set immediately after completing it

```javascript
// First set
POST /member-workouts/670wo123/exercise/670ex456/set
{
  "actual_reps": 10,
  "actual_weight": 25
}
// Result: Creates set 1 ✓

// Second set
POST /member-workouts/670wo123/exercise/670ex456/set
{
  "actual_reps": 8,
  "actual_weight": 25
}
// Result: Creates set 2 ✓

// Third set
POST /member-workouts/670wo123/exercise/670ex456/set
{
  "actual_reps": 12,
  "actual_weight": 25
}
// Result: Creates set 3 ✓
```

**Response for Each Call:**
```json
{
  "message": "Set logged successfully",
  "sets_logged": 1,
  "set_numbers": [1],  // [2], [3] for subsequent calls
  "exercise": { /* full exercise details */ }
}
```

---

### ✅ Use Case 2: Bulk Logging (Bulk Set Mode)

**Scenario:** Member completes all sets and logs them at once

```javascript
// Log all 3 sets in one call
POST /member-workouts/670wo123/exercise/670ex456/set
{
  "actual_reps": [10, 12, 10],
  "actual_weight": 25
}
// Result: Creates sets 1, 2, 3 ✓
```

**Response:**
```json
{
  "message": "3 set(s) logged successfully",
  "sets_logged": 3,
  "set_numbers": [1, 2, 3],
  "exercise": {
    "completed_sets": [
      {"set_number": 1, "actual_reps": 10, "actual_weight": 25, ...},
      {"set_number": 2, "actual_reps": 12, "actual_weight": 25, ...},
      {"set_number": 3, "actual_reps": 10, "actual_weight": 25, ...}
    ]
  }
}
```

---

### ✅ Use Case 3: Mixed Single + Bulk

**Scenario:** Member logs some sets during workout, then logs remaining sets at once

```javascript
// During workout - log first set
POST /member-workouts/670wo123/exercise/670ex456/set
{
  "actual_reps": 10,
  "actual_weight": 25
}
// Result: Creates set 1 ✓

// After workout - log remaining 2 sets
POST /member-workouts/670wo123/exercise/670ex456/set
{
  "actual_reps": [12, 10],
  "actual_weight": 25
}
// Result: Creates sets 2, 3 ✓
```

---

### ✅ Use Case 4: Different Weights Per Set (Progressive)

**Scenario:** Member wants to log sets with different weights

```javascript
// Bulk mode only supports same weight for all sets
// For different weights, use single mode:

// Set 1 - 20kg
POST /member-workouts/670wo123/exercise/670ex456/set
{"actual_reps": 10, "actual_weight": 20}

// Set 2 - 22.5kg
POST /member-workouts/670wo123/exercise/670ex456/set
{"actual_reps": 8, "actual_weight": 22.5}

// Set 3 - 25kg
POST /member-workouts/670wo123/exercise/670ex456/set
{"actual_reps": 6, "actual_weight": 25}
```

---

## Error Handling

### Empty Reps List (Bulk Mode)
```json
POST /member-workouts/670wo123/exercise/670ex456/set
{
  "actual_reps": [],
  "actual_weight": 25
}
```
**Response: 400 Bad Request**
```json
{
  "detail": "Reps list cannot be empty"
}
```

### Invalid Exercise ID
```json
POST /member-workouts/670wo123/exercise/invalid_id/set
{
  "actual_reps": 10,
  "actual_weight": 25
}
```
**Response: 404 Not Found**
```json
{
  "detail": "Exercise not found in workout"
}
```

---

## UI/UX Implementation Guidelines

### Option 1: Real-Time Logging UI

```typescript
// Component: SetLogger.tsx
const logSet = async (exerciseId: string, reps: number, weight: number) => {
  const response = await fetch(
    `/member-workouts/${workoutId}/exercise/${exerciseId}/set`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        actual_reps: reps,
        actual_weight: weight
      })
    }
  );

  const data = await response.json();
  console.log(`Set ${data.set_numbers[0]} logged!`);
  // UI shows: "Set 1 completed: 10 reps @ 25kg"
};
```

**UI Elements:**
- Input fields for reps and weight
- "Log Set" button
- Visual counter showing: "Set 1 completed", "Set 2 completed", etc.
- Real-time feedback after each set

---

### Option 2: Bulk Logging UI

```typescript
// Component: BulkSetLogger.tsx
const logAllSets = async (exerciseId: string, repsArray: number[], weight: number) => {
  const response = await fetch(
    `/member-workouts/${workoutId}/exercise/${exerciseId}/set`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        actual_reps: repsArray,
        actual_weight: weight
      })
    }
  );

  const data = await response.json();
  console.log(`${data.sets_logged} sets logged!`);
  // UI shows: "3 sets completed: 10, 12, 10 reps @ 25kg"
};
```

**UI Elements:**
- Input: "Enter reps for all sets: 10, 12, 10"
- Input: Weight (applies to all sets)
- "Log All Sets" button
- Success message: "3 sets logged successfully"

---

### Option 3: Hybrid UI (Recommended)

```typescript
// Allow users to choose their preferred method
const WorkoutLogger = () => {
  const [mode, setMode] = useState<'single' | 'bulk'>('single');

  return (
    <div>
      <ModeToggle mode={mode} onChange={setMode} />

      {mode === 'single' ? (
        <SingleSetLogger exerciseId={exerciseId} />
      ) : (
        <BulkSetLogger exerciseId={exerciseId} />
      )}
    </div>
  );
};
```

**Benefits:**
- Power users can use bulk mode
- Beginners can use single mode with visual feedback
- Flexibility based on workout style

---

## Database Structure

### Workout Document Example

```json
{
  "_id": ObjectId("670wo123"),
  "member_id": ObjectId("670member456"),
  "exercises": [
    {
      "exercise_id": ObjectId("670ex789"),
      "exercise_name": "Bicep Curls",
      "default_sets": 3,
      "default_reps": 12,
      "completed_sets": [
        {
          "set_number": 1,  // Auto-generated
          "actual_reps": 10,
          "actual_weight": 25.5,
          "completed_at": ISODate("2025-10-11T10:30:00Z")
        },
        {
          "set_number": 2,  // Auto-generated
          "actual_reps": 12,
          "actual_weight": 25.5,
          "completed_at": ISODate("2025-10-11T10:32:00Z")
        }
      ]
    }
  ]
}
```

---

## Testing Scenarios

### Test Case 1: Single Set Auto-Increment
```python
# Test: Sequential single set logging
1. Log set with 10 reps → Expect set_number = 1
2. Log set with 8 reps → Expect set_number = 2
3. Log set with 12 reps → Expect set_number = 3
```

### Test Case 2: Bulk Set Creation
```python
# Test: Bulk logging with array
1. Log [10, 12, 10] reps → Expect sets 1, 2, 3 created
2. Verify all sets have same weight
3. Verify all sets have same completed_at timestamp
```

### Test Case 3: Mixed Mode
```python
# Test: Combination of single and bulk
1. Log single set (10 reps) → set_number = 1
2. Log bulk sets ([12, 10] reps) → set_numbers = [2, 3]
3. Log single set (8 reps) → set_number = 4
```

### Test Case 4: Empty Bulk Array
```python
# Test: Error handling
1. Log [] reps → Expect 400 Bad Request
2. Verify error message: "Reps list cannot be empty"
```

---

## Benefits

### 1. **Simplified User Experience**
- ❌ Before: User had to manually track set numbers
- ✅ After: System auto-tracks set numbers

### 2. **Reduced Errors**
- No duplicate set numbers
- No gaps in set sequence
- No manual counting mistakes

### 3. **Flexibility**
- Single mode for real-time tracking
- Bulk mode for post-workout logging
- Mixed mode for hybrid workflows

### 4. **Better UX**
- Faster logging (bulk mode)
- Visual feedback (single mode)
- Accommodates different user preferences

### 5. **Data Integrity**
- Consistent set numbering
- Sequential ordering guaranteed
- Atomic bulk operations

---

## Migration Notes

### Breaking Changes
⚠️ **API Request Format Changed**

**Old Format (No longer supported):**
```json
{
  "set_number": 1,  // ❌ This field removed
  "actual_reps": 10,
  "actual_weight": 25
}
```

**New Format:**
```json
{
  "actual_reps": 10,  // ✅ Single mode
  // OR
  "actual_reps": [10, 12, 10],  // ✅ Bulk mode
  "actual_weight": 25
}
```

### Existing Data
- ✅ Existing completed_sets remain unchanged
- ✅ New sets continue sequential numbering
- ✅ No database migration required

---

## Files Modified

1. **app/schemas/member_workout.py**
   - Lines 15-27: Updated `CompletedSetCreate` schema
   - Removed `set_number` field
   - Added support for `int | List[int]` for `actual_reps`

2. **app/routers/member_workout.py**
   - Lines 522-628: Completely rewrote `log_completed_set` endpoint
   - Added auto-increment logic
   - Added bulk logging support
   - Enhanced response with `sets_logged` and `set_numbers`

3. **test or MD files/AUTO_INCREMENT_SET_LOGGING_SUMMARY.md** (NEW)
   - Complete documentation for new feature

---

## Future Enhancements (Optional)

1. **Variable Weights in Bulk Mode**
   ```json
   {
     "sets": [
       {"actual_reps": 10, "actual_weight": 20},
       {"actual_reps": 8, "actual_weight": 22.5},
       {"actual_reps": 6, "actual_weight": 25}
     ]
   }
   ```

2. **Edit Existing Sets**
   - PUT endpoint to update specific set numbers
   - Useful for correcting mistakes

3. **Reorder Sets**
   - Allow users to reorder set sequence
   - Edge case: if user logs sets out of order

4. **Set Templates**
   - Save common set patterns
   - Quick-log pre-defined set sequences

5. **Rest Timer Integration**
   - Auto-suggest rest time between sets
   - Track time between set completions

---

## Status: ✅ COMPLETE

All features implemented and ready for testing.

**Implemented:**
- ✅ Auto-increment set numbers
- ✅ Single set logging mode
- ✅ Bulk set logging mode
- ✅ Enhanced response with metadata
- ✅ Error handling for empty arrays
- ✅ Documentation complete

**Last Updated:** 2025-10-11
