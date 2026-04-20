# Gym Management System - Monorepo Integration Guide

This is a monorepo containing both the frontend (Gym-UI) and backend (Gym-App-Backend) for the complete Gym Management System.

## 📁 Project Structure

```
internship-artsy/
├── Gym-UI/                          # Frontend (React + TypeScript)
│   ├── src/
│   ├── package.json
│   ├── vite.config.ts
│   └── README.md
│
├── Gym-App-Backend/                 # Backend (FastAPI + Python)
│   ├── app/
│   ├── requirements.txt
│   ├── run_server.py
│   └── README.md
│
├── docker-compose.yml               # Run both services with Docker
├── .env.example                     # Environment variables template
└── INTEGRATION_SETUP.md             # This file
```

## 🚀 Quick Start

### Option 1: Run Locally (Recommended for Development)

#### Prerequisites
- Node.js 18+ and npm
- Python 3.8+
- MongoDB (local or Atlas connection string)

#### Frontend Setup
```bash
cd Gym-UI
npm install
npm run dev
```
Frontend will be available at: **http://localhost:8083**

#### Backend Setup
```bash
cd Gym-App-Backend
python -m venv venv

# macOS/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
python run_server.py
```
Backend will be available at: **http://localhost:8000**

---

### Option 2: Run with Docker Compose

#### Prerequisites
- Docker and Docker Compose installed

#### Steps
```bash
# From the root directory
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

Services will be available at:
- Frontend: **http://localhost:3000**
- Backend: **http://localhost:8000**
- API Docs: **http://localhost:8000/docs**

---

## 🔧 Environment Configuration

### Backend Environment Variables
Create `.env` file in `Gym-App-Backend/` based on `.env.example`:

```env
# Database
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/gym_db

# JWT
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:8083

# Cloudinary (optional)
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret
```

### Frontend Environment Variables
Create `.env` file in `Gym-UI/` if needed:

```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## 📡 API Integration

### Frontend API Configuration
The frontend is configured to communicate with the backend at:
- **Local Development**: `http://localhost:8000`
- **Production**: Update in `Gym-UI/src/api/client.ts`

### Key API Endpoints
- Authentication: `POST /auth/signup`, `POST /auth/login`
- Member Dashboard: `GET /dashboard/member/{id}`
- Trainer Dashboard: `GET /dashboard/trainer/me`
- Admin Dashboard: `GET /dashboard/admin/me`

See `Gym-App-Backend/API_ENDPOINTS_COMPLETE.md` for full endpoint list.

---

## 🎯 Features

### Frontend (Gym-UI)
✅ Role-based authentication (Member, Trainer, Admin)
✅ Responsive mobile-first design
✅ Real-time dashboard and statistics
✅ Workout management
✅ Profile editing for all roles
✅ QR code scanning
✅ Attendance tracking
✅ Progress monitoring

### Backend (Gym-App-Backend)
✅ RESTful API with 15+ services
✅ JWT authentication
✅ MongoDB database
✅ Role-based access control
✅ Comprehensive error handling
✅ File upload support (Cloudinary)
✅ Input validation (Pydantic)
✅ API documentation (FastAPI Swagger)

---

## 🐳 Docker Integration

### Available Services
- `frontend`: React development server
- `backend`: FastAPI application
- `mongodb`: MongoDB database (optional, can use Atlas)

### Docker Commands
```bash
# Build images
docker-compose build

# Start services
docker-compose up

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Remove volumes
docker-compose down -v
```

---

## 🔄 Development Workflow

### Starting Both Services
1. **Terminal 1 - Backend**
   ```bash
   cd Gym-App-Backend
   source venv/bin/activate
   python run_server.py
   ```

2. **Terminal 2 - Frontend**
   ```bash
   cd Gym-UI
   npm run dev
   ```

### Hot Reload
- Frontend: Auto-reloads on file changes (Vite)
- Backend: Configure auto-reload in `run_server.py` with `--reload` flag

### Testing API
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## 📝 Development Best Practices

### Frontend
- Keep API calls in `src/api/` services
- Use React Context for state management
- Follow component composition patterns
- Update TypeScript types in `src/types/`

### Backend
- Keep business logic in `app/services/`
- Use Pydantic schemas for validation
- Add proper error handling with HTTPException
- Document endpoints with docstrings

### Shared
- Keep environment variables in `.env` files (never commit)
- Use consistent naming conventions
- Follow the existing project structure
- Add tests before committing major changes

---

## 🚨 Troubleshooting

### CORS Errors
**Frontend can't reach Backend?**
- Check `CORS_ORIGINS` in backend `.env`
- Ensure backend is running on correct port
- Check browser console for actual URL being called

### Port Already in Use
```bash
# Kill process on port 8000 (backend)
lsof -ti:8000 | xargs kill -9

# Kill process on port 8083 (frontend)
lsof -ti:8083 | xargs kill -9
```

### MongoDB Connection Issues
- Verify connection string in `.env`
- Check MongoDB is running (if local)
- Test connection: `mongodb+srv://...` format for Atlas

### Node Modules Issues
```bash
cd Gym-UI
rm -rf node_modules package-lock.json
npm install
```

---

## 📚 Documentation

- [Frontend README](./Gym-UI/README.md)
- [Backend README](./Gym-App-Backend/README.md)
- [API Endpoints](./Gym-App-Backend/API_ENDPOINTS_COMPLETE.md)
- [API Integration](./Gym-UI/API_INTEGRATION_COMPLETE.md)

---

## 🔐 Security Notes

⚠️ **Before Production:**
- Change `SECRET_KEY` in backend
- Set `DEBUG=false` in production
- Use environment-specific configurations
- Enable HTTPS
- Set proper CORS origins
- Use strong database credentials
- Implement rate limiting

---

## 📱 Deployment

### Recommended Stacks
- **Frontend**: Vercel, Netlify, GitHub Pages
- **Backend**: Heroku, Railway, AWS, DigitalOcean
- **Database**: MongoDB Atlas, AWS DocumentDB

### Docker Deployment
Both services include Dockerfiles for containerization:
```bash
# Build production image
docker build -t gym-app:latest .

# Push to registry
docker push your-registry/gym-app:latest
```

---

## 🤝 Contributing

1. Create a new branch: `git checkout -b feature/your-feature`
2. Make changes to frontend and/or backend
3. Test both locally
4. Commit: `git commit -m "Add feature description"`
5. Push: `git push origin feature/your-feature`
6. Create Pull Request

---

## 📞 Support

For issues or questions, check:
1. Individual README files in each folder
2. API documentation at `/docs`
3. Existing GitHub issues
4. Project documentation files

---

**Last Updated**: April 2026
**Status**: ✅ Production Ready
