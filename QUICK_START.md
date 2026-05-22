# 🏋️ Gym Management System - Quick Start Guide

Get up and running in 5 minutes!

## ⚡ Express Setup

### macOS/Linux
```bash
chmod +x setup.sh
./setup.sh
```

### Windows
```bash
setup.bat
```

---

## 🚀 Manual Setup (2 Steps)

### Step 1: Backend
```bash
cd Gym-App-Backend
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
python run_server.py
```
✅ Backend ready at **http://localhost:8000**

### Step 2: Frontend (New Terminal)
```bash
cd Gym-UI
npm install
npm run dev
```
✅ Frontend ready at **http://localhost:8080**

---

## 🎯 Access the App

| What | Where | Status |
|------|-------|--------|
| Frontend | http://localhost:8080 | ✅ Open in browser |
| Backend | http://localhost:8000 | ✅ Running |
| API Docs | http://localhost:8000/docs | 📖 Reference |

---

## 👥 Test Accounts

```
Email: member1@gym.com
Password: password123
Role: Member
```

```
Email: trainer1@gym.com
Password: password123
Role: Trainer
```

```
Email: admin@gym.com
Password: password123
Role: Admin
```

---

## 🐳 Or Use Docker (One Command!)

```bash
docker-compose up --build
```

That's it! Services run at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

---

## 📚 Need Help?

1. **Setup Issues?** → Read `INTEGRATION_SETUP.md`
2. **API Questions?** → Check `http://localhost:8000/docs`
3. **Frontend Help?** → See `Gym-UI/README.md`
4. **Backend Help?** → See `Gym-App-Backend/README.md`

---

## 🔧 Environment Config

Only needed if you want to use your own MongoDB:

1. Create `Gym-App-Backend/.env`
2. Add: `MONGODB_URL=your-connection-string`
3. Restart backend

Otherwise, Docker Compose includes MongoDB! 🎉

---

## ✅ You're Done!

Start exploring:
- Login as Member → Browse workouts
- Login as Trainer → Manage members
- Login as Admin → System settings

Questions? Check the full README or INTEGRATION_SETUP.md!
