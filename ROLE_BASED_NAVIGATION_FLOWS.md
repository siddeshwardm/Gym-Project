# Role-Based Navigation Structure

## Visual Navigation Maps

### Member Dashboard Navigation
```
┌─────────────────────────────────────────────────────────────────┐
│  📱 FitTrack                                    John Doe (member) │
│  [Home] [Workouts] [Profile]                           [⋯ Menu] │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Member Dashboard Content                                        │
│  ├─ Today's Workouts                                            │
│  ├─ Progress Charts                                             │
│  ├─ Upcoming Classes                                            │
│  ├─ Recent Activity                                             │
│  └─ Quick Stats (Calories, Duration, etc.)                      │
│                                                                   │
│  [Workouts]                                                      │
│  ├─ View All Workouts                                           │
│  ├─ Assigned by Trainers                                        │
│  ├─ Completed Workouts                                          │
│  └─ Favorite Exercises                                          │
│                                                                   │
│  [Profile]                                                       │
│  ├─ Personal Information                                        │
│  ├─ Edit Profile                                                │
│  ├─ Change Password                                             │
│  ├─ Preferences                                                 │
│  └─ Logout                                                       │
└─────────────────────────────────────────────────────────────────┘
```

### Trainer Dashboard Navigation
```
┌─────────────────────────────────────────────────────────────────┐
│  📱 FitTrack                                   Sarah Trainer (trainer) │
│  [Home] [My Members] [Assign] [Profile]             [⋯ Menu] │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Trainer Dashboard Content                                       │
│  ├─ Total Members                                               │
│  ├─ Active Assignments                                          │
│  ├─ Completed Workouts (Members)                                │
│  ├─ Recent Progress Updates                                     │
│  └─ Upcoming Classes                                            │
│                                                                   │
│  [My Members]                                                    │
│  ├─ List of Assigned Members                                    │
│  ├─ Member Stats                                                │
│  ├─ Member Progress                                             │
│  ├─ Contact Members                                             │
│  └─ View Member Details                                         │
│                                                                   │
│  [Assign Workouts]                                              │
│  ├─ Create New Workout                                          │
│  ├─ Assign to Member                                            │
│  ├─ Assign to Group                                             │
│  ├─ Manage Assignments                                          │
│  └─ Track Completion                                            │
│                                                                   │
│  [Profile]                                                       │
│  ├─ Trainer Information                                         │
│  ├─ Specializations                                             │
│  ├─ Availability                                                │
│  ├─ Edit Profile                                                │
│  └─ Logout                                                       │
└─────────────────────────────────────────────────────────────────┘
```

### Admin Dashboard Navigation
```
┌─────────────────────────────────────────────────────────────────┐
│  📱 FitTrack                                    Admin (admin)     │
│  [Home] [Users] [Settings] [Analytics]         [⋯ Menu]        │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Admin Dashboard Content                                         │
│  ├─ Total Users (Members, Trainers, Admins)                     │
│  ├─ System Health                                               │
│  ├─ Recent Activities                                           │
│  ├─ Pending Tasks                                               │
│  └─ System Alerts                                               │
│                                                                   │
│  [Users]                                                         │
│  ├─ List All Users                                              │
│  ├─ Filter by Role (Member/Trainer/Admin)                       │
│  ├─ View User Details                                           │
│  ├─ Edit User Information                                       │
│  ├─ Deactivate/Delete Users                                     │
│  ├─ Reset User Password                                         │
│  └─ Assign Trainers                                             │
│                                                                   │
│  [Gym Settings]                                                  │
│  ├─ Gym Information                                             │
│  ├─ Operating Hours                                             │
│  ├─ Membership Plans                                            │
│  ├─ Equipment Inventory                                         │
│  ├─ Facilities                                                  │
│  ├─ Announcements                                               │
│  ├─ System Settings                                             │
│  └─ Backup & Recovery                                           │
│                                                                   │
│  [Analytics]                                                     │
│  ├─ Member Growth Chart                                         │
│  ├─ Attendance Reports                                          │
│  ├─ Revenue Overview                                            │
│  ├─ Class Performance                                           │
│  ├─ Trainer Performance                                         │
│  ├─ Equipment Usage                                             │
│  └─ Export Reports                                              │
│                                                                   │
│  [Profile]                                                       │
│  ├─ Admin Information                                           │
│  ├─ Edit Profile                                                │
│  ├─ Change Password                                             │
│  ├─ Audit Log                                                   │
│  └─ Logout                                                       │
└─────────────────────────────────────────────────────────────────┘
```

---

## Signup Flow

