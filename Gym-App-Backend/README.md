# Gym Management System API

A comprehensive gym management backend system built with FastAPI and MongoDB, featuring role-based access control, dynamic membership pricing, and complete workout management capabilities.

## 🏗️ System Architecture

### Technology Stack
- **Backend Framework**: FastAPI (Python 3.8+)
- **Database**: MongoDB with Motor (async driver)
- **Authentication**: JWT with bcrypt password hashing
- **Configuration**: Pydantic Settings with environment variables
- **Deployment**: Docker & Docker Compose ready

### Project Structure
```
gym-app/
├── app/
│   ├── core/
│   │   ├── config.py         # Application configuration
│   │   ├── database.py       # MongoDB connection setup
│   │   └── security.py       # Authentication & password handling
│   ├── models/
│   │   ├── user.py          # User and membership models
│   │   ├── workout.py       # Exercise definitions
│   │   ├── routine.py       # Workout routines
│   │   ├── attendance.py    # Check-in/out records
│   │   └── progress.py      # Progress tracking
│   ├── schemas/             # Request/response schemas
│   ├── routers/
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── workouts.py      # Exercise management
│   │   ├── routines.py      # Routine assignment
│   │   ├── membership.py    # Subscription management
│   │   ├── dashboard.py     # Analytics dashboards
│   │   ├── attendance.py    # Check-in/out tracking
│   │   └── progress.py      # Progress logging
│   ├── services/            # Business logic services
│   ├── utils/               # Utilities and dependencies
│   └── main.py              # FastAPI application entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## 🎯 Core Features

### 1. Role-Based Access Control
The system supports three distinct user roles with specific permissions:

#### **Admin**
- Complete system administration
- User management (create/edit trainers and members)
- Workout library management (CRUD operations)
- Membership plan configuration
- System-wide analytics and reporting
- Revenue tracking and insights

#### **Trainer**
- Assigned member management
- Workout routine creation and assignment
- Member progress monitoring
- Training session scheduling
- Performance analytics for assigned members

#### **Member**
- Personal workout routine access
- Progress tracking and logging
- Attendance management
- Membership details and billing
- Personal fitness analytics

### 2. Dynamic Membership System

#### Tier-Based Pricing Structure
- **Standard** ($29.99/month)
  - Basic gym access
  - Equipment usage
  - Locker facilities

- **Premium** ($49.99/month)
  - All Standard features
  - Group fitness classes
  - 2 personal trainer sessions/month
  - 2 guest passes/month

- **Elite** ($99.99/month)
  - All Premium features
  - Unlimited personal training
  - Nutrition consultation
  - Spa and wellness access
  - 5 guest passes/month

#### Pricing Features
- **Duration Options**: Monthly and Yearly subscriptions
- **Automatic Discounts**: 20% savings on yearly plans
- **Dynamic Calculation**: Real-time pricing with discount application
- **Savings Comparison**: Side-by-side cost analysis

### 3. Workout Management System

#### Exercise Library
- Comprehensive exercise database
- Categorized by type (strength, cardio, flexibility)
- Detailed specifications (sets, reps, weight)
- Admin-controlled CRUD operations

#### Routine Assignment
- Trainer-to-member workout assignments
- Multiple exercise combinations
- Status tracking (assigned, in-progress, completed)
- Flexible scheduling and modifications

#### Progress Tracking
- Detailed workout completion logging
- Performance metrics over time
- Goal setting and achievement tracking
- Historical data analysis

### 4. Attendance Management
- Digital check-in/check-out system
- Timestamp-based tracking
- Attendance streaks and patterns
- Member engagement analytics

## 🔐 Authentication & Security

### JWT Token System
- **Token Expiration**: 30 days (43,200 minutes)
- **Algorithm**: HS256 with configurable secret key
- **Automatic Refresh**: Seamless token renewal
- **Role Validation**: Endpoint-level permission checking

### Password Security
- **Hashing**: SHA-256 pre-hashing + bcrypt
- **Salt Rounds**: Configurable bcrypt rounds
- **Length Support**: Unlimited password length
- **Validation**: Strong password requirements

### Data Protection
- **Input Validation**: Pydantic schema validation
- **SQL Injection Prevention**: MongoDB NoSQL structure
- **CORS Configuration**: Controlled cross-origin access
- **Environment Isolation**: Configuration-based security

## 🗄️ Database Design

### Collections Schema

#### Users Collection
```json
{
  "_id": "ObjectId",
  "role": "admin|trainer|member",
  "name": "string",
  "email": "string (unique)",
  "password_hash": "string",
  "membership_plan": {
    "tier": "standard|premium|elite",
    "duration": "monthly|yearly",
    "amount": "number",
    "valid_till": "datetime",
    "is_active": "boolean",
    "features": "object",
    "purchased_at": "datetime"
  },
  "assigned_trainer": "ObjectId (optional)",
  "is_active": "boolean",
  "created_at": "datetime"
}
```

#### Workouts Collection
```json
{
  "_id": "ObjectId",
  "name": "string",
  "sets": "number",
  "reps": "number",
  "weight": "number (optional)",
  "created_by": "ObjectId (admin)",
  "created_at": "datetime"
}
```

#### Routines Collection
```json
{
  "_id": "ObjectId",
  "member_id": "ObjectId",
  "trainer_id": "ObjectId",
  "workout_ids": ["ObjectId"],
  "status": "assigned|in_progress|completed",
  "created_at": "datetime",
  "completed_at": "datetime (optional)"
}
```

#### Attendance Collection
```json
{
  "_id": "ObjectId",
  "member_id": "ObjectId",
  "timestamp": "datetime"
}
```

#### Progress Logs Collection
```json
{
  "_id": "ObjectId",
  "member_id": "ObjectId",
  "routine_id": "ObjectId",
  "workout_id": "ObjectId",
  "status": "completed|skipped|in_progress",
  "timestamp": "datetime"
}
```

## 🌐 API Endpoints

### Authentication
```
POST   /auth/signup          # User registration
POST   /auth/login           # User authentication
GET    /auth/me              # Current user profile
```

### Membership Management
```
GET    /membership/pricing                    # Get specific tier pricing
GET    /membership/pricing/all               # All pricing options
GET    /membership/pricing/compare/{tier}    # Compare monthly vs yearly
POST   /membership/purchase                  # Purchase membership
PUT    /membership/{member_id}               # Update member membership (Admin)
GET    /membership/member/{member_id}        # Get member membership details
```

### Workout Management
```
POST   /workouts/            # Create workout (Admin)
GET    /workouts/            # List all workouts
GET    /workouts/{id}        # Get specific workout
PUT    /workouts/{id}        # Update workout (Admin)
DELETE /workouts/{id}        # Delete workout (Admin)
```

### Routine Management
```
POST   /routines/assign                      # Assign routine to member (Trainer)
GET    /routines/trainer/{trainer_id}        # Get trainer's routines
GET    /routines/member/{member_id}          # Get member's routines
PUT    /routines/{routine_id}/complete       # Mark routine complete (Member)
```

### Progress Tracking
```
POST   /progress/log                         # Log workout progress (Member)
GET    /progress/member/{member_id}          # Get member progress
GET    /progress/routine/{routine_id}        # Get routine progress
```

### Attendance
```
POST   /attendance/log                       # Log attendance (Member)
GET    /attendance/member/{member_id}        # Get member attendance
GET    /attendance/today                     # Today's attendance (Admin/Trainer)
```

### Dashboard Analytics
```
GET    /dashboard/admin                      # Admin dashboard
GET    /dashboard/trainer/{trainer_id}       # Trainer dashboard
GET    /dashboard/member/{member_id}         # Member dashboard
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MongoDB (local or cloud)
- Docker (optional)

