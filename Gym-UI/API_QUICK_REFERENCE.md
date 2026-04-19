# API Services Quick Reference

## 📍 Service Locations
All services are in `/src/api/` directory.

```
src/api/
├── client.ts (API client config)
├── authService.ts (Login, signup, profile)
├── memberService.ts (Member features)
├── trainerService.ts (Trainer features)
├── adminService.ts (Admin features)
├── attendanceService.ts (Check-in, attendance)
├── workoutLibraryService.ts (Exercises, categories)
├── progressService.ts (Progress tracking)
├── classesService.ts (Classes & bookings)
├── paymentService.ts (Billing, subscriptions)
├── notificationsService.ts (Notifications)
├── messagesService.ts (Direct messages)
├── challengesService.ts (Challenges, leaderboard)
├── reportsService.ts (Analytics & exports)
├── availabilityService.ts (Trainer availability)
└── qrCodeService.ts (QR code generation)
```

---

## 🎯 Quick Start Examples

### Authentication
```typescript
// Login
const loginRes = await authService.login({ 
  email: 'user@example.com', 
  password: 'password123' 
});

// Signup
const signupRes = await authService.signup({
  name: 'John Doe',
  email: 'john@example.com',
  password: 'password123',
  phone_number: '1234567890'
});

// Get current user profile
const profile = await authService.getCurrentUser();
```

### Member Dashboard
```typescript
// Get member dashboard
const dashboard = await memberService.getDashboard();
// Returns: { total_workouts, completed, pending, streak, etc. }

// Get today's workout
const workout = await memberService.getTodayWorkout();

// Log exercise
await memberService.logExerciseSet(workoutId, exerciseId, {
  reps: 10,
  weight: 50
});

// Complete workout
await memberService.completeWorkout(workoutId, {
  feedback: 'Great workout!',
  difficulty_level: 'hard'
});
```

### Progress Tracking
```typescript
// Log progress
await progressService.logProgress({
  exercise_id: 'abc123',
  reps: 12,
  weight: 25,
  notes: 'Felt strong today'
});

// Get member progress
const progress = await progressService.getMemberProgress(memberId);

// Get exercise progress
const exerciseProgress = await progressService.getExerciseProgress(exerciseId);
```

### Trainer Features
```typescript
// Get my members
const members = await trainerService.getMyMembers();

// Assign workout to member
await trainerService.assignWorkout({
  member_id: 'member123',
  category_id: 'strength',
  subtype_id: 'bench_press',
  target_date: '2026-04-20'
});

// Get member progress
const memberProgress = await trainerService.getMemberProgress(memberId);
```

### Admin Management
```typescript
// Get all users
const users = await adminService.getAllUsers('member');

// Create user
await adminService.createUser({
  name: 'Jane Doe',
  email: 'jane@example.com',
  password: 'password123',
  role: 'member'
});

// Get user profile
const user = await adminService.getUserProfile(userId);

// Update user
await adminService.updateUser(userId, { name: 'Updated Name' });

// Delete user
await adminService.deleteUser(userId);
```

### Workout Library
```typescript
// Get categories
const categories = await workoutLibraryService.getCategories();

// Search exercises
const results = await workoutLibraryService.searchExercises('chest', 'muscle_group', 'intermediate');

// Create exercise
await workoutLibraryService.createExercise({
  name: 'Bench Press',
  description: 'Classic chest exercise',
  category_id: 'strength',
  difficulty_level: 'intermediate'
});
```

### Classes & Bookings
```typescript
// Get all classes
const classes = await classesService.getClasses();

// Book a class
await classesService.bookClass(classId);

// Get my bookings
const bookings = await classesService.getMyBookings();

// Cancel booking
await classesService.cancelBooking(bookingId);
```

### Messaging
```typescript
// Send message
await messagesService.sendMessage(recipientId, 'Hey, how was your workout?');

// Get conversations
const conversations = await messagesService.getConversations();

// Get messages with user
const messages = await messagesService.getMessages(userId);

// Mark as read
await messagesService.markAsRead(messageId);
```

### Notifications
```typescript
// Get notifications
const notifications = await notificationsService.getNotifications();

// Mark as read
await notificationsService.markAsRead(notificationId);

// Get unread count
const { unread_count } = await notificationsService.getUnreadCount();
```

### Challenges & Leaderboard
```typescript
// Get leaderboard
const leaderboard = await challengesService.getLeaderboard(challengeId);

// Join challenge
await challengesService.joinChallenge(challengeId);

// Get my rank
const rank = await challengesService.getUserRank(challengeId);
```

### Attendance & Check-in
```typescript
// Check-in
const checkin = await memberService.checkIn();

// Get attendance history
const attendance = await memberService.getAttendance();

// Get today's attendance (admin)
const todayAttendance = await adminService.getTodayAttendance();
```

### Reports
```typescript
// Export workout data
const csvBlob = await reportsService.exportWorkoutData('csv');

// Get financial report
const financials = await reportsService.getFinancialReport(startDate, endDate);

// Get attendance report
const attendanceReport = await reportsService.getAttendanceReport(startDate, endDate);
```

---

## 🔐 Error Handling

All services use centralized error handling through the API client:

```typescript
try {
  const result = await memberService.getDashboard();
} catch (error) {
  if (error.response?.status === 401) {
    // Automatically logged out and redirected to /login
  } else {
    console.error('Error:', error.message);
    // Show toast/notification to user
  }
}
```

---

## 🎨 Common Response Patterns

```typescript
// Single item response
interface ApiResponse<T> {
  data: T;
  message: string;
  status: 'success' | 'error';
}

// List response
interface ListResponse<T> {
  data: T[];
  total: number;
  page: number;
  page_size: number;
}

// Success message
interface SuccessResponse {
  message: string;
}
```

---

## 🚀 Tips & Best Practices

1. **Always handle errors** - Use try/catch or .catch()
2. **Show loading states** - Set loading before API call
3. **Cache data when possible** - Don't refetch same data
4. **Use proper types** - Import response types from services
5. **Handle 401 errors** - Already automatic, but verify user state
6. **Validate input** - Check data before sending to API
7. **Use pagination** - For large lists, implement pagination
8. **Debounce searches** - Prevent rapid API calls
9. **Retry failed requests** - Implement retry logic for critical APIs
10. **Monitor performance** - Log API call times in development

---

## 📋 Dependency Injection Example

```typescript
// Use in components
import { memberService } from '@/api/memberService';
import { useState, useEffect } from 'react';

export function Dashboard() {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    memberService
      .getDashboard()
      .then(setDashboard)
      .catch(error => console.error(error))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading...</div>;
  return <div>{dashboard?.total_workouts}</div>;
}
```

---

## 🔗 Related Files

- **Client Config:** `src/api/client.ts`
- **Auth Context:** `src/contexts/AuthContext.tsx`
- **Type Definitions:** `src/types/gym.ts`
- **Integration Guide:** `API_INTEGRATION_COMPLETE.md`