```
┌─────────────────────────────────────────────┐
│         Visit /signup                       │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│  Role Selection Screen                      │
│                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ 👥       │  │ ⚡       │  │ 🛡️       │ │
│  │ Member   │  │ Trainer  │  │ Admin    │ │
│  │          │  │          │  │          │ │
│  │ Track    │  │ Manage   │  │ Manage   │ │
│  │ workouts │  │ members  │  │ gym      │ │
│  └──────────┘  └──────────┘  └──────────┘ │
└──────┬──────────────┬──────────────┬───────┘
       │              │              │
       ▼              ▼              ▼
   [Member]      [Trainer]       [Admin]
   Selected      Selected        Selected
       │              │              │
       └──────────────┼──────────────┘
                      │
                      ▼
         ┌────────────────────────────┐
         │  Signup Form               │
         │                            │
         │  Name: _______________    │
         │  Email: ______________    │
         │  Phone: ______________    │
         │  Password: ____________    │
         │  Confirm: ____________    │
         │                            │
         │  [Create Account]          │
         │  [← Back]                  │
         └────────┬───────────────────┘
                  │
                  ▼
       ┌──────────────────────────┐
       │ Backend Signup Endpoint  │
       │ POST /auth/signup        │
       │ - role: 'member'|etc.    │
       └────────┬─────────────────┘
                │
       ┌────────▼─────────────┐
       │ JWT Token Generated  │
       │ User Stored in DB    │
       │ Role Assigned        │
       └────────┬─────────────┘
                │
                ▼
       ┌────────────────────────┐
       │ Frontend Receives:     │
       │ - access_token (JWT)   │
       │ - user object          │
       │ - role field           │
       └────────┬───────────────┘
                │
       ┌────────▼──────────────────┐
       │ Store in localStorage:    │
       │ - access_token            │
       │ - user (name, email, role)│
       │ - user_id                 │
       └────────┬──────────────────┘
                │
       ┌────────▼──────────────────┐
       │ Router Auto-Redirect:     │
       │                           │
       │ if role === 'member'      │
       │   → /member dashboard     │
       │                           │
       │ if role === 'trainer'     │
       │   → /trainer dashboard    │
       │                           │
       │ if role === 'admin'       │
       │   → /admin dashboard      │
       └─────────────────────────┘
```

---

## Login Flow

```
┌──────────────────────────────┐
│    Visit /login              │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│  Login Form                  │
│                              │
│  Email: ______________       │
│  Password: __________       │
│                              │
│  [Sign In]                   │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│ Backend Validates Creds      │
│ POST /auth/login             │
└──────────┬───────────────────┘
           │
      ┌────┴────┐
      │          │
      ▼          ▼
  Valid      Invalid
      │          │
      │          ▼
      │    ┌──────────────┐
      │    │ Show Error   │
      │    │ Message      │
      │    └──────────────┘
      │
      ▼
┌──────────────────────────────┐
│ Backend Response:            │
│ - access_token (JWT)         │
│ - user {                     │
│    id, email, name,          │
│    role: 'member'|etc.       │
│  }                           │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│ Frontend Stores Data:        │
│ - localStorage.access_token  │
│ - localStorage.user          │
│ - localStorage.user_id       │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│ Router Checks user.role:     │
│                              │
│ if 'member' → /member        │
│ if 'trainer' → /trainer      │
│ if 'admin' → /admin          │
└──────────────────────────────┘
```

---

## Dashboard Access Control

```
User tries to access a route
           │
           ▼
┌──────────────────────────────┐
│  ProtectedRoute Component    │
├──────────────────────────────┤
│ Check if authenticated       │
└──────────┬───────────────────┘
           │
      ┌────┴─────────┐
      │              │
      ▼              ▼
    Yes            No
      │              │
      │              ▼
      │         ┌─────────────────┐
      │         │ Redirect to:    │
      │         │ /login          │
      │         └─────────────────┘
      │
      ▼
┌──────────────────────────────┐
│ Check if role in             │
│ allowedRoles array           │
└──────────┬───────────────────┘
           │
      ┌────┴──────────┐
      │               │
      ▼               ▼
    Yes             No
      │               │
      │               ▼
      │          ┌──────────────────┐
      │          │ Redirect to:     │
      │          │ /{user.role}     │
      │          │ (correct role    │
      │          │  dashboard)      │
      │          └──────────────────┘
      │
      ▼
┌──────────────────────────────┐
│ Render Component             │
│ (Dashboard/Page)             │
└──────────────────────────────┘
```

---

## Role-Based Navigation Component

