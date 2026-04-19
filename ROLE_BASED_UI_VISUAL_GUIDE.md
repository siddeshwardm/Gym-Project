# Role-Based UI Visual Guide

## 📸 SignupPage - Role Selection Screen

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                   │
│                        ⭕ (FitTrack Logo)                        │
│                                                                   │
│                      Join FitTrack                              │
│                 Choose your role to get started                 │
│                                                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  │                  │  │                  │  │                  │
│  │  👥 [ICON BOX]   │  │  ⚡ [ICON BOX]   │  │  🛡️  [ICON BOX]   │
│  │   Member         │  │   Trainer        │  │   Admin          │
│  │                  │  │                  │  │                  │
│  │ Track workouts,  │  │ Manage members,  │  │ Manage gym,      │
│  │ join classes,    │  │ assign workouts, │  │ users, settings, │
│  │ connect with     │  │ track progress   │  │ analytics        │
│  │ trainers         │  │                  │  │                  │
│  │                  │  │                  │  │                  │
│  │  [BLUE CARD]     │  │ [ORANGE CARD]    │  │ [PURPLE CARD]    │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘
│
│  (Click card to select, then form appears below)
│
│                © 2024 Gym Management
│
└─────────────────────────────────────────────────────────────────┘
```

## 📸 SignupPage - After Selecting Role (Member)

```
┌─────────────────────────────────────────────────────────────────┐
│                        ← Back to role selection                  │
│                                                                   │
│                       Signup as Member                           │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Creating account as:                                     │   │
│  │ Member                                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  Full Name                                                       │
│  [_________________________________]                           │
│                                                                   │
│  Email                                                           │
│  [_________________________________]                           │
│                                                                   │
│  Phone Number (Optional)                                         │
│  [_________________________________]                           │
│                                                                   │
│  Password                                                        │
│  [_________________________________] [👁️ Show]               │
│                                                                   │
│  Confirm Password                                                │
│  [_________________________________] [👁️ Show]               │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ [       Create Account       ]                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  Already have an account? Sign In                               │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 📸 Member Dashboard - Desktop View

```
┌──────────────────────────────────────────────────────────────────────┐
│ 📱 FitTrack                                    │ John Doe (member)     │
│ [🏠 Home] [⚡ Workouts] [👤 Profile]          │ [≡] [👤▼]            │
├──────────────────────────────────────────────────────────────────────┤
│                                                                        │
│  MEMBER DASHBOARD                                                    │
│  ───────────────────────────────────────────────────────────────     │
│                                                                        │
│  Quick Stats                                                          │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐   │
│  │ Workouts Done    │  │ Calories Burned  │  │ Avg Duration     │   │
│  │      18          │  │    2,450 kcal    │  │   45 mins        │   │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘   │
│                                                                        │
│  Today's Workout                                                      │
│  ┌─────────────────────────────────────────────────────────────┐     │
│  │ 🏋️  Chest & Triceps Training                    [Start]    │     │
│  │ Duration: 45 mins | Trainer: Sarah Johnson                │     │
│  │ Next session: Tomorrow at 10:00 AM                        │     │
│  └─────────────────────────────────────────────────────────────┘     │
│                                                                        │
│  Recent Workouts                                                      │
│  ├─ 2024-01-15: Leg Day - 60 mins - 680 kcal                        │
│  ├─ 2024-01-14: Cardio - 30 mins - 420 kcal                         │
│  └─ 2024-01-13: Back & Biceps - 45 mins - 520 kcal                 │
│                                                                        │
│  Assigned Classes                                                     │
│  ├─ Monday 6:00 PM: Yoga with Alex                                  │
│  ├─ Wednesday 7:00 PM: HIIT with Emma                               │
│  └─ Friday 6:00 PM: Strength Training with Tom                      │
│                                                                        │
└──────────────────────────────────────────────────────────────────────┘
```

## 📸 Member Dashboard - Mobile View

```
┌──────────────────────────┐
│ ≡ Menu      John (member)│
├──────────────────────────┤
│                          │
│ MEMBER DASHBOARD         │
│ ──────────────────────   │
│                          │
│ Quick Stats              │
│ ┌─────────────────────┐  │
│ │ Workouts: 18       │  │
│ │ Calories: 2,450    │  │
│ │ Avg: 45 mins       │  │
│ └─────────────────────┘  │
│                          │
│ Today's Workout          │
│ ┌─────────────────────┐  │
│ │ Chest & Triceps    │  │
│ │ 45 mins | Sarah    │  │
│ │ [Start]            │  │
│ └─────────────────────┘  │
│                          │
│ Recent Workouts          │
│ ├─ Leg Day (60m)        │
│ ├─ Cardio (30m)         │
│ └─ Back (45m)           │
│                          │
│ Classes                  │
│ ├─ Mon 6PM: Yoga        │
│ ├─ Wed 7PM: HIIT        │
│ └─ Fri 6PM: Strength    │
│                          │
└──────────────────────────┘

Menu (when hamburger clicked):
┌──────────────────────────┐
│ 🏠 Home                  │
│ ⚡ Workouts              │
│ 👤 Profile               │
│ ────────────────         │
│ 🚪 Logout                │
└──────────────────────────┘
```

