# Role-Based UI Quick Reference

## Quick Start for Testing

### 1. Run the Application
```bash
cd "UI gym"
npm run dev
```

### 2. Test Member Signup
- Navigate to http://localhost:5173/signup
- Click the **Member** card (blue with Users icon)
- Fill form: Name, Email, Phone (optional), Password
- Click "Create Account"
- Verify redirected to `/member` dashboard
- Verify navigation shows: Home, Workouts, Profile

### 3. Test Trainer Signup (Fresh Browser)
- Clear localStorage or use incognito window
- Go to http://localhost:5173/signup
- Click the **Trainer** card (orange with Zap icon)
- Fill form and create account
- Verify redirected to `/trainer` dashboard
- Verify navigation shows: Home, My Members, Assign Workouts, Profile

### 4. Test Admin Signup (Fresh Browser)
- Clear localStorage or use new incognito window
- Go to http://localhost:5173/signup
- Click the **Admin** card (purple with Shield icon)
- Fill form and create account
- Verify redirected to `/admin` dashboard
- Verify navigation shows: Home, Users, Gym Settings, Analytics

---

## Key Components

### RoleBasedNavigation
```typescript
import { RoleBasedNavigation } from '@/components/RoleBasedNavigation';

// Usage in dashboard panels:
<div className="flex flex-col h-screen">
  <RoleBasedNavigation />
  <div className="flex-1 overflow-auto">
    {/* Your routes here */}
  </div>
</div>
```

### ProtectedRoute
```typescript
<Route
  path="/admin/*"
  element={
    <ProtectedRoute allowedRoles={['admin']}>
      <AdminPanel />
    </ProtectedRoute>
  }
/>
```

### useAuth Hook
```typescript
import { useAuth } from '@/contexts/AuthContext';

const { user, signup, isAuthenticated } = useAuth();

// Access user role
console.log(user?.role); // 'member' | 'trainer' | 'admin'

// In signup with role:
await signup(name, email, phone, password, 'trainer');
```

---

## API Endpoints by Role

### Member Endpoints
- `GET /dashboard/member/{id}` - Get member dashboard
- `GET /workouts/assigned` - Get assigned workouts
- `POST /attendance/check-in` - Check in to gym
- `GET /member/progress/{id}` - Track progress

### Trainer Endpoints
- `GET /dashboard/trainer/{id}` - Get trainer dashboard
- `GET /trainer/members` - Get assigned members
- `POST /workout/assign` - Assign workout to member
- `GET /trainer/member/{member_id}/progress` - View member progress

### Admin Endpoints
- `GET /dashboard/admin` - Get admin dashboard
- `GET /admin/users` - List all users
- `POST /admin/users` - Create new user
- `GET /admin/analytics` - Get system analytics
- `POST /admin/attendance/export` - Export attendance

---

## File Locations

### Core Components
- **Signup with Role Selection**: `src/pages/SignupPage.tsx`
- **Role-Based Navigation**: `src/components/RoleBasedNavigation.tsx`
- **Member Dashboard**: `src/pages/member/MemberPanel.tsx`
- **Trainer Dashboard**: `src/pages/trainer/TrainerPanel.tsx`
- **Admin Dashboard**: `src/pages/admin/AdminPanel.tsx`

### Authentication
- **Auth Context**: `src/contexts/AuthContext.tsx`
- **Auth Service**: `src/api/authService.ts`
- **Login Page**: `src/pages/LoginPage.tsx`

### Routing
- **Main App**: `src/App.tsx`
- **Route Protection**: `src/App.tsx` (ProtectedRoute component)

---

## Database Schema (Backend)

### Users Table
```sql
CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(255) NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  phone VARCHAR(20),
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('member', 'trainer', 'admin') DEFAULT 'member',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

---

## Session Storage

### LocalStorage Structure
```javascript
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "role": "member"
  },
  "user_id": "1"
}
```

---

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Role cards not appearing | SignupPage not updated | Ensure /src/pages/SignupPage.tsx has role selection code |
| Navigation not switching | useAuth hook not working | Check AuthContext properly stores user.role |
| Redirect to wrong dashboard | Role not returned from backend | Verify signup endpoint returns role field |
| Can access other role routes | ProtectedRoute not checking role | Verify allowedRoles parameter set correctly |
| Logout not working | LogOut function issue in RoleBasedNavigation | Check useAuth logout function exists |

---

## Role Permissions Summary

| Feature | Member | Trainer | Admin |
|---------|--------|---------|-------|
| View Own Dashboard | ✅ | ✅ | ✅ |
| Track Workouts | ✅ | ❌ | ❌ |
| Assign Workouts | ❌ | ✅ | ❌ |
| View Members | ❌ | ✅ | ✅ |
| Manage Users | ❌ | ❌ | ✅ |
| System Settings | ❌ | ❌ | ✅ |
| View Analytics | ❌ | ❌ | ✅ |
| Assign Classes | ❌ | ✅ | ✅ |

---

## Development Commands

```bash
# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint

# Type check
npx tsc --noEmit
```

---

## Testing Checklist

- [ ] Role selection cards display on signup
- [ ] Signup with member role works
- [ ] Signup with trainer role works
- [ ] Signup with admin role works
- [ ] Navigation shows correct items per role
- [ ] Cross-role access is blocked (redirect)
- [ ] Logout functionality works
- [ ] Session persists on page refresh
- [ ] JWT token is sent in API requests
- [ ] Role is stored in localStorage

---

## Backend Verification

Before testing frontend, verify backend:

1. Signup endpoint accepts `role` parameter
2. Signup endpoint returns `role` in response
3. Login endpoint returns `role` in response
4. All protected endpoints validate user role
5. JWT token includes role claim
6. Role-based access control enforced on backend

---

## Next Steps

1. ✅ Role-based signup UI implemented
2. ✅ Navigation component created
3. ✅ Dashboard panels updated with navigation
4. ⏳ Test all three role signup flows
5. ⏳ Implement role-specific dashboard features
6. ⏳ Add role-specific API calls
7. ⏳ Test cross-role access restrictions
8. ⏳ Deploy to production

---

## Support

For issues or questions:
1. Check ROLE_BASED_UI_IMPLEMENTATION.md for detailed documentation
2. Verify backend API endpoints return role field
3. Check browser console for errors
4. Verify localStorage has access_token and user object
5. Check network requests to ensure role is sent/received