```
┌────────────────────────────────────────────────┐
│         RoleBasedNavigation                    │
├────────────────────────────────────────────────┤
│                                                │
│ ┌─ Desktop View ──────────────────────────┐  │
│ │                                         │  │
│ │  [Home] [Workouts] [Profile] [👤 ▼]  │  │
│ │                                   │    │  │
│ │                              ┌────▼─┐  │  │
│ │                              │Profile│  │  │
│ │                              │Logout │  │  │
│ │                              └──────┘  │  │
│ │                                         │  │
│ └─────────────────────────────────────────┘  │
│                                                │
│ ┌─ Mobile View ────────────────────────────┐  │
│ │                                          │  │
│ │  [≡ Menu]                    John (role) │  │
│ │    │                                     │  │
│ │    ├─ Home                              │  │
│ │    ├─ Workouts                         │  │
│ │    ├─ Profile                          │  │
│ │    ├─────                              │  │
│ │    ├─ Logout                           │  │
│ │                                          │  │
│ └──────────────────────────────────────────┘  │
│                                                │
└────────────────────────────────────────────────┘
```

---

## Authorization Matrix

```
Feature                      | Member | Trainer | Admin |
─────────────────────────────┼────────┼─────────┼──────┤
View Personal Dashboard      |   ✓    |    ✓    |  ✓  │
Edit Personal Profile        |   ✓    |    ✓    |  ✓  │
View Assigned Workouts       |   ✓    |    ✗    |  ✗  │
Track Personal Progress      |   ✓    |    ✗    |  ✗  │
View Assigned Classes        |   ✓    |    ✓    |  ✓  │
─────────────────────────────┼────────┼─────────┼──────┤
Assign Workouts              |   ✗    |    ✓    |  ✓  │
Manage Assigned Members      |   ✗    |    ✓    |  ✗  │
View Member Progress         |   ✗    |    ✓    |  ✓  │
Send Messages to Members     |   ✗    |    ✓    |  ✓  │
─────────────────────────────┼────────┼─────────┼──────┤
View All Users               |   ✗    |    ✗    |  ✓  │
Manage User Accounts         |   ✗    |    ✗    |  ✓  │
Assign Roles                 |   ✗    |    ✗    |  ✓  │
Gym Settings                 |   ✗    |    ✗    |  ✓  │
System Analytics             |   ✗    |    ✗    |  ✓  │
Manage Classes               |   ✗    |    ✗    |  ✓  │
Export Reports               |   ✗    |    ✗    |  ✓  │
System Backup/Recovery       |   ✗    |    ✗    |  ✓  │
```

---

## Component Interaction Diagram

```
┌──────────────────────────────────────────────────────────┐
│                    App.tsx                              │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ BrowserRouter                                      │ │
│  │   └─ AuthProvider                                │ │
│  │      ├─ AppRoutes                                │ │
│  │      │  ├─ /login → LoginPage                   │ │
│  │      │  ├─ /signup → SignupPage [Role Select]  │ │
│  │      │  ├─ /member → ProtectedRoute+MemberPanel│ │
│  │      │  │  └─ RoleBasedNavigation              │ │
│  │      │  ├─ /trainer → ProtectedRoute+TrainerPanel
│  │      │  │  └─ RoleBasedNavigation              │ │
│  │      │  └─ /admin → ProtectedRoute+AdminPanel │ │
│  │      │     └─ RoleBasedNavigation              │ │
│  │      └─ useAuth() hook available everywhere    │ │
│  └────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

---

## State Flow

```
User Action
    │
    ▼
┌─────────────────┐
│ SignupPage      │
│ - Select Role   │
│ - Enter Form    │
│ - Click Submit  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ AuthContext     │
│ - signup()      │
│ - Pass Role     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ authService     │
│ - API Call      │
│ - /auth/signup  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Backend API     │
│ - Create User   │
│ - Store Role    │
│ - Return Token  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ AuthContext     │
│ - Store Token   │
│ - Store User    │
│ - Store Role    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ localStorage    │
│ - access_token  │
│ - user object   │
│ - user_id       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Router (App)    │
│ - Check role    │
│ - Redirect to   │
│   correct dash  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Dashboard Panel │
│ - MemberPanel   │
│ - TrainerPanel  │
│ - AdminPanel    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ RoleBasedNav    │
│ - Show Nav Items│
│ - Based on Role │
│ - Provide Links │
└─────────────────┘
```

---

## API Request Flow with Role

```
Frontend Component
    │
    ▼
useAuth() / API Service
    │
    ├─ Include JWT Token: "Authorization: Bearer {token}"
    ├─ Include user_id in headers or params
    │
    ▼
API Interceptor
    │
    └─ Add Token to Every Request
    
    ▼
Backend Middleware
    │
    ├─ Validate JWT Token
    ├─ Extract Role from Token Claims
    ├─ Check Route Permissions
    │
    ├─ Role Access Check
    │  ├─ Is user.role in allowed_roles?
    │  └─ If No → Return 403 Forbidden
    │
    ▼
Route Handler
    │
    ├─ Process Request
    ├─ Query by user.role if needed
    │
    ▼
Response
    │
    └─ Return Data + Status Code
```