## 📸 Trainer Dashboard - Desktop View

```
┌──────────────────────────────────────────────────────────────────────┐
│ 📱 FitTrack                                  │ Sarah (trainer)        │
│ [🏠 Home] [👥 My Members] [⚡ Assign] [👤]   │ [≡] [👤▼]             │
├──────────────────────────────────────────────────────────────────────┤
│                                                                        │
│  TRAINER DASHBOARD                                                   │
│  ──────────────────────────────────────────────────────────────      │
│                                                                        │
│  Quick Stats                                                          │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐   │
│  │ Total Members    │  │ Active Programs  │  │ Classes Assigned │   │
│  │      15          │  │       12         │  │        8         │   │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘   │
│                                                                        │
│  My Members                                                           │
│  ┌─────────────────────────────────────────────────────────────┐     │
│  │ Name    │ Status │ Last Session │ Progress    │ Actions    │     │
│  ├─────────────────────────────────────────────────────────────┤     │
│  │ John    │ Active │ Yesterday    │ ↑ 5% ✓      │ [View]     │     │
│  │ Emma    │ Active │ 2 days ago   │ ↑ 3% ✓      │ [View]     │     │
│  │ Mike    │ Pause  │ 1 week ago   │ → 0%        │ [View]     │     │
│  └─────────────────────────────────────────────────────────────┘     │
│                                                                        │
│  Recent Workouts Assigned                                            │
│  ├─ 2024-01-15: Leg Day → John, Emma, Mike                          │
│  ├─ 2024-01-14: Cardio → John, Emma                                 │
│  └─ 2024-01-13: Strength → All Members                              │
│                                                                        │
│  Upcoming Classes                                                     │
│  ├─ Today 5:00 PM: HIIT Training (8 members)                        │
│  ├─ Tomorrow 6:00 PM: Yoga (6 members)                              │
│  └─ Thu 7:00 PM: Strength Training (10 members)                     │
│                                                                        │
└──────────────────────────────────────────────────────────────────────┘
```

## 📸 Admin Dashboard - Desktop View

```
┌──────────────────────────────────────────────────────────────────────┐
│ 📱 FitTrack                            │ Admin (admin)                │
│ [🏠 Home] [👥 Users] [⚙️ Settings] [📊]│ [≡] [👤▼]                  │
├──────────────────────────────────────────────────────────────────────┤
│                                                                        │
│  ADMIN DASHBOARD                                                     │
│  ─────────────────────────────────────────────────────────────       │
│                                                                        │
│  System Overview                                                      │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐   │
│  │ Total Users      │  │ Total Revenue    │  │ Active Sessions  │   │
│  │      248         │  │   $12,450        │  │       34         │   │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘   │
│                                                                        │
│  User Statistics                                                      │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐   │
│  │ Members: 180     │  │ Trainers: 45     │  │ Admins: 3        │   │
│  │ ▓▓▓▓▓▓▓▓░░       │  │ ▓▓▓▓▓░░░░░       │  │ ▓▓░░░░░░░░       │   │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘   │
│                                                                        │
│  Recent Activities                                                    │
│  ├─ New member registration: 5 today                                │
│  ├─ Trainer assigned: 2 members                                     │
│  ├─ System backup: Completed successfully                           │
│  ├─ Payment processed: $1,245                                       │
│  └─ New class added: CrossFit Advanced                              │
│                                                                        │
│  System Health                                                        │
│  ├─ Database: ✓ Healthy (Used: 2.3 GB / 10 GB)                     │
│  ├─ API Server: ✓ Running (Uptime: 99.8%)                          │
│  ├─ Background Jobs: ✓ 24 completed today                          │
│  └─ Last Backup: 2 hours ago                                        │
│                                                                        │
└──────────────────────────────────────────────────────────────────────┘
```

## 📸 RoleBasedNavigation Component - States

### Desktop - Normal State
```
┌──────────────────────────────────────────────────────────────┐
│ 🏠 [Home] ⚡ [Workouts] 👤 [Profile]    John Doe (member) [▼]│
└──────────────────────────────────────────────────────────────┘
```

