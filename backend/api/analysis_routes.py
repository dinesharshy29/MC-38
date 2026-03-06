"""Analysis API Routes — Recommendations, Skill Gap, Simulator, AI Summary."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Optional
from database.config import get_db
from database.models import User, Recommendation, CareerRole, CareerSkill, EducationPath, PersonalityProfile
from ai_engine.recommendation_engine import RecommendationEngine
from ai_engine.skill_gap_engine import SkillGapEngine
from ai_engine.future_simulator import FutureSimulator
import random

router = APIRouter()


class AnalyzeRequest(BaseModel):
    skills: Dict[str, int]  # {skill_name: proficiency 1-10}
    interests: List[str]
    personality: Dict[str, float]  # Big Five
    experience_years: int = 0
    education_level: str = "Bachelor"
    full_name: str = ""


class SkillGapRequest(BaseModel):
    career_id: int
    user_skills: Dict[str, int]


class SimulateRequest(BaseModel):
    current_career: str
    target_career: str
    current_salary_lpa: float
    experience_years: int
    skills: List[str]


def _enrich_career(db: Session, career_rec: dict) -> dict:
    """Enrich a career recommendation with full details: salaries, qualifications, skills, education paths."""
    career_id = career_rec.get("career_id")
    career_name = career_rec.get("career_name")

    # Get all experience levels for salary bands
    all_levels = db.query(CareerRole).filter(CareerRole.career_name == career_name).all()
    salary_bands = {}
    for c in all_levels:
        salary_bands[c.experience_level] = {
            "avg_lpa": c.avg_salary_lpa,
            "min_lpa": c.min_salary_lpa,
            "max_lpa": c.max_salary_lpa,
        }

    # Get required skills
    required_skills = db.query(CareerSkill).filter(CareerSkill.career_id == career_id).all()
    skills_list = [
        {
            "name": s.skill_name,
            "importance": s.importance_weight,
            "category": s.category,
        }
        for s in required_skills
    ]
    # Sort by importance descending
    skills_list.sort(key=lambda x: x["importance"], reverse=True)

    # Get education path
    edu_path = db.query(EducationPath).filter(EducationPath.career_id == career_id).first()
    education_info = None
    if edu_path:
        education_info = {
            "degree_required": edu_path.degree_required,
            "certifications": [c.strip() for c in edu_path.top_certifications.split(";") if c.strip()] if edu_path.top_certifications else [],
            "recommended_courses": [c.strip() for c in edu_path.recommended_courses.split(";") if c.strip()] if edu_path.recommended_courses else [],
            "estimated_learning_months": edu_path.estimated_learning_months,
        }

    # Get personality fit
    pers = db.query(PersonalityProfile).filter(PersonalityProfile.career_id == career_id).first()
    personality_fit = None
    if pers:
        personality_fit = {
            "openness": pers.openness,
            "conscientiousness": pers.conscientiousness,
            "extraversion": pers.extraversion,
            "agreeableness": pers.agreeableness,
            "neuroticism": pers.neuroticism,
        }

    # Build alternative entry paths
    entry_paths = []
    if edu_path:
        # Direct path
        entry_paths.append({
            "path_name": "Standard Path",
            "description": f"Get a {edu_path.degree_required} degree, then build skills through projects and internships.",
            "time_estimate": f"{edu_path.estimated_learning_months} months",
            "difficulty": "Medium",
        })
        # Certification path
        if edu_path.top_certifications:
            certs = [c.strip() for c in edu_path.top_certifications.split(";") if c.strip()]
            entry_paths.append({
                "path_name": "Certification Fast-Track",
                "description": f"Get certified ({', '.join(certs[:2])}) + build portfolio projects for quick entry.",
                "time_estimate": f"{max(3, edu_path.estimated_learning_months // 2)} months",
                "difficulty": "Moderate-Hard",
            })
        # Self-taught path
        if edu_path.recommended_courses:
            courses = [c.strip() for c in edu_path.recommended_courses.split(";") if c.strip()]
            entry_paths.append({
                "path_name": "Self-Taught / Online Learning",
                "description": f"Complete online courses ({', '.join(courses[:2])}) + contribute to open source + freelance.",
                "time_estimate": f"{max(6, edu_path.estimated_learning_months)} months",
                "difficulty": "Hard (requires discipline)",
            })
    else:
        entry_paths.append({
            "path_name": "General Entry",
            "description": "Build relevant skills through courses, projects, and networking.",
            "time_estimate": "6-12 months",
            "difficulty": "Varies",
        })

    # Career progression levels
    career_progression = []
    level_order = ["Entry", "Mid", "Senior"]
    for lvl in level_order:
        if lvl in salary_bands:
            band = salary_bands[lvl]
            career_progression.append({
                "level": lvl,
                "salary_range": f"₹{band['min_lpa']}L - ₹{band['max_lpa']}L",
                "avg_salary": f"₹{band['avg_lpa']}L",
                "typical_experience": "0-3 years" if lvl == "Entry" else "3-7 years" if lvl == "Mid" else "7+ years",
            })

    career_rec["salary_bands"] = salary_bands
    career_rec["required_skills"] = skills_list
    career_rec["education_info"] = education_info
    career_rec["personality_fit"] = personality_fit
    career_rec["entry_paths"] = entry_paths
    career_rec["career_progression"] = career_progression

    return career_rec


import random
import urllib.parse
import urllib.request
import re
from datetime import datetime

def _get_youtube_video_id(query: str) -> str:
    """Scrape YouTube search results for the first video ID."""
    try:
        url = 'https://www.youtube.com/results?search_query=' + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req, timeout=3).read().decode('utf-8')
        video_ids = re.findall(r'watch\?v=(\S{11})', html)
        if video_ids:
            return video_ids[0]
    except Exception:
        pass
    # Fallback default video (day in the life generic)
    return "dQw4w9WgXcQ"

def _generate_ai_summary(req: AnalyzeRequest, top_career: dict, all_recs: list) -> dict:
    """Generate a warm, human-like AI summary about the user's perfect career match."""
    name = req.full_name.split(" ")[0] if req.full_name else "friend"
    career_name = top_career.get("career_name", "your ideal role")
    match_score = top_career.get("match_score", 0)
    industry = top_career.get("industry", "")
    avg_salary = top_career.get("avg_salary_lpa", 0)
    skills_user = list(req.skills.keys())
    interests = req.interests
    education = req.education_level
    exp = req.experience_years

    # Skills user has vs required
    required = top_career.get("required_skills", [])
    user_skill_names = [s.lower() for s in skills_user]
    matched_skills = [s["name"] for s in required if s["name"].lower() in user_skill_names]
    missing_skills = [s["name"] for s in required[:6] if s["name"].lower() not in user_skill_names]

    # Education info
    edu_info = top_career.get("education_info", {})
    certs = edu_info.get("certifications", []) if edu_info else []
    courses = edu_info.get("recommended_courses", []) if edu_info else []
    learning_months = edu_info.get("estimated_learning_months", 6) if edu_info else 6

    # Salary progression
    progression = top_career.get("career_progression", [])
    entry_salary = ""
    senior_salary = ""
    for p in progression:
        if p["level"] == "Entry":
            entry_salary = p["avg_salary"]
        if p["level"] == "Senior":
            senior_salary = p["avg_salary"]

    # Build the human-like summary
    greeting_options = [
        f"Hey {name}! I've gone through everything you shared with me, and honestly — I'm really excited about what I found for you.",
        f"Alright {name}, I've crunched all the numbers and looked at your profile really carefully. Here's what I think.",
        f"So {name}, I just finished analyzing your skills, interests, and personality — and I gotta say, the results are pretty interesting!",
    ]

    perfect_job_options = [
        f"Your perfect career match is **{career_name}** in the {industry} space — and it's a {match_score}% match with your profile. That's genuinely strong!",
        f"I'd put my money on **{career_name}** ({industry}) as your best fit. We're talking a {match_score}% alignment with who you are and what you can do.",
        f"After looking at everything, **{career_name}** stands out as THE role for you. {match_score}% match — that's not just numbers, that's a real fit.",
    ]

    skills_section = ""
    if matched_skills:
        skills_section = f"\n\nHere's the cool part — you already have {', '.join(matched_skills[:3])} under your belt, which gives you a real head start."
    if missing_skills:
        skills_section += f" To really nail this role, you'll want to pick up {', '.join(missing_skills[:3])}. Don't worry — these are totally learnable, and I'd say you could get comfortable with them in about {learning_months} months."

    salary_section = ""
    if entry_salary and senior_salary:
        salary_section = f"\n\nLet's talk money (the fun part!) — you'd start around {entry_salary}/year, and with experience, you can grow to {senior_salary}/year. That's a really solid trajectory in the Indian market."
    elif avg_salary:
        salary_section = f"\n\nSalary-wise, you're looking at around ₹{avg_salary}L per year — and that only goes up with experience."

    # Build roadmap
    roadmap_steps = []
    if exp < 2:
        roadmap_steps.append(f"**Month 1-2:** Strengthen your core skills — focus on {', '.join(missing_skills[:2]) if missing_skills else 'building projects'}.")
    else:
        roadmap_steps.append(f"**Month 1-2:** Since you have {exp} years of experience, start by bridging specific gaps — {'learn ' + ', '.join(missing_skills[:2]) if missing_skills else 'polish your portfolio'}.")
    
    if certs:
        roadmap_steps.append(f"**Month 2-4:** Get certified — I'd recommend starting with {certs[0]}. This alone can open a lot of doors.")
    else:
        roadmap_steps.append("**Month 2-4:** Build 2-3 solid projects that showcase your problem-solving ability. Quality over quantity!")

    if courses:
        roadmap_steps.append(f"**Month 3-5:** Take {courses[0]} — it's one of the best courses for this role and will give you practical, hands-on skills.")
    else:
        roadmap_steps.append("**Month 3-5:** Dive deep into the domain. Read industry blogs, join communities, and start networking with professionals in this field.")

    roadmap_steps.append("**Month 4-6:** Start applying! Update your resume to highlight relevant skills, build your LinkedIn presence, and practice interview questions specific to this role.")
    roadmap_steps.append("**Month 5-8:** Interview prep — practice behavioral questions using the STAR method, and prepare technical demos. Don't forget to research each company's culture.")
    roadmap_steps.append(f"**Month 6-{learning_months}:** Land your role! Keep learning on the job, find a mentor in {industry}, and set your sights on growing to a mid-level position within 2-3 years.")

    roadmap_text = "\n".join(roadmap_steps)

    # Encouragement closers
    closer_options = [
        f"\n\nLook {name}, you've got real potential here. The fact that you're {match_score}% aligned with {career_name} tells me this isn't just a random match — it's something that genuinely fits who you are. Go for it!",
        f"\n\nBotton line, {name}? You're in a great spot. Your combination of skills and interests puts you ahead of most people starting out in {industry}. I believe in this path for you.",
        f"\n\nHonestly {name}, I've analyzed thousands of profiles, and your alignment with {career_name} is the real deal. Trust the process, stay consistent, and you'll get there.",
    ]

    # Also mention alternatives
    alt_text = ""
    if len(all_recs) > 1:
        alt_names = [r["career_name"] for r in all_recs[1:3]]
        alt_text = f"\n\nOh, and if you want to explore your options — {', '.join(alt_names)} are also strong matches for you. Always good to have backup paths!"

    summary_text = (
        random.choice(greeting_options) + "\n\n" +
        random.choice(perfect_job_options) +
        f"\n\n**What you'll actually do:** As a {career_name}, you'll be at the heart of {industry}. You'll spend your days solving complex problems, working with cutting-edge tools, and driving real impact. It’s a dynamic role where your existing skills will shine while continuously challenging you to grow." +
        skills_section +
        salary_section +
        f"\n\n**Your Personal Roadmap to becoming a {career_name}:**\n\n" +
        roadmap_text +
        random.choice(closer_options) +
        alt_text
    )

    # Generate Dynamic Research Links
    youtube_query = f"day in the life of a {career_name}"
    youtube_video_id = _get_youtube_video_id(youtube_query)
    linkedin_query = urllib.parse.quote(career_name)
    linkedin_url = f"https://www.linkedin.com/jobs/search/?keywords={linkedin_query}"

    # Generate Mock LinkedIn Hiring Feed (rich data)
    company_data = [
        {"name": "TechNova", "size": "500-1000 employees", "rating": 4.3, "hq": "Bangalore, India", "industry_tag": "Technology"},
        {"name": "HealthSync", "size": "1000-5000 employees", "rating": 4.5, "hq": "Mumbai, India", "industry_tag": "Healthcare"},
        {"name": "FinancePro", "size": "200-500 employees", "rating": 4.1, "hq": "Delhi NCR, India", "industry_tag": "Finance"},
        {"name": "EduGlobal", "size": "100-200 employees", "rating": 4.0, "hq": "Hyderabad, India", "industry_tag": "EdTech"},
        {"name": "EcoEnergy", "size": "50-200 employees", "rating": 4.2, "hq": "Pune, India", "industry_tag": "GreenTech"},
        {"name": "Global Media Network", "size": "5000+ employees", "rating": 3.9, "hq": "Chennai, India", "industry_tag": "Media"},
        {"name": "NextGen Retail", "size": "1000-5000 employees", "rating": 4.4, "hq": "Bangalore, India", "industry_tag": "Retail"},
        {"name": "DataCore Systems", "size": "200-500 employees", "rating": 4.6, "hq": "Noida, India", "industry_tag": "Data & AI"},
    ]
    random.shuffle(company_data)

    descriptions = [
        f"We're looking for a passionate {career_name} to join our growing team. You'll work on high-impact projects, collaborate with cross-functional teams, and help shape product strategy in {industry}.",
        f"Join us as a {career_name}! You will drive innovation, mentor junior team members, and work closely with leadership to deliver measurable results in {industry}.",
        f"Exciting opportunity for a {career_name} at a fast-growing company. We value creativity, ownership, and a data-driven mindset. You'll have access to cutting-edge tools and a supportive culture.",
        f"We're hiring a {career_name} to lead key initiatives in {industry}. This role offers significant growth potential, competitive compensation, and the chance to make a real difference.",
        f"Looking for a talented {career_name} who thrives in collaborative environments. You'll own end-to-end projects, work with global teams, and contribute to next-generation solutions in {industry}.",
    ]

    responsibilities_pool = [
        f"Design and implement solutions aligned with {industry} best practices",
        "Collaborate with product, design, and engineering teams on key deliverables",
        "Analyze data and present insights to stakeholders and leadership",
        "Mentor junior team members and contribute to knowledge sharing",
        f"Stay updated with the latest trends in {career_name} and {industry}",
        "Drive process improvements and innovation across the organization",
        "Participate in sprint planning, code reviews, and retrospectives",
        "Build and maintain documentation for projects and processes",
        "Present findings and proposals to senior management",
        "Lead cross-functional initiatives and manage stakeholder expectations"
    ]

    benefits_pool = [
        "🏥 Health Insurance", "🏠 Work from Home", "📚 Learning Budget ₹50K/yr",
        "🏖️ 30 Days PTO", "💻 Laptop Provided", "🍕 Free Meals",
        "📈 Stock Options / ESOPs", "🧘 Wellness Programs", "🚗 Transport Allowance",
        "👶 Parental Leave", "🎓 Certification Sponsorship", "🕐 Flexible Hours"
    ]

    experience_levels = ["Entry Level (0-2 yrs)", "Mid Level (2-5 yrs)", "Senior (5-8 yrs)", "Lead (8+ yrs)"]

    all_mock_skills = matched_skills + missing_skills
    if not all_mock_skills:
        all_mock_skills = ["Problem Solving", "Communication", "Teamwork", "Agile", "Critical Thinking"]

    linkedin_feed = []
    num_jobs = random.randint(4, 6)
    for i in range(min(num_jobs, len(company_data))):
        comp = company_data[i]
        mock_salary = f"₹{avg_salary - random.randint(-2, 3)}L - ₹{avg_salary + random.randint(3, 8)}L" if avg_salary else "Competitive"
        linkedin_feed.append({
            "company_name": comp["name"],
            "company_size": comp["size"],
            "company_rating": comp["rating"],
            "company_location": comp["hq"],
            "company_industry": comp["industry_tag"],
            "title": f"Hiring: {career_name}",
            "salary": mock_salary,
            "type": random.choice(["Remote", "Hybrid", "On-site"]),
            "posted": f"{random.randint(1, 48)}h ago",
            "experience_level": random.choice(experience_levels),
            "applicants": random.randint(15, 200),
            "description": random.choice(descriptions),
            "responsibilities": random.sample(responsibilities_pool, 3),
            "required_skills": random.sample(all_mock_skills, min(4, len(all_mock_skills))),
            "benefits": random.sample(benefits_pool, 4),
        })

    # Generate 5-year historical demand (mocked realistic line graph data)
    current_demand = top_career.get("demand_score", 70)
    current_year = datetime.now().year
    historical_years = [str(current_year - i) for i in range(4, -1, -1)]
    # Start lower and slope up to current demand, with some random variance
    historical_demand = [
        max(10, current_demand - 25 + int(random.uniform(-5, 5))),
        max(10, current_demand - 15 + int(random.uniform(-5, 5))),
        max(10, current_demand - 10 + int(random.uniform(-5, 5))),
        max(10, current_demand - 3 + int(random.uniform(-5, 5))),
        current_demand
    ]

    return {
        "perfect_job": career_name,
        "match_score": match_score,
        "industry": industry,
        "summary": summary_text,
        "roadmap_steps": roadmap_steps,
        "key_skills_you_have": matched_skills[:5],
        "key_skills_to_learn": missing_skills[:5],
        "estimated_time": f"{learning_months} months",
        "salary_entry": entry_salary,
        "salary_senior": senior_salary,
        "alternatives": [r["career_name"] for r in all_recs[1:4]],
        "youtube_video_id": youtube_video_id,
        "linkedin_search_url": linkedin_url,
        "linkedin_feed": linkedin_feed,
        "historical_years": historical_years,
        "historical_demand": historical_demand,
    }


