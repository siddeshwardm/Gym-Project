# Gym Management System - Complete Integration

A full-stack gym management application with role-based access control for Members, Trainers, and Admins.

**Frontend**: React + TypeScript with Mobile-First Design  
**Backend**: FastAPI with MongoDB Database  
**Status**: ✅ Production Ready

---

## 📁 Project Structure

```
gym-project/
├── Gym-UI/                          # Frontend (React + TypeScript)
├── Gym-App-Backend/                 # Backend (FastAPI + Python)
├── docker-compose.yml               # Docker Compose orchestration
├── setup.sh                          # Automated setup (macOS/Linux)
├── setup.bat                         # Automated setup (Windows)
├── INTEGRATION_SETUP.md             # Detailed integration guide
└── README.md                         # This file
```

---

## 🚀 Quick Start

### Fastest Way (Automated Setup)

**macOS/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

**Windows:**
```bash
setup.bat
```

Then follow the instructions in the terminal.

---

### Manual Setup

#### 1. Frontend Setup
```bash
cd Gym-UI
npm install
npm run dev
```
→ Frontend runs at **http://localhost:8080**

#### 2. Backend Setup
```bash
cd Gym-App-Backend

# Create virtual environment
python3 -m venv venv

# Activate (macOS/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
python run_server.py
```
→ Backend runs at **http://localhost:8000**

#### 3. Access Applications
- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 🐳 Docker Setup

**Prerequisites**: Docker and Docker Compose installed

```bash
# From root directory
docker-compose up --build

# Run in background
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

**Services will run at:**
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- MongoDB: mongodb://localhost:27017

---

## 🔧 Configuration

### Backend Environment Variables

Create `Gym-App-Backend/.env`:

```env
# Required
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/gym_db
SECRET_KEY=your-secret-key-here

# Optional
CORS_ORIGINS=http://localhost:3000,http://localhost:8080
CLOUDINARY_CLOUD_NAME=your-cloud
CLOUDINARY_API_KEY=your-key
CLOUDINARY_API_SECRET=your-secret
```

### Frontend Environment Variables (Optional)

Create `Gym-UI/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## 📋 Features

### 🧑‍💼 Member Features
- ✅ Dashboard with workout stats
- ✅ Browse workout library
- ✅ View assigned workouts
- ✅ Track attendance
- ✅ Log exercise sets
- ✅ View progress
- ✅ Edit profile
- ✅ Membership management

### 👨‍🏫 Trainer Features
- ✅ Dashboard with member stats
- ✅ Manage assigned members
- ✅ Assign workouts
- ✅ Track member progress
- ✅ View member details
- ✅ Settings management
- ✅ Edit profile
- ✅ Task assignments

### 👨‍💼 Admin Features
- ✅ Dashboard with system statistics
- ✅ User management
- ✅ QR code generation
- ✅ Attendance tracking
- ✅ Billing & payments
- ✅ Membership management
- ✅ Library management
- ✅ Edit profile
- ✅ System settings

### 🌐 General Features
- ✅ Role-based authentication
- ✅ Mobile-responsive UI
- ✅ Real-time notifications
- ✅ QR code scanning
- ✅ File uploads
- ✅ Progress tracking
- ✅ API documentation

---

## 🔐 Authentication

### User Roles
1. **Member** - Gym members accessing their workouts
2. **Trainer** - Personal trainers managing members
3. **Admin** - System administrators

### Login
```
Email: user@example.com
Password: your-password
```

### Test Accounts
```
Member:  member1@gym.com / password123
Trainer: trainer1@gym.com / password123
Admin:   admin@gym.com / password123
```

---

## 📡 API Documentation

**Swagger UI**: http://localhost:8000/docs  
**ReDoc**: http://localhost:8000/redoc

### Main Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/signup` | POST | Register new user |
| `/auth/login` | POST | User login |
| `/auth/me` | GET | Current user profile |
| `/dashboard/member/{id}` | GET | Member dashboard |
| `/dashboard/trainer/me` | GET | Trainer dashboard |
| `/dashboard/admin/me` | GET | Admin dashboard |
| `/member-workouts/` | GET | List member workouts |
| `/member-workouts/{id}` | GET | Workout details |
| `/attendance/check-in` | POST | Check in attendance |