### Using Docker Compose (Recommended)

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd gym-app
   cp .env.example .env
   ```

2. **Configure Environment**
   ```bash
   # Edit .env file with your settings
   MONGODB_URL=mongodb://mongodb:27017
   DATABASE_NAME=gym_management
   JWT_SECRET_KEY=your-secure-secret-key
   JWT_ALGORITHM=HS256
   JWT_ACCESS_TOKEN_EXPIRE_MINUTES=43200
   ```

3. **Start Services**
   ```bash
   docker-compose up -d
   ```

4. **Access Application**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs
   - Alternative Docs: http://localhost:8000/redoc

### Manual Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup MongoDB**
   - Install MongoDB locally or use MongoDB Atlas
   - Update MONGODB_URL in .env file

3. **Run Application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## 🔧 Configuration

### Environment Variables
```env
# Database Configuration
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=gym_management

# JWT Configuration
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=43200

# Optional: CORS Configuration
CORS_ORIGINS=["http://localhost:3000"]
```

### Production Deployment
- Use MongoDB Atlas for cloud database
- Set secure JWT_SECRET_KEY (minimum 256-bit)
- Configure proper CORS origins
- Enable SSL/TLS termination
- Set up monitoring and logging

## 📊 Business Logic

### Membership Pricing Calculation
```python
# Automatic discount application
yearly_price = monthly_price * 12 * 0.8  # 20% discount

