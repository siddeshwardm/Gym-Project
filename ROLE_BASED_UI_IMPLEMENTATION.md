# Role-Based Access Control UI Implementation

## Overview
The Gym Management application now features a complete role-based access control (RBAC) system with separate interfaces and functionality for three user roles:

1. **Member** - Regular gym members who can track workouts, join classes, and connect with trainers
2. **Trainer** - Fitness trainers who can manage members, assign workouts, and track member progress
3. **Admin** - Gym administrators who manage the entire system, users, settings, and analytics

---

## Architecture

### 1. Authentication Flow

#### Signup Process
- Users start at `/signup` page
- **NEW**: Three role selection cards appear first (Member, Trainer, Admin)
- Each role card shows:
  - Role icon (Users, Zap, Shield)
  - Role name
  - Description of role capabilities
  - Visual gradient background
- After selecting a role, the signup form appears with fields:
  - Full Name
  - Email
  - Phone Number (optional)
  - Password
  - Confirm Password
- Backend receives `role` parameter in signup request
- After successful signup, user is redirected to their role-specific dashboard

#### Login Process
- Users login at `/login` page
- Backend returns JWT token + user object with role
- System automatically redirects to role-specific dashboard based on `user.role`

### 2. Role-Based Routing

```typescript
// App.tsx - Protected Routes
<Route
  path="/member/*"
  element={
    <ProtectedRoute allowedRoles={['member']}>
      <MemberPanel />
    </ProtectedRoute>
  }
/>
<Route
  path="/trainer/*"
  element={
    <ProtectedRoute allowedRoles={['trainer']}>
      <TrainerPanel />
    </ProtectedRoute>
  }
/>
<Route
  path="/admin/*"
element={
    <ProtectedRoute allowedRoles={['admin']}>
      <AdminPanel />
    </ProtectedRoute>
  }
/>
```

**Access Control Logic:**
- Each dashboard route is protected with `ProtectedRoute` component
- Component checks if user's role is in `allowedRoles` array
- If unauthorized, user is redirected to their correct role dashboard
- Prevents member from accessing `/admin`, trainer from accessing `/member`, etc.

### 3. Role-Based Navigation

New component: `RoleBasedNavigation.tsx` 

**Features:**
- Displays different navigation items based on user role
- Shows user name and role badge
- Desktop navigation with horizontal buttons
- Mobile navigation with hamburger menu + dropdown
- Logout functionality with dropdown menu

**Navigation Items by Role:**

| Member | Trainer | Admin |
|--------|---------|-------|
| Dashboard | Dashboard | Dashboard |
| Workouts | My Members | Users |
| Profile | Assign Workouts | Gym Settings |
|  | Profile | Analytics |

---

## File Structure & Changes

### Modified Files

#### `/src/pages/SignupPage.tsx`
- **Added**: Role selection UI with 3 role cards
- **Added**: State management for `selectedRole`
- **Added**: Conditional form rendering (shows only after role selection)
- **Added**: Back button to return to role selection
- **Updated**: `handleSubmit` to pass `selectedRole` to `signup()` function

```typescript
const [selectedRole, setSelectedRole] = useState<'member' | 'trainer' | 'admin' | null>(null);

const roles = [
  { id: 'member', name: 'Member', icon: Users, description: '...', color: 'from-blue-500 to-blue-600' },
  { id: 'trainer', name: 'Trainer', icon: Zap, description: '...', color: 'from-orange-500 to-orange-600' },
  { id: 'admin', name: 'Admin', icon: Shield, description: '...', color: 'from-purple-500 to-purple-600' },
];
```

#### `/src/contexts/AuthContext.tsx`
- **Updated**: `signup()` function signature to accept `role` parameter
- **Added**: Default role value `'member'` if not provided
- **Updated**: Payload sent to backend includes `role` field

```typescript
signup: async (name: string, email: string, phone: string, password: string, role: 'member' | 'trainer' | 'admin' = 'member') => {
  // ...includes role in payload
}
```

#### `/src/pages/member/MemberPanel.tsx`
- **Replaced**: Header/footer with `RoleBasedNavigation` component
- **Updated**: Layout structure to flex column with navigation on top
- **Removed**: `MobileLayout` wrapper (now uses direct div structure)

