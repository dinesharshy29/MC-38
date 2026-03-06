# 🚀 PathFinder One — AI Career Intelligence Platform

> **AI-powered career navigation for the Indian market.** Discover your ideal career path with machine learning, personality analysis, and real-time market intelligence.

![PathFinder One](docs/banner.png)

## ✨ Features

- 🎯 **AI Career Recommendations** — ML-powered career matching using cosine similarity and weighted scoring
- 📊 **Skill Gap Analysis** — Identifies missing skills with learning roadmap and timeline
- 🇮🇳 **Indian Market Focus** — Realistic salary bands (LPA) and demand scores for 500+ careers
- 🧬 **Personality-Career DNA Match** — Big Five personality alignment scoring
- 🔮 **Future Self Simulator** — 5-year career projection with income, risk, and stability analysis
- 🤖 **AI Mentor Chatbot** — Context-aware career guidance powered by LLM
- 📈 **Data Visualization** — Radar charts, salary graphs, demand trends, and risk gauges
- 🔐 **Secure Authentication** — JWT tokens with bcrypt password hashing

## 🏗 Architecture

```
PathFinder-One/
├── frontend/          # Vite + React SPA with modern UI
├── backend/           # FastAPI REST API server
│   ├── api/           # Route handlers
│   ├── services/      # Business logic
│   ├── ai_engine/     # ML recommendation engine
│   ├── auth/          # JWT authentication
│   ├── database/      # SQLAlchemy models & DB config
│   └── utils/         # Shared utilities
├── datasets/          # 500+ career database (CSV)
├── ai_models/         # Trained model artifacts
├── docker/            # Docker configuration
├── docs/              # Documentation
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL (optional, SQLite by default)

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

```env
DATABASE_URL=sqlite:///./pathfinder.db
JWT_SECRET=your-secret-key
OPENAI_API_KEY=your-openai-key (optional)
```

## 📊 API Documentation

Once running, visit: `http://localhost:8000/docs` for Swagger UI.

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Register new user |
| POST | `/api/auth/login` | Authenticate user |
| GET | `/api/profile` | Get user profile |
| POST | `/api/analyze` | Analyze user profile |
| GET | `/api/recommendations` | Get career recommendations |
| POST | `/api/skill-gap` | Analyze skill gaps |
| GET | `/api/salary-prediction/{career_id}` | Get salary predictions |
| GET | `/api/market-trends` | Get market trend data |
| POST | `/api/simulate` | Simulate career switch |
| POST | `/api/chat` | AI mentor chat |

## 🇮🇳 Indian Market Data

- **500+ careers** across 50 industry clusters
- **Salary bands** in LPA (Entry / Mid / Senior)
- **Demand & growth scores** based on 2025-2026 trends
- **Automation risk** assessment for each career

## 🚀 Deployment

### Free Tier Deployment
- **Frontend** → Vercel
- **Backend** → Render
- **Database** → Supabase (PostgreSQL)

See `docs/deployment.md` for detailed instructions.

## 📄 License

MIT License — Build something amazing! 🚀