# Features by tier
TIER_FEATURES = {
    "standard": ["Basic gym access", "Equipment usage", "Lockers"],
    "premium": ["All Standard", "Group classes", "2 trainer sessions", "2 guest passes"],
    "elite": ["All Premium", "Unlimited training", "Nutrition", "Spa", "5 guest passes"]
}
```

### Progress Tracking Logic
- **Routine Status Flow**: assigned → in_progress → completed
- **Progress Logging**: Tracks individual workout completion within routines
- **Analytics Calculation**: Completion rates, streaks, and performance trends

### Role-Based Access
- **Route Decorators**: Automatic role validation on protected endpoints
- **Data Filtering**: Users only access authorized data
- **Admin Override**: Admins have system-wide access

## 🔍 API Usage Examples

### User Authentication
```python
# Login
POST /auth/login
{
    "email": "admin@gym.com",
    "password": "admin123"
}

# Response
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer",
    "user": {
        "id": "...",
        "role": "admin",
        "name": "Admin User",
        "email": "admin@gym.com"
    }
}
```

### Membership Purchase
```python
# Get pricing
GET /membership/pricing?tier=premium&duration=yearly

# Purchase
POST /membership/purchase
{
    "tier": "premium",
    "duration": "yearly"
}
```

### Workout Assignment
```python
# Create routine
POST /routines/assign
{
    "member_id": "member_object_id",
    "workout_ids": ["workout1_id", "workout2_id"]
}
```

## 🏥 Health Monitoring

### Health Check Endpoint
```
GET /health
Response: {"status": "healthy"}
```

### Application Metrics
- Database connection status
- API response times
- User activity patterns
- System resource usage

## 🔄 Development Workflow

### Adding New Features
1. **Define Model**: Add Pydantic models in `app/models/`
2. **Create Schema**: Define request/response schemas in `app/schemas/`
3. **Implement Router**: Add endpoints in appropriate router file
4. **Add Business Logic**: Implement services in `app/services/`
5. **Update Main**: Include router in `app/main.py`

### Database Operations
```python
# Example service function
async def create_workout(workout_data: WorkoutCreate, current_user: User, db):
    workout_dict = workout_data.dict()
    workout_dict["created_by"] = ObjectId(str(current_user.id))

    result = await db.workouts.insert_one(workout_dict)
    return await db.workouts.find_one({"_id": result.inserted_id})
```

## 📈 Performance Considerations

### Database Optimization
- **Indexing**: Email uniqueness, user roles, membership status
- **Aggregation**: Dashboard analytics using MongoDB aggregation pipeline
- **Connection Pooling**: Motor async driver with connection management

### API Performance
- **Async Operations**: Full async/await implementation
- **Pydantic Validation**: Fast JSON serialization/deserialization
- **Dependency Injection**: Efficient request handling

## 🛡️ Security Best Practices

### Data Validation
- **Input Sanitization**: Pydantic automatic validation
- **Type Safety**: Strong typing throughout application
- **Error Handling**: Graceful error responses without data exposure

### Authentication Security
- **Token Validation**: JWT signature verification on each request
- **Role Verification**: Endpoint-level permission checking
- **Password Storage**: Never store plain text passwords

## 📝 API Documentation

### Interactive Documentation
- **Swagger UI**: Available at `/docs` - Interactive API testing
- **ReDoc**: Available at `/redoc` - Clean API documentation
- **OpenAPI Schema**: Automatically generated from FastAPI

### Response Format Standards
```json
// Success Response
{
    "data": {...},
    "message": "Operation successful"
}

// Error Response
{
    "detail": "Error description",
    "status_code": 400
}
```

## 🆕 NEW: Enhanced Workout Library & Routine System

### What's New (Updated System)

The Gym Management System has been updated with a completely restructured workout and routine management system:

#### 🏋️ Hierarchical Workout Library
- **Categories**: Main workout groups (e.g., Chest, Back, Legs, Shoulders)
- **Subtypes**: Specific muscle groups under each category (e.g., Upper Chest, Lower Chest)
- **Exercises**: Individual exercises under each subtype with default sets/reps

#### 📋 Enhanced Routine Assignment
- **Admin & Trainer Access**: Both can now create routines for members
- **Smart Auto-Population**: Select category and subtypes, system auto-fetches all exercises
- **Default Values**: Each exercise starts with default 2 sets and 20 reps
- **Member Customization**: Members can update sets, reps, and weight for each exercise

#### 📊 Advanced Progress Tracking
- **Detailed Logging**: Track sets, reps, weight, status, and notes for each exercise
- **Historical Data**: Complete exercise history for performance analysis
- **Exercise-Specific Tracking**: View progress over time for specific exercises
- **Trainer Insights**: Trainers can review member progress to plan next sessions

### New API Endpoints

#### Workout Library Management (Admin Only)
```
POST   /workout-library/category                                  # Create category
GET    /workout-library/categories                                # List all categories
GET    /workout-library/category/{category_id}                    # Get category details
PUT    /workout-library/category/{category_id}                    # Update category
DELETE /workout-library/category/{category_id}                    # Delete category

POST   /workout-library/category/{category_id}/subtype            # Create subtype
PUT    /workout-library/category/{category_id}/subtype/{id}       # Update subtype
DELETE /workout-library/category/{category_id}/subtype/{id}       # Delete subtype

