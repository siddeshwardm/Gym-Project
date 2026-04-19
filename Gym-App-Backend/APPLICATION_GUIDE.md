# Gym Management System - Simple Guide

## What is this Application?

A complete gym management backend system that handles:
- User management (Admin, Trainers, Members)
- Membership plans and billing
- Workout library and assignment
- Progress tracking
- Attendance monitoring
- QR code generation for gym access

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT (Frontend)                        │
│                    (Mobile App / Web App)                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP Requests
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Routers    │──│   Services   │──│    Models    │          │
│  │  (Endpoints) │  │ (Business    │  │   (Schema)   │          │
│  │              │  │   Logic)     │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         │                  │                  │                  │
│         └──────────────────┴──────────────────┘                  │
│                             │                                    │
└─────────────────────────────┼────────────────────────────────────┘
                             │
                             │ Motor (Async Driver)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MongoDB Database                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │  Users   │ │ Workouts │ │ Routines │ │ Progress │          │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                        │
│  │Attendance│ │Membership│ │ QR Codes │                        │
│  └──────────┘ └──────────┘ └──────────┘                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## User Roles & Permissions

### Admin
- Full system access
- Create/manage trainers and members
- Build workout library (categories, exercises)
- View all analytics and dashboards
- Manage membership plans

### Trainer
- View assigned members only
- Create workout routines for members
- Track member progress
- View member analytics

### Member
- View personal workout routines
- Log workout progress
- Track attendance
- View personal dashboard
- Manage membership

---

## Complete System Flow

### 1. Admin Workflow
```
                    ┌──────────────┐
                    │   Login as   │
                    │    Admin     │
                    └──────┬───────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
    ┌─────────┐    ┌──────────────┐  ┌────────────┐
    │ Create  │    │    Build      │  │   View     │
    │ Users   │    │   Workout     │  │ Dashboard  │
    │(Trainer,│    │   Library     │  │ & Reports  │
    │ Member) │    └──────────────┘  └────────────┘
    └────┬────┘
         │
         ▼
    ┌─────────────┐
    │   Assign    │
    │ Trainer to  │
    │   Member    │
    └─────────────┘
```

### 2. Trainer Workflow
```
                    ┌──────────────┐
                    │   Login as   │
                    │   Trainer    │
                    └──────┬───────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
    ┌──────────┐   ┌──────────────┐  ┌────────────┐
    │   View   │   │  Create &    │  │   Track    │
    │ Assigned │   │   Assign     │  │  Member    │
    │ Members  │   │   Workout    │  │  Progress  │
    └──────────┘   │   Routines   │  └────────────┘
                   └──────────────┘
```

### 3. Member Workflow
```
                    ┌──────────────┐
                    │   Login as   │
                    │    Member    │
                    └──────┬───────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
    ┌──────────┐   ┌──────────────┐  ┌────────────┐
    │ Purchase │   │     View     │  │ Check-in/  │
    │Membership│   │  Assigned    │  │ Check-out  │
    └────┬─────┘   │   Workouts   │  └────────────┘
         │         └──────┬───────┘
         │                │
         │                ▼
         │         ┌──────────────┐
         │         │     Log      │
         │         │   Progress   │
         │         │ (Sets, Reps, │
         │         │   Weight)    │
         │         └──────┬───────┘
         │                │
         └────────────────┼────────────────┐
                          │                │
                          ▼                ▼
                   ┌──────────────┐  ┌────────────┐
                   │     View     │  │   View     │
                   │   Personal   │  │ Attendance │
                   │  Dashboard   │  │  History   │
                   └──────────────┘  └────────────┘
```

---

## Authentication Flow

```
┌──────────┐
│  User    │
│ Starts   │
└────┬─────┘
     │
     ▼
┌──────────────────┐      ┌─────────────┐
│   Signup with    │─────▶│  Password   │
│ Email/Password   │      │   Hashed    │
└──────────────────┘      │  (SHA-256   │
                          │  + bcrypt)  │
                          └─────┬───────┘
                                │
                                ▼
                          ┌─────────────┐
                          │   User      │
                          │  Created    │
                          │  in DB      │
                          └─────────────┘

┌──────────┐
│  Login   │
│   with   │
│  Email/  │
│   Phone  │
└────┬─────┘
     │
     ▼
┌──────────────────┐      ┌─────────────┐
│   Verify         │─────▶│     JWT     │
│   Password       │ Yes  │    Token    │
└────┬─────────────┘      │  Generated  │
     │ No                 │ (30 days)   │
     ▼                    └─────────────┘
┌──────────────────┐
│  Return Error    │
│ Invalid Creds    │
└──────────────────┘
```

---

## Database Collections

### Main Collections

```
┌─────────────────────────────────────────────────────────────┐
│                         USERS                                │
├─────────────────────────────────────────────────────────────┤
│ _id, role, name, email, phone_number, password_hash,        │
│ membership_plan, assigned_trainer, is_active, created_at    │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                │                           │
                ▼                           ▼
┌───────────────────────────┐   ┌───────────────────────────┐
│   WORKOUT CATEGORIES      │   │    ROUTINES (NEW)         │
├───────────────────────────┤   ├───────────────────────────┤
│ _id, name, description,   │   │ _id, member_id,           │
│ subtypes: [               │   │ trainer_id, category_id,  │
│   {                       │   │ exercises: [              │
│     _id, name,            │   │   {exercise_id, sets,     │
│     exercises: [...]      │   │    reps, weight}          │
│   }                       │   │ ], status, created_at     │
│ ]                         │   └───────────────────────────┘
└───────────────────────────┘                │
                                              ▼
                              ┌───────────────────────────┐
                              │   EXERCISE PROGRESS       │
                              ├───────────────────────────┤
                              │ _id, member_id,           │
                              │ routine_id, exercise_id,  │
                              │ sets, reps, weight,       │
                              │ status, notes, timestamp  │
                              └───────────────────────────┘

┌───────────────────────────┐   ┌───────────────────────────┐
│     ATTENDANCE            │   │       QR CODES            │
├───────────────────────────┤   ├───────────────────────────┤
│ _id, member_id,           │   │ _id, member_id, qr_data,  │
│ timestamp                 │   │ created_at, expires_at    │
└───────────────────────────┘   └───────────────────────────┘
```

---

## API Endpoint Map

### Authentication (`/auth`)
| Method | Endpoint | Description | Who Can Use |
|--------|----------|-------------|-------------|
| POST | `/auth/signup` | Register new user | Anyone |
| POST | `/auth/login` | Login with email/phone | Anyone |
| GET | `/auth/me` | Get current user profile | Authenticated |

### Membership (`/membership`)
| Method | Endpoint | Description | Who Can Use |
|--------|----------|-------------|-------------|
| GET | `/membership/pricing` | Get pricing for a tier | Anyone |
| GET | `/membership/pricing/all` | Get all pricing options | Anyone |
| POST | `/membership/purchase` | Purchase membership | Member |
| PUT | `/membership/{id}` | Update membership | Admin |

### Workout Library (`/workout-library`)
| Method | Endpoint | Description | Who Can Use |
|--------|----------|-------------|-------------|
| POST | `/workout-library/category` | Create category | Admin |
| GET | `/workout-library/categories` | List all categories | All |
| POST | `/workout-library/category/{id}/subtype` | Add subtype | Admin |
| POST | `/workout-library/.../exercise` | Add exercise | Admin |

### Routines (`/api/routines`)
| Method | Endpoint | Description | Who Can Use |
|--------|----------|-------------|-------------|
| POST | `/api/routines/assign` | Assign routine to member | Admin/Trainer |
| GET | `/api/routines/member/{id}` | Get member routines | Member/Trainer |
| PUT | `/api/routines/{id}/exercise` | Update exercise in routine | Member |
| PUT | `/api/routines/{id}/complete` | Mark routine complete | Member |

### Progress (`/api/progress`)
| Method | Endpoint | Description | Who Can Use |
|--------|----------|-------------|-------------|
| POST | `/api/progress/log` | Log workout progress | Member |
| GET | `/api/progress/member/{id}` | Get member progress | Member/Trainer |
| GET | `/api/progress/exercise/{id}` | Get exercise history | Member/Trainer |

### Attendance (`/attendance`)
| Method | Endpoint | Description | Who Can Use |
|--------|----------|-------------|-------------|
| POST | `/attendance/log` | Log check-in/out | Member |
| GET | `/attendance/member/{id}` | Get member attendance | Member/Trainer |
| GET | `/attendance/today` | Get today's attendance | Admin/Trainer |