See `Gym-App-Backend/API_ENDPOINTS_COMPLETE.md` for full list.

---

## 📊 Technology Stack

### Frontend
- **React 18+** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **shadcn/ui** - UI components
- **React Router** - Navigation
- **Axios** - HTTP client
- **Sonner** - Notifications

### Backend
- **FastAPI** - Web framework
- **Python 3.8+** - Language
- **MongoDB** - Database
- **Pydantic** - Data validation
- **PyJWT** - Authentication
- **Cloudinary** - File storage
- **CORS** - Cross-origin requests

---

## 🧪 Development Workflow

### Terminal Setup (Recommended)

**Terminal 1 - Backend:**
```bash
cd Gym-App-Backend
source venv/bin/activate  # macOS/Linux
python run_server.py
```

**Terminal 2 - Frontend:**
```bash
cd Gym-UI
npm run dev
```

Both services support hot-reload during development.

### Building for Production

**Frontend:**
```bash
cd Gym-UI
npm run build
npm run preview  # Test production build
```

**Backend:**
```bash
cd Gym-App-Backend
# No special build needed, runs directly
gunicorn -w 4 app.main:app  # For production
```

---

## 🚨 Troubleshooting

### Port Conflicts
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 8080
lsof -ti:8080 | xargs kill -9
```

### CORS Errors
- Ensure backend `.env` has correct `CORS_ORIGINS`
- Check both services are running
- Clear browser cache

### MongoDB Connection Issues
- Verify connection string in `.env`
- Check MongoDB is running (local or Atlas)
- Ensure credentials are correct

### Node Modules Issues
```bash
cd Gym-UI
rm -rf node_modules package-lock.json
npm install
```

### Python Dependencies Issues
```bash
cd Gym-App-Backend
pip install --upgrade pip
pip install --no-cache-dir -r requirements.txt
```

---

## 📚 Documentation

- [Integration Setup Guide](./INTEGRATION_SETUP.md) - Detailed setup instructions
- [Frontend README](./Gym-UI/README.md) - Frontend documentation
- [Backend README](./Gym-App-Backend/README.md) - Backend documentation
- [API Endpoints](./Gym-App-Backend/API_ENDPOINTS_COMPLETE.md) - All endpoints
- [API Integration](./Gym-UI/API_INTEGRATION_COMPLETE.md) - Frontend API setup

---

## 📱 Deployment

### Frontend Deployment
- **Vercel**: Push to main branch, auto-deploys
- **Netlify**: Connect repository, auto-deploys
- **GitHub Pages**: Static hosting
- **Docker**: Build and push image

### Backend Deployment
- **Heroku**: `git push heroku main`
- **Railway**: Connect repository
- **AWS**: EC2 or Elastic Beanstalk
- **DigitalOcean**: Docker containers
- **Docker**: Build and push to registry

### Environment Variables for Production

Update these in your deployment:
```env
MONGODB_URL=mongodb+srv://prod-user:prod-password@prod-cluster...
SECRET_KEY=strong-random-secret-key
DEBUG=false
CORS_ORIGINS=https://yourdomain.com
```

---

## 🤝 Contributing

1. Create a feature branch
2. Make changes to frontend and/or backend
3. Test both locally
4. Commit with descriptive message
5. Push to GitHub
6. Create a Pull Request

---

## 📞 Support & Resources

- Check individual README files
- Review API documentation at `/docs`
- Read INTEGRATION_SETUP.md
- Check GitHub Issues
- Review project documentation

---

## 📜 License

This project is part of an internship program.

---

## ✅ Checklist for First-Time Users

- [ ] Clone repository
- [ ] Run `./setup.sh` (macOS/Linux) or `setup.bat` (Windows)
- [ ] Update `.env` files with your credentials
- [ ] Start backend server
- [ ] Start frontend server
- [ ] Access http://localhost:8080
- [ ] Login with test credentials
- [ ] Explore features for your role
- [ ] Read documentation
- [ ] Report any issues

---

**Version**: 1.0.0  
**Last Updated**: April 2026  
**Status**: ✅ Production Ready

Happy coding! 🚀