POST   /workout-library/category/{c_id}/subtype/{s_id}/exercise   # Create exercise
PUT    /workout-library/category/{c_id}/subtype/{s_id}/exercise/{e_id}  # Update exercise
DELETE /workout-library/category/{c_id}/subtype/{s_id}/exercise/{e_id}  # Delete exercise
```

#### Enhanced Routines (Admin & Trainer)
```
POST   /api/routines/assign                      # Assign routine (Admin/Trainer)
GET    /api/routines/member/{member_id}          # Get member routines
GET    /api/routines/{routine_id}                # Get routine details
PUT    /api/routines/{routine_id}/exercise       # Update exercise in routine (Member)
PUT    /api/routines/{routine_id}/complete       # Mark complete (Member)
```

#### Enhanced Progress Tracking (Member)
```
POST   /api/progress/log                         # Log detailed progress
GET    /api/progress/member/{member_id}          # Get member progress
GET    /api/progress/routine/{routine_id}        # Get routine progress
GET    /api/progress/exercise/{exercise_id}      # Get exercise history
PUT    /api/progress/{progress_id}               # Update progress log
DELETE /api/progress/{progress_id}               # Delete progress log
```

### New Database Collections

#### Workout Categories Collection
```json
{
  "_id": "ObjectId",
  "name": "Chest",
  "description": "Chest muscle workouts",
  "subtypes": [
    {
      "_id": "ObjectId",
      "name": "Upper Chest",
      "exercises": [
        {
          "_id": "ObjectId",
          "name": "Incline Bench Press",
          "description": "Press on incline bench",
          "default_sets": 3,
          "default_reps": 12,
          "created_at": "datetime"
        }
      ],
      "created_at": "datetime"
    }
  ],
  "created_by": "ObjectId (admin)",
  "created_at": "datetime"
}
```

#### Routines New Collection
```json
{
  "_id": "ObjectId",
  "member_id": "ObjectId",
  "trainer_id": "ObjectId (optional)",
  "category_id": "ObjectId",
  "category_name": "Chest",
  "subtype_ids": ["ObjectId"],
  "subtype_names": ["Upper Chest", "Lower Chest"],
  "exercises": [
    {
      "exercise_id": "ObjectId",
      "exercise_name": "Incline Bench Press",
      "sets": 3,
      "reps": 12,
      "weight": 30.5
    }
  ],
  "status": "assigned|in_progress|completed",
  "created_by": "ObjectId",
  "created_by_role": "admin|trainer",
  "created_at": "datetime",
  "completed_at": "datetime (optional)"
}
```

#### Exercise Progress Collection
```json
{
  "_id": "ObjectId",
  "member_id": "ObjectId",
  "routine_id": "ObjectId",
  "exercise_id": "ObjectId",
  "exercise_name": "Incline Bench Press",
  "sets": 3,
  "reps": 12,
  "weight": 30.5,
  "status": "completed|skipped|in_progress",
  "notes": "Felt strong today",
  "timestamp": "datetime"
}
```

### Migration Notes

#### Backward Compatibility
- ✅ Old workout/routine/progress endpoints still work
- ✅ Existing data remains intact
- ✅ New endpoints use `/api` prefix to avoid conflicts
- ⚠️ Old endpoints marked as deprecated in documentation

#### Recommended Migration Path
1. **Phase 1**: Create workout library structure (categories, subtypes, exercises)
2. **Phase 2**: Start using new routine assignment endpoints
3. **Phase 3**: Members use new progress tracking features
4. **Phase 4**: Deprecate old endpoints after full migration

## 🔮 Future Enhancements

### Potential Features
- **Real-time Notifications**: WebSocket integration for live updates
- **File Upload**: Exercise demonstration videos and images
- **Payment Integration**: Stripe/PayPal for membership purchases
- **Email System**: Automated notifications and reminders
- **Reporting**: Advanced analytics with PDF export
- **Mobile API**: Optimized endpoints for mobile applications

### Scalability Considerations
- **Microservices**: Split into focused service components
- **Caching**: Redis integration for frequently accessed data
- **Load Balancing**: Multiple instance deployment
- **Database Sharding**: Horizontal scaling for large user bases

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create feature branch
3. Follow code style guidelines
4. Add comprehensive tests
5. Submit pull request

### Code Standards
- **PEP 8**: Python style guide compliance
- **Type Hints**: Full type annotation
- **Docstrings**: Comprehensive function documentation
- **Error Handling**: Proper exception management

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For questions, issues, or contributions:
- **Documentation**: Available at `/docs` endpoint
- **Issues**: GitHub Issues for bug reports
- **Features**: Feature requests welcome
- **Security**: Report security issues privately

---

**Built with ❤️ using FastAPI and MongoDB**