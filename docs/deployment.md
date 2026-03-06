# 🚀 Deployment Guide — PathFinder One

## Free Tier Deployment Strategy

### Architecture
```
User → Vercel (Frontend) → Render (Backend API) → Supabase (PostgreSQL)
```

---

## 1. Database — Supabase (Free PostgreSQL)

1. Go to [supabase.com](https://supabase.com) and create a new project
2. Get your **Database URL** from: Settings → Database → Connection String → URI
3. It will look like: `postgresql://postgres:[PASSWORD]@db.xxxx.supabase.co:5432/postgres`

---

## 2. Backend — Render (Free)

1. Push `PathFinder-One` to a **GitHub repository**
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Configure:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port 10000`
5. Add **Environment Variables**:
   ```
   DATABASE_URL=postgresql://postgres:xxx@db.xxx.supabase.co:5432/postgres
   JWT_SECRET=your-long-random-secret
   CORS_ORIGINS=https://your-app.vercel.app
   ```
6. Deploy → You'll get a URL like `https://pathfinder-api.onrender.com`

---

## 3. Frontend — Vercel (Free)

1. Go to [vercel.com](https://vercel.com) → Import Project
2. Connect your GitHub repo
3. Configure:
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
4. Add **Environment Variable**:
   - Update `src/api.js` to use: `https://pathfinder-api.onrender.com/api`
5. Deploy → Live at `https://pathfinder-one.vercel.app`

---

## 4. Post-Deployment Checklist

- [ ] Test signup/login flow
- [ ] Verify career recommendations load
- [ ] Test skill gap analysis
- [ ] Test future simulator
- [ ] Test chatbot
- [ ] Check CORS is correctly configured
- [ ] Verify HTTPS is working

---

## Docker Deployment (Alternative)

```bash
cd docker
docker-compose up --build
```

This runs both frontend (port 80) and backend (port 8000).

---

## Environment Variables Reference

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `JWT_SECRET` | Secret key for JWT tokens | Yes |
| `CORS_ORIGINS` | Allowed frontend origins | Yes |
| `OPENAI_API_KEY` | For AI chatbot (optional) | No |