```typescript
<div className="flex flex-col h-screen">
  <RoleBasedNavigation />
  <div className="flex-1 overflow-auto">
    <Routes>
      {/* Member routes */}
    </Routes>
  </div>
</div>
```

#### `/src/pages/trainer/TrainerPanel.tsx`
- Same layout changes as MemberPanel
- Integrated `RoleBasedNavigation` component

#### `/src/pages/admin/AdminPanel.tsx`
- Same layout changes as MemberPanel
- Integrated `RoleBasedNavigation` component

### New Files

#### `/src/components/RoleBasedNavigation.tsx` (156 lines)
Complete implementation of role-based navigation component:

**Key Features:**
```typescript
interface NavItem {
  label: string;
  href: string;
  icon: React.ComponentType<any>;
}

// Member navigation
const memberNav: NavItem[] = [
  { label: 'Dashboard', href: '/member', icon: Home },
  { label: 'Workouts', href: '/member#workouts', icon: Zap },
  { label: 'Profile', href: '/member#profile', icon: User },
];

// Trainer navigation
const trainerNav: NavItem[] = [
  { label: 'Dashboard', href: '/trainer', icon: Home },
  { label: 'My Members', href: '/trainer#members', icon: Users },
  { label: 'Assign Workouts', href: '/trainer#assign', icon: Zap },
  { label: 'Profile', href: '/trainer#profile', icon: User },
];

// Admin navigation
const adminNav: NavItem[] = [
  { label: 'Dashboard', href: '/admin', icon: Home },
  { label: 'Users', href: '/admin#users', icon: Users },
  { label: 'Gym Settings', href: '/admin#settings', icon: Settings },
  { label: 'Analytics', href: '/admin#analytics', icon: BarChart3 },
];

// Get correct nav items based on role
const getNavItems = (): NavItem[] => {
  switch (user?.role) {
    case 'member': return memberNav;
    case 'trainer': return trainerNav;
    case 'admin': return adminNav;
    default: return [];
  }
};
```

**Responsive Design:**
- Desktop: Horizontal button navigation + dropdown for user profile/logout
- Mobile: Hamburger menu (3 lines icon) that opens dropdown with nav items
- User badge shows: `{user.name} ({user.role})`
- Logout button with warning icon in dropdown menu

---

## User Workflows

### Member Workflow
1. User visits `/signup`
2. Selects "Member" role card
3. Fills signup form (name, email, phone, password)
4. System creates account with `role: 'member'`
5. User redirected to `/member` dashboard
6. Navigation shows: Dashboard, Workouts, Profile
7. Can only access member routes, protected from `/trainer` and `/admin`

### Trainer Workflow
1. User visits `/signup`
2. Selects "Trainer" role card
3. Fills signup form
4. System creates account with `role: 'trainer'`
5. User redirected to `/trainer` dashboard
6. Navigation shows: Dashboard, My Members, Assign Workouts, Profile
7. Can only access trainer routes
8. Can manage gym members and assign workouts

### Admin Workflow
1. User visits `/signup`
2. Selects "Admin" role card
3. Fills signup form
4. System creates account with `role: 'admin'`
5. User redirected to `/admin` dashboard
6. Navigation shows: Dashboard, Users, Gym Settings, Analytics
7. Can only access admin routes
8. Has full access to system management

---

## API Integration