### Dashboard (`/dashboard`)
| Method | Endpoint | Description | Who Can Use |
|--------|----------|-------------|-------------|
| GET | `/dashboard/admin` | Admin analytics | Admin |
| GET | `/dashboard/trainer/{id}` | Trainer dashboard | Trainer |
| GET | `/dashboard/member/{id}` | Member dashboard | Member |

### QR Code (`/qr-code`)
| Method | Endpoint | Description | Who Can Use |
|--------|----------|-------------|-------------|
| POST | `/qr-code/generate` | Generate QR code | Member |
| GET | `/qr-code/{id}` | Get QR code | Member |

---

## How to Use - Quick Start Guide

### Step 1: Setup & Run
```bash
# Install dependencies
pip install -r requirements.txt

# Configure .env file
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=gym_management
JWT_SECRET_KEY=your-secret-key

# Run the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Access API Documentation
http://localhost:8000/docs
```

### Step 2: Create Admin User
```json
POST /auth/signup
{
  "role": "admin",
  "name": "Admin User",
  "email": "admin@gym.com",
  "password": "admin123"
}
```

### Step 3: Build Workout Library (Admin)
```
1. Create Category (e.g., "Chest")
2. Add Subtype (e.g., "Upper Chest")
3. Add Exercises (e.g., "Incline Bench Press")
4. Repeat for all workout categories
```

### Step 4: Create Trainers & Members (Admin)
```json
POST /auth/signup
{
  "role": "trainer",
  "name": "John Trainer",
  "email": "trainer@gym.com",
  "password": "trainer123"
}

POST /auth/signup
{
  "role": "member",
  "name": "Jane Member",
  "email": "member@gym.com",
  "password": "member123",
  "assigned_trainer": "trainer_object_id"
}
```

### Step 5: Assign Workouts (Trainer)
```json
POST /api/routines/assign
{
  "member_id": "member_object_id",
  "category_id": "chest_category_id",
  "subtype_ids": ["upper_chest_id"]
}
```

### Step 6: Member Logs Progress
```json
POST /api/progress/log
{
  "routine_id": "routine_id",
  "exercise_id": "exercise_id",
  "sets": 3,
  "reps": 12,
  "weight": 30.5,
  "status": "completed",
  "notes": "Felt strong today"
}
```

---

## Membership Tiers Explained

| Tier | Price (Monthly) | Price (Yearly) | Features |
|------|-----------------|----------------|----------|
| **Standard** | $29.99 | $287.90 (20% off) | Basic gym access, Equipment, Lockers |
| **Premium** | $49.99 | $479.90 (20% off) | Standard + Group classes, 2 trainer sessions, 2 guest passes |
| **Elite** | $99.99 | $959.90 (20% off) | Premium + Unlimited training, Nutrition, Spa, 5 guest passes |

Yearly plans automatically get 20% discount!

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| **Backend Framework** | FastAPI (Python) |
| **Database** | MongoDB (Motor async driver) |
| **Authentication** | JWT (JSON Web Tokens) |
| **Password Hashing** | SHA-256 + bcrypt |
| **API Documentation** | Swagger UI (auto-generated) |
| **Server** | Uvicorn (ASGI server) |

---

## Improvement Suggestions

### 1. **Frontend Development**
```
Priority: HIGH
Build a React/Vue.js frontend to interact with the API
- Member dashboard
- Trainer workout assignment interface
- Admin control panel
```

### 2. **Payment Integration**
```
Priority: MEDIUM
Add Stripe/PayPal for membership purchases
- Automatic membership activation
- Recurring billing
- Payment history tracking
```

### 3. **Notifications System**
```
Priority: MEDIUM
Implement email/SMS notifications
- Membership expiry reminders
- Workout assignment notifications
- Progress milestone achievements
```

### 4. **Analytics Enhancement**
```
Priority: MEDIUM
Add advanced analytics
- Member retention rate
- Most popular workouts
- Peak gym hours
- Revenue forecasting
```

### 5. **Mobile App**
```
Priority: HIGH
Develop mobile app (React Native/Flutter)
- Easier progress logging
- QR code scanning for check-in
- Push notifications
- Offline support
```

### 6. **File Upload**
```
Priority: LOW
Add exercise demonstration videos/images
- AWS S3 integration
- Video streaming
- Image optimization
```

### 7. **Social Features**
```
Priority: LOW
Add social components
- Member community feed
- Workout challenges
- Leaderboards
- Achievement badges
```

### 8. **Export & Reporting**
```
Priority: MEDIUM
Add export functionality
- PDF reports
- Excel exports
- Email reports
- Custom date ranges
```

### 9. **Real-time Features**
```
Priority: LOW
WebSocket integration
- Live gym occupancy
- Real-time notifications
- Live trainer chat
```

### 10. **Security Enhancements**
```
Priority: HIGH
Improve security
- Rate limiting
- 2FA authentication
- IP whitelisting for admin
- Audit logs
```

---

## Current Features Status

### ✅ Fully Implemented
- User authentication (JWT)
- Role-based access control
- Hierarchical workout library
- Workout routine assignment
- Progress tracking
- Attendance logging
- Membership management
- QR code generation
- Dashboard analytics

### 🟡 Partially Implemented
- Email notifications (structure exists)
- Advanced analytics (basic implementation)

### ❌ Not Implemented
- Payment processing
- File uploads
- Mobile app
- Social features
- Real-time updates

---

## Testing the API

### Using Swagger UI
```
1. Open http://localhost:8000/docs
2. Click on any endpoint
3. Click "Try it out"
4. Fill in the parameters
5. Click "Execute"
6. View the response
```

### Using Postman/cURL
```bash
# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@gym.com","password":"admin123"}'

# Use the token for authenticated requests
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## Common Issues & Solutions

### Issue 1: MongoDB Connection Failed
```
Solution: Ensure MongoDB is running
- Check MONGODB_URL in .env
- Start MongoDB: mongod
- Or use MongoDB Atlas (cloud)
```

### Issue 2: Token Expired
```
Solution: Login again to get new token
- Tokens expire after 30 days
- Store token securely in client
```

### Issue 3: Permission Denied
```
Solution: Check user role
- Ensure user has correct role (admin/trainer/member)
- Some endpoints are role-specific
```

---

## Project Structure Simplified

```
GYM APP/
│
├── app/
│   ├── main.py              # Application entry point
│   │
│   ├── core/                # Core functionality
│   │   ├── config.py        # Settings & environment variables
│   │   ├── database.py      # MongoDB connection
│   │   ├── security.py      # JWT & password hashing
│   │   └── database_indexes.py  # Database indexes
│   │
│   ├── models/              # Data models (Pydantic)
│   │   ├── user.py          # User model
│   │   ├── workout_library.py  # Workout structures
│   │   ├── member_workout.py   # Routine model
│   │   ├── progress_new.py  # Progress tracking
│   │   └── attendance.py    # Attendance model
│   │
│   ├── schemas/             # Request/Response schemas
│   │   ├── user.py
│   │   ├── workout_library.py
│   │   └── ...
│   │
│   ├── routers/             # API endpoints
│   │   ├── auth.py          # Authentication routes
│   │   ├── membership.py    # Membership routes
│   │   ├── workout_library.py  # Workout CRUD
│   │   ├── member_workout.py   # Routine assignment
│   │   ├── progress_new.py  # Progress logging
│   │   ├── attendance.py    # Attendance tracking
│   │   ├── dashboard.py     # Analytics
│   │   └── qr_code.py       # QR code generation
│   │
│   ├── services/            # Business logic
│   │   ├── membership_pricing.py
│   │   └── qr_code_service.py
│   │
│   └── utils/               # Helper functions
│       ├── dependencies.py  # Auth dependencies
│       └── helpers.py       # Utility functions
│
├── .env                     # Environment variables
├── requirements.txt         # Python dependencies
├── README.md               # Detailed documentation
└── generate_tokens.py      # Token generation utility
```

---

## Next Steps to Get Started

1. **Run the Application**
   - Follow "Step 1: Setup & Run" above
   - Access http://localhost:8000/docs

2. **Create Admin Account**
   - Use Swagger UI to signup as admin
   - Login to get JWT token

3. **Build Workout Library**
   - Create categories (Chest, Back, Legs, etc.)
   - Add subtypes and exercises

4. **Create Test Users**
   - Create 1 trainer
   - Create 1-2 members
   - Assign trainer to members

5. **Test the Workflow**
   - Trainer assigns workout to member
   - Member logs progress
   - View dashboards

6. **Plan Improvements**
   - Choose priorities from suggestions above
   - Start with frontend or payment integration

---

## Support & Documentation

- **API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Root Endpoint**: http://localhost:8000/

---

**Version**: 2.0.0
**Last Updated**: 2025
**Status**: Production Ready
