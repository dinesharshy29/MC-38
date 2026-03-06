"""PathFinder One Backend - FastAPI Application Entry Point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database.config import engine, Base, SessionLocal
from database import models
from api import auth_routes, career_routes, analysis_routes, chat_routes
from services.data_loader import load_datasets
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        load_datasets(db)
    finally:
        db.close()
    yield

app = FastAPI(
    title="PathFinder One API",
    description="AI Career Intelligence Platform - India Focused",
    version="1.0.0",
    lifespan=lifespan,
)

origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(career_routes.router, prefix="/api", tags=["Careers"])
app.include_router(analysis_routes.router, prefix="/api", tags=["Analysis"])
app.include_router(chat_routes.router, prefix="/api", tags=["Chat"])

@app.get("/")
def root():
    return {"message": "PathFinder One API", "version": "1.0.0", "docs": "/docs"}