### Desktop - Dropdown Menu Open
```
┌──────────────────────────────────────────────────────────────┐
│ 🏠 [Home] ⚡ [Workouts] 👤 [Profile]    John Doe (member) [▼]│
│                                         ┌──────────────┐      │
│                                         │ 👤 Profile   │      │
│                                         ├──────────────┤      │
│                                         │ 🚪 Logout    │      │
│                                         └──────────────┘      │
└──────────────────────────────────────────────────────────────┘
```

### Mobile - Normal State
```
┌──────────────────────────────┐
│ ≡ Menu      John (member) [▼]│
└──────────────────────────────┘
```

### Mobile - Menu Open
```
┌──────────────────────────────┐
│ ≡ Menu      John (member) [▼]│
├──────────────────────────────┤
│ 🏠 Home                      │
│ ⚡ Workouts                   │
│ 👤 Profile                    │
│ ────────────────────────────  │
│ 🚪 Logout                     │
└──────────────────────────────┘
```

## 📸 Login & Redirect Flow

```
LOGIN PAGE
┌─────────────────────────────┐
│  📱 FitTrack                │
│                             │
│  Email:  [____________]     │
│  Pass:   [____________]     │
│                             │
│  [Sign In]  [Sign Up]       │
│                             │
└─────────────────────────────┘
         │ (member account)
         ▼
  ┌─────────────────────────────┐
  │ Backend validates          │
  │ Returns role: 'member'     │
  └─────────────────────────────┘
         │
         ▼
  ┌─────────────────────────────┐
  │ App.tsx checks role        │
  │ Routes to /member          │
  └─────────────────────────────┘
         │
         ▼
  ┌─────────────────────────────┐
  │ MemberPanel loaded          │
  │ RoleBasedNavigation shown   │
  │ Member dashboard rendered   │
  └─────────────────────────────┘
```

## 📸 Role-Based Access Control Flow

```
User: John (member)
Tries to access: /trainer

         │
         ▼
  ┌─────────────────────────────┐
  │ ProtectedRoute checks       │
  │ allowedRoles: ['trainer']   │
  └─────────────────────────────┘
         │
         ▼
  ┌─────────────────────────────┐
  │ Is user.role in            │
  │ allowedRoles?              │
  │                            │
  │ 'member' in ['trainer']?   │
  │ NO                         │
  └─────────────────────────────┘
         │
         ▼
  ┌─────────────────────────────┐
  │ Redirect to: /member        │
  │ (user's correct dashboard)  │
  └─────────────────────────────┘
```

## 📸 Color Scheme & Design System

### Role Card Colors
```
Member (Blue)
┌──────────────────────────────┐
│ From: #3B82F6                │
│ To:   #1D4ED8                │
│ Hex:  Blue gradient          │
└──────────────────────────────┘

Trainer (Orange)
┌──────────────────────────────┐
│ From: #F97316                │
│ To:   #EA580C                │
│ Hex:  Orange gradient        │
└──────────────────────────────┘

Admin (Purple)
┌──────────────────────────────┐
│ From: #A855F7                │
│ To:   #7E22CE                │
│ Hex:  Purple gradient        │
└──────────────────────────────┘
```

### Typography & Spacing
```
Header: 3xl, Bold, 32px
Subtitle: lg, Medium, 18px
Body: base, Regular, 16px
Small: sm, Regular, 14px

Padding: 
- Cards: 24px (6 units)
- Buttons: 12px (3 units)
- Sections: 32px (8 units)

Border Radius:
- Cards: 16px (rounded-2xl)
- Buttons: 12px (rounded-xl)
- Inputs: 12px (rounded-xl)
```

## 📸 Responsive Breakpoints

```
Mobile (< 640px)
├─ Single column layout
├─ Hamburger menu navigation
├─ Full-width buttons
└─ Stacked cards

Tablet (640px - 1024px)
├─ Two column layout
├─ Horizontal navigation
├─ Flexible spacing
└─ Grid-based cards

Desktop (> 1024px)
├─ Multi-column layout
├─ Full navigation bar
├─ Optimized spacing
└─ Responsive grid
```

---

## 🎨 Component Library Used

- **Shadcn/ui** for consistent UI components
- **Lucide React** for icons
- **Tailwind CSS** for styling
- **Radix UI** for accessible components

---

## ✨ Design Principles Applied

1. **Clarity**: Role cards clearly show what each role offers
2. **Consistency**: Same navigation patterns across all dashboards
3. **Accessibility**: Color contrast, keyboard navigation, screen readers
4. **Responsiveness**: Works seamlessly on all device sizes
5. **Feedback**: Visual indicators for current role and actions
6. **Security**: Clear role boundaries, no cross-role bleeding
7. **Performance**: Optimized component rendering, lazy loading

