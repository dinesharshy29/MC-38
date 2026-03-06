"""Career & Market API Routes."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database.config import get_db
from database.models import CareerRole, MarketTrend, PersonalityProfile, EducationPath, CareerSkill
from typing import Optional, List

router = APIRouter()


@router.get("/careers")
def list_careers(
    industry: Optional[str] = None,
    experience_level: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = Query(default=50, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
):
    q = db.query(CareerRole)
    if industry:
        q = q.filter(CareerRole.industry.ilike(f"%{industry}%"))
    if experience_level:
        q = q.filter(CareerRole.experience_level == experience_level)
    if search:
        q = q.filter(CareerRole.career_name.ilike(f"%{search}%"))
    total = q.count()
    careers = q.offset(offset).limit(limit).all()
    return {"total": total, "careers": [
        {"id": c.id, "career_name": c.career_name, "industry": c.industry,
         "experience_level": c.experience_level, "avg_salary_lpa": c.avg_salary_lpa,
         "demand_score": c.demand_score, "growth_score": c.growth_score,
         "automation_risk": c.automation_risk, "remote_possible": c.remote_possible,
         "education_level": c.education_level}
        for c in careers
    ]}


@router.get("/careers/{career_id}")
def get_career(career_id: int, db: Session = Depends(get_db)):
    career = db.query(CareerRole).filter(CareerRole.id == career_id).first()
    if not career:
        return {"error": "Career not found"}
    skills = db.query(CareerSkill).filter(CareerSkill.career_id == career_id).all()
    edu = db.query(EducationPath).filter(EducationPath.career_id == career_id).first()
    pers = db.query(PersonalityProfile).filter(PersonalityProfile.career_id == career_id).first()
    return {
        "id": career.id, "career_name": career.career_name, "industry": career.industry,
        "experience_level": career.experience_level, "education_level": career.education_level,
        "remote_possible": career.remote_possible,
        "salary": {"avg": career.avg_salary_lpa, "min": career.min_salary_lpa, "max": career.max_salary_lpa},
        "demand_score": career.demand_score, "growth_score": career.growth_score,
        "automation_risk": career.automation_risk,
        "required_skills": [{"name": s.skill_name, "weight": s.importance_weight, "category": s.category} for s in skills],
        "education_path": {
            "degree": edu.degree_required if edu else None,
            "certifications": edu.top_certifications.split(";") if edu else [],
            "courses": edu.recommended_courses.split(";") if edu else [],
            "learning_months": edu.estimated_learning_months if edu else None,
        },
        "personality_fit": {
            "openness": pers.openness, "conscientiousness": pers.conscientiousness,
            "extraversion": pers.extraversion, "agreeableness": pers.agreeableness,
            "neuroticism": pers.neuroticism,
        } if pers else None,
    }


@router.get("/salary-prediction/{career_name}")
def salary_prediction(career_name: str, db: Session = Depends(get_db)):
    careers = db.query(CareerRole).filter(CareerRole.career_name == career_name).all()
    if not careers:
        return {"error": "Career not found"}
    result = {}
    for c in careers:
        result[c.experience_level] = {
            "avg_lpa": c.avg_salary_lpa, "min_lpa": c.min_salary_lpa, "max_lpa": c.max_salary_lpa
        }
    return {"career": career_name, "salary_bands": result}


@router.get("/market-trends")
def market_trends(
    region: str = "India",
    limit: int = 20,
    db: Session = Depends(get_db),
):
    trends = db.query(MarketTrend).filter(
        MarketTrend.region == region
    ).order_by(MarketTrend.demand_score.desc()).limit(limit).all()
    return {"region": region, "trends": [
        {"career_id": t.career_id, "career_name": t.career_name,
         "demand_score": t.demand_score, "projected_growth_5yr": t.projected_growth_5yr,
         "salary_range": {"low": t.salary_low_lpa, "high": t.salary_high_lpa}}
        for t in trends
    ]}


@router.get("/industries")
def list_industries(db: Session = Depends(get_db)):
    industries = db.query(CareerRole.industry, func.count(CareerRole.id)).group_by(
        CareerRole.industry).all()
    return {"industries": [{"name": i[0], "career_count": i[1]} for i in industries]}


@router.get("/career-comparison")
def compare_careers(
    career1: str = Query(...), career2: str = Query(...),
    db: Session = Depends(get_db),
):
    c1 = db.query(CareerRole).filter(CareerRole.career_name == career1, CareerRole.experience_level == "Mid").first()
    c2 = db.query(CareerRole).filter(CareerRole.career_name == career2, CareerRole.experience_level == "Mid").first()
    if not c1 or not c2:
        return {"error": "One or both careers not found"}
    def _to_dict(c):
        return {"name": c.career_name, "industry": c.industry,
            "avg_salary_lpa": c.avg_salary_lpa, "demand_score": c.demand_score,
            "growth_score": c.growth_score, "automation_risk": c.automation_risk,
            "remote": c.remote_possible, "education": c.education_level}
    return {"career_1": _to_dict(c1), "career_2": _to_dict(c2)}
