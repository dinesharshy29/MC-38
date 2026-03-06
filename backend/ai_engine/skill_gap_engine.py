"""Skill Gap Analysis Engine — compares user skills vs career requirements."""
from typing import List, Dict
from sqlalchemy.orm import Session
from database.models import CareerSkill, EducationPath


class SkillGapEngine:
    """Analyzes missing skills, prioritizes learning, and generates roadmaps."""
    
    def analyze(self, db: Session, user_skills: Dict[str, int], career_id: int) -> Dict:
        """Compare user skills against career requirements.
        
        Returns: missing skills, priorities, courses, and learning timeline.
        """
        career_skills = db.query(CareerSkill).filter(CareerSkill.career_id == career_id).all()
        edu_path = db.query(EducationPath).filter(EducationPath.career_id == career_id).first()
        
        user_lower = {k.lower(): v for k, v in user_skills.items()}
        
        matched = []
        missing = []
        partial = []
        
        for cs in career_skills:
            name_lower = cs.skill_name.lower()
            user_prof = user_lower.get(name_lower, 0)
            required = cs.importance_weight
            
            if user_prof >= required * 0.8:
                matched.append({"skill": cs.skill_name, "proficiency": user_prof,
                    "required": required, "category": cs.category, "status": "met"})
            elif user_prof > 0:
                gap = required - user_prof
                partial.append({"skill": cs.skill_name, "proficiency": user_prof,
                    "required": required, "gap": gap, "category": cs.category,
                    "priority": self._priority(required, gap), "status": "partial",
                    "estimated_weeks": max(2, gap * 3)})
            else:
                missing.append({"skill": cs.skill_name, "required": required,
                    "category": cs.category, "priority": self._priority(required, required),
                    "status": "missing", "estimated_weeks": max(4, required * 3)})
        
        missing.sort(key=lambda x: x["priority"], reverse=True)
        partial.sort(key=lambda x: x["priority"], reverse=True)
        
        total_skills = len(career_skills)
        coverage = len(matched) / max(total_skills, 1) * 100
        
        # Build learning roadmap
        roadmap = self._build_roadmap(missing, partial)
        
        # Certifications and courses
        certs = edu_path.top_certifications.split(";") if edu_path and edu_path.top_certifications else []
        courses = edu_path.recommended_courses.split(";") if edu_path and edu_path.recommended_courses else []
        total_months = edu_path.estimated_learning_months if edu_path else self._estimate_months(missing, partial)
        
        return {
            "skill_coverage_percent": round(coverage, 1),
            "total_required_skills": total_skills,
            "matched_skills": matched,
            "partial_skills": partial,
            "missing_skills": missing,
            "recommended_certifications": certs,
            "recommended_courses": courses,
            "estimated_learning_months": total_months,
            "roadmap": roadmap,
        }
    
    @staticmethod
    def _priority(importance: int, gap: int) -> int:
        return min(10, importance + gap // 2)
    
    def _build_roadmap(self, missing: List, partial: List) -> List[Dict]:
        """Generate a phased learning roadmap."""
        phases = []
        high = [s for s in (missing + partial) if s["priority"] >= 8]
        med = [s for s in (missing + partial) if 5 <= s["priority"] < 8]
        low = [s for s in (missing + partial) if s["priority"] < 5]
        
        if high:
            phases.append({"phase": "Foundation", "level": "Beginner → Intermediate",
                "skills": [s["skill"] for s in high[:5]],
                "duration_weeks": sum(s.get("estimated_weeks", 4) for s in high[:5]),
                "priority": "Critical"})
        if med:
            phases.append({"phase": "Growth", "level": "Intermediate → Advanced",
                "skills": [s["skill"] for s in med[:5]],
                "duration_weeks": sum(s.get("estimated_weeks", 4) for s in med[:5]),
                "priority": "Important"})
        if low:
            phases.append({"phase": "Mastery", "level": "Advanced → Expert",
                "skills": [s["skill"] for s in low[:5]],
                "duration_weeks": sum(s.get("estimated_weeks", 4) for s in low[:5]),
                "priority": "Nice to have"})
        return phases
    
    @staticmethod
    def _estimate_months(missing, partial) -> int:
        weeks = sum(s.get("estimated_weeks", 4) for s in missing + partial)
        return max(1, weeks // 4)
