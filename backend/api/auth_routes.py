"""Authentication API Routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from database.config import get_db
from database.models import User, UserSkill, UserInterest, UserPersonality
from auth.jwt_handler import hash_password, verify_password, create_access_token, get_current_user
from typing import List, Optional

router = APIRouter()


class SignupRequest(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: Optional[str] = None
    location: Optional[str] = "India"


class LoginRequest(BaseModel):
    username: str
    password: str


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    location: Optional[str] = None
    experience_years: Optional[int] = None
    education_level: Optional[str] = None
    current_role: Optional[str] = None
    skills: Optional[List[dict]] = None  # [{name, proficiency}]
    interests: Optional[List[str]] = None
    personality: Optional[dict] = None  # {openness, conscientiousness, ...}


class PreferencesUpdate(BaseModel):
    voice_preference: Optional[str] = None
    theme_preference: Optional[str] = None
    profile_photo: Optional[str] = None


class SocialLoginRequest(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    provider: str  # google, facebook
    profile_photo: Optional[str] = None


@router.post("/signup")
def signup(req: SignupRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    user = User(
        email=req.email, username=req.username,
        hashed_password=hash_password(req.password),
        full_name=req.full_name, location=req.location,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": user.id})
    return {"access_token": token, "token_type": "bearer", "user_id": user.id}


@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user.id})
    return {"access_token": token, "token_type": "bearer", "user_id": user.id}


@router.get("/profile")
def get_profile(user: User = Depends(get_current_user)):
    return {
        "id": user.id, "email": user.email, "username": user.username,
        "full_name": user.full_name, "location": user.location,
        "experience_years": user.experience_years,
        "education_level": user.education_level,
        "current_role": user.current_role,
        "login_provider": user.login_provider or "email",
        "profile_photo": user.profile_photo or "",
        "voice_preference": user.voice_preference or "female",
        "theme_preference": user.theme_preference or "dark",
        "created_at": str(user.created_at) if user.created_at else None,
        "skills": [{"name": s.skill_name, "proficiency": s.proficiency} for s in user.skills],
        "interests": [i.interest for i in user.interests],
        "personality": {
            "openness": user.personality.openness if user.personality else 0.5,
            "conscientiousness": user.personality.conscientiousness if user.personality else 0.5,
            "extraversion": user.personality.extraversion if user.personality else 0.5,
            "agreeableness": user.personality.agreeableness if user.personality else 0.5,
            "neuroticism": user.personality.neuroticism if user.personality else 0.5,
        }
    }


@router.put("/profile")
def update_profile(data: ProfileUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.full_name is not None: user.full_name = data.full_name
    if data.location is not None: user.location = data.location
    if data.experience_years is not None: user.experience_years = data.experience_years
    if data.education_level is not None: user.education_level = data.education_level
    if data.current_role is not None: user.current_role = data.current_role
    
    if data.skills is not None:
        db.query(UserSkill).filter(UserSkill.user_id == user.id).delete()
        for s in data.skills:
            db.add(UserSkill(user_id=user.id, skill_name=s["name"], proficiency=s.get("proficiency", 5)))
    
    if data.interests is not None:
        db.query(UserInterest).filter(UserInterest.user_id == user.id).delete()
        for i in data.interests:
            db.add(UserInterest(user_id=user.id, interest=i))
    
    if data.personality is not None:
        if user.personality:
            for k, v in data.personality.items():
                setattr(user.personality, k, v)
        else:
            db.add(UserPersonality(user_id=user.id, **data.personality))
    
    db.commit()
    return {"message": "Profile updated successfully"}


@router.put("/preferences")
def update_preferences(data: PreferencesUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.voice_preference is not None:
        user.voice_preference = data.voice_preference
    if data.theme_preference is not None:
        user.theme_preference = data.theme_preference
    if data.profile_photo is not None:
        user.profile_photo = data.profile_photo
    db.commit()
    return {"message": "Preferences updated", "voice_preference": user.voice_preference, "theme_preference": user.theme_preference}


@router.post("/social-login")
def social_login(req: SocialLoginRequest, db: Session = Depends(get_db)):
    """Handle Google/Facebook social login. Creates user if not exists."""
    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        username = req.email.split("@")[0]
        # Ensure unique username
        base = username
        counter = 1
        while db.query(User).filter(User.username == username).first():
            username = f"{base}{counter}"
            counter += 1
        user = User(
            email=req.email,
            username=username,
            hashed_password=hash_password("social-login-no-password"),
            full_name=req.full_name or username,
            login_provider=req.provider,
            profile_photo=req.profile_photo or "",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        # Update provider info
        user.login_provider = req.provider
        if req.profile_photo:
            user.profile_photo = req.profile_photo
        if req.full_name:
            user.full_name = req.full_name
        db.commit()
    token = create_access_token({"sub": user.id})
    return {"access_token": token, "token_type": "bearer", "user_id": user.id}
