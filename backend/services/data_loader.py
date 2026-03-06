"""Load CSV datasets into the database on startup."""
import csv, os
from sqlalchemy.orm import Session
from database.models import CareerRole, CareerSkill, MarketTrend, PersonalityProfile, EducationPath

DATASET_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "datasets")


def load_datasets(db: Session):
    if db.query(CareerRole).first():
        return  # Already loaded
    
    _load_careers(db)
    _load_career_skills(db)
    _load_market_trends(db)
    _load_personality_profiles(db)
    _load_education_paths(db)
    db.commit()
    print("[DataLoader] All datasets loaded successfully.")


def _read_csv(filename):
    path = os.path.join(DATASET_DIR, filename)
    if not os.path.exists(path):
        print(f"[DataLoader] Warning: {filename} not found at {path}")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _load_careers(db: Session):
    rows = _read_csv("careers.csv")
    for r in rows:
        db.add(CareerRole(
            id=None,
            career_name=r["career_name"], industry=r["industry"],
            education_level=r["education_level"], remote_possible=r["remote_possible"],
            experience_level=r["experience_level"],
            avg_salary_lpa=float(r["avg_salary_lpa"]), min_salary_lpa=float(r["min_salary_lpa"]),
            max_salary_lpa=float(r["max_salary_lpa"]),
            demand_score=int(r["demand_score"]), growth_score=int(r["growth_score"]),
            automation_risk=int(r["automation_risk"]),
        ))
    db.flush()
    print(f"[DataLoader] Loaded {len(rows)} career entries")


def _load_career_skills(db: Session):
    rows = _read_csv("career_skills.csv")
    for r in rows:
        db.add(CareerSkill(
            career_id=int(r["career_id"]), skill_name=r["skill_name"],
            importance_weight=int(r["importance_weight"]), category=r["category"],
        ))
    db.flush()
    print(f"[DataLoader] Loaded {len(rows)} career skill mappings")


def _load_market_trends(db: Session):
    rows = _read_csv("market_trends_india.csv")
    for r in rows:
        db.add(MarketTrend(
            career_id=int(r["career_id"]), career_name=r["career_name"], region=r["region"],
            demand_score=int(r["demand_score"]),
            salary_low_lpa=float(r["salary_low_lpa"]), salary_high_lpa=float(r["salary_high_lpa"]),
            projected_growth_5yr=int(r["projected_growth_5yr"]),
        ))
    db.flush()
    print(f"[DataLoader] Loaded {len(rows)} market trend entries")


def _load_personality_profiles(db: Session):
    rows = _read_csv("personality_profiles.csv")
    for r in rows:
        db.add(PersonalityProfile(
            career_id=int(r["career_id"]), career_name=r["career_name"],
            openness=float(r["openness"]), conscientiousness=float(r["conscientiousness"]),
            extraversion=float(r["extraversion"]), agreeableness=float(r["agreeableness"]),
            neuroticism=float(r["neuroticism"]),
        ))
    db.flush()
    print(f"[DataLoader] Loaded {len(rows)} personality profiles")


def _load_education_paths(db: Session):
    rows = _read_csv("education_paths.csv")
    for r in rows:
        db.add(EducationPath(
            career_id=int(r["career_id"]), career_name=r["career_name"],
            degree_required=r["degree_required"],
            top_certifications=r["top_certifications"],
            recommended_courses=r["recommended_courses"],
            estimated_learning_months=int(r["estimated_learning_months"]),
        ))
    db.flush()
    print(f"[DataLoader] Loaded {len(rows)} education paths")