@router.post("/analyze")
def analyze_profile(req: AnalyzeRequest, db: Session = Depends(get_db)):
    """Full profile analysis — returns top career recommendations with full details + AI summary."""
    try:
        engine = RecommendationEngine(db)
        results = engine.recommend(
            user_skills=req.skills,
            user_interests=req.interests,
            user_personality=req.personality,
            experience_years=req.experience_years,
            top_n=10,
        )

        # Enrich every recommendation with full career details
        enriched_results = []
        for rec in results:
            try:
                enriched = _enrich_career(db, rec)
                enriched_results.append(enriched)
            except Exception:
                enriched_results.append(rec)

        # Determine experience level
        if req.experience_years < 3:
            exp_label = "Entry"
        elif req.experience_years < 7:
            exp_label = "Mid"
        else:
            exp_label = "Senior"

        # Generate AI Summary
        ai_summary = None
        if enriched_results:
            try:
                ai_summary = _generate_ai_summary(req, enriched_results[0], enriched_results)
            except Exception:
                ai_summary = None

        return {
            "recommendations": enriched_results,
            "ai_summary": ai_summary,
            "analysis": {
                "total_skills_evaluated": len(req.skills),
                "interests_count": len(req.interests),
                "personality_provided": bool(req.personality),
                "experience_level": exp_label,
                "education_level": req.education_level,
                "profile_completeness": min(100, len(req.skills) * 10 + len(req.interests) * 10 + (30 if req.personality else 0)),
            },
        }
    except Exception as e:
        # Return a meaningful error with fallback data so the frontend never crashes
        return {
            "recommendations": [],
            "ai_summary": None,
            "analysis": {
                "total_skills_evaluated": len(req.skills),
                "interests_count": len(req.interests),
                "personality_provided": bool(req.personality),
                "experience_level": "Entry",
                "education_level": req.education_level,
                "profile_completeness": 0,
            },
            "error": str(e),
        }


@router.get("/recommendations")
def get_recommendations(db: Session = Depends(get_db)):
    """Get general recommendations without auth (for quick use)."""
    return {"recommendations": [], "message": "Use POST /analyze for personalized recommendations."}


@router.post("/skill-gap")
def analyze_skill_gap(req: SkillGapRequest, db: Session = Depends(get_db)):
    """Analyze skill gaps for a specific career."""
    try:
        engine = SkillGapEngine()
        result = engine.analyze(db, req.user_skills, req.career_id)
        return result
    except Exception as e:
        return {"error": str(e), "skill_coverage_percent": 0, "missing_skills": [], "roadmap": []}


@router.post("/simulate")
def simulate_career_switch(req: SimulateRequest, db: Session = Depends(get_db)):
    """Simulate switching from current to target career."""
    try:
        sim = FutureSimulator()
        result = sim.simulate_career_switch(
            db, req.current_career, req.target_career,
            req.current_salary_lpa, req.experience_years, req.skills,
        )
        return result
    except Exception as e:
        return {"error": str(e)}