### Signup Endpoint
**Endpoint:** `POST /auth/signup`

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "password": "securePassword",
  "role": "member"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "role": "member",
    "created_at": "2024-01-01T00:00:00"
  },
  "access_token": "eyJhbGc..."
}
```

### Login Endpoint
**Endpoint:** `POST /auth/login`

**Response includes user with role:**
```json
{
  "access_token": "eyJhbGc...",
  "user": {
    "id": 1,
    "email": "john@example.com",
    "role": "member"
  }
}
```

---

## Security Features

### Access Control
- **Route Protection**: ProtectedRoute component validates user role before rendering
- **Auto-Redirect**: Unauthorized users redirected to their correct dashboard
- **JWT Validation**: API interceptor includes JWT in all requests
- **Role Verification**: Backend validates role in every protected endpoint

### Session Management
- User object stored in localStorage with role
- JWT token includes role claims (backend responsibility)
- Logout clears all user data and redirects to login

### Data Isolation
- Each role can only access their specific API endpoints
- Backend enforces role-based access on all endpoints
- Navigation UI prevents cross-role navigation

---

## Testing Role-Based UI

### Test Scenario 1: Member Signup & Access
```
1. Go to /signup
2. Click "Member" card
3. Fill form and click "Create Account"
4. Verify redirected to /member
5. Verify navigation shows: Dashboard, Workouts, Profile
6. Try accessing /trainer → should redirect back to /member
7. Verify logout functionality works
```

### Test Scenario 2: Trainer Signup & Access
```
1. Go to /signup
2. Click "Trainer" card
3. Fill form and click "Create Account"
4. Verify redirected to /trainer
5. Verify navigation shows: Dashboard, My Members, Assign Workouts, Profile
6. Try accessing /admin → should redirect back to /trainer
```

### Test Scenario 3: Admin Signup & Access
```
1. Go to /signup
2. Click "Admin" card
3. Fill form and click "Create Account"
4. Verify redirected to /admin
5. Verify navigation shows: Dashboard, Users, Gym Settings, Analytics
6. Try accessing /member → should redirect back to /admin
```

### Test Scenario 4: Session Persistence
```
1. Login with member account
2. Verify redirected to /member
3. Refresh page → should stay on /member
4. Verify JWT token still valid
5. Logout
6. Verify redirected to /login
7. Try accessing /member directly → should redirect to /login
```

---

## Component Hierarchy

```
App.tsx
├── AuthProvider
│   └── AppRoutes
│       ├── /login → LoginPage
│       ├── /signup → SignupPage (with role selection)
│       ├── /member/* → ProtectedRoute (allowedRoles: ['member'])
│       │   └── MemberPanel
│       │       ├── RoleBasedNavigation
│       │       └── Routes (workouts, library, checkin, profile)
│       ├── /trainer/* → ProtectedRoute (allowedRoles: ['trainer'])
│       │   └── TrainerPanel
│       │       ├── RoleBasedNavigation
│       │       └── Routes (members, assign, assignments, settings)
│       └── /admin/* → ProtectedRoute (allowedRoles: ['admin'])
│           └── AdminPanel
│               ├── RoleBasedNavigation
│               └── Routes (attendance, qr-code, users, library, settings)
```

---

## Future Enhancements

1. **Fine-Grained Permissions**: Implement permission system within roles (e.g., trainer can/cannot delete members)
2. **Role Switching**: Allow admins to temporarily switch to member/trainer view
3. **Permission Matrix**: Admin interface to manage role permissions
4. **Audit Logging**: Track actions per role for compliance
5. **Custom Roles**: Ability to create custom roles with specific permissions
6. **Session Management**: Track active sessions per user/role
7. **API Rate Limiting**: Apply different rate limits based on role
8. **Notification Preferences**: Role-specific notification settings

---

## Summary of Changes

| Change | Location | Impact |
|--------|----------|--------|
| Role selection UI | SignupPage.tsx | Users select role during signup |
| Role parameter in signup | AuthContext.tsx | Backend receives and stores role |
| Role-based navigation | RoleBasedNavigation.tsx (new) | Different menus per role |
| Navigation integration | MemberPanel, TrainerPanel, AdminPanel | All dashboards use new nav |
| Route protection | App.tsx | Enforces role-based access |
| Auto-redirect | App.tsx | Users redirected to correct dashboard |
| Session persistence | AuthContext.tsx | Role stored in localStorage |

---

## Troubleshooting

### Issue: User stuck on /signup after creating account
**Solution:** Ensure AuthContext properly stores `user.role` from backend response. Check localStorage to verify role is saved.

### Issue: Navigation not showing correct items
**Solution:** Verify `user?.role` is correctly set in AuthContext. Check RoleBasedNavigation receives useAuth hook correctly.

### Issue: Cross-role access still possible
**Solution:** Verify ProtectedRoute component is checking `allowedRoles`. Check backend is validating role on protected endpoints.

### Issue: User redirected to /member on login instead of /trainer
**Solution:** Ensure backend login endpoint returns correct `role` field. Check localStorage to verify role was saved during login.

---

## References

- [React Router Protected Routes](https://reactrouter.com/en/main/start/overview)
- [Context API Authentication](https://react.dev/reference/react/useContext)
- [JWT Authentication Best Practices](https://tools.ietf.org/html/rfc7519)
- [Role-Based Access Control (RBAC)](https://en.wikipedia.org/wiki/Role-based_access_control)
