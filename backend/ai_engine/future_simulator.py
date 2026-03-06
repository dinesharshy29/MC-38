"""Future Self Simulator — 5-year career projection engine."""
import math
from typing import Dict, List
from sqlalchemy.orm import Session
from database.models import CareerRole, MarketTrend


class FutureSimulator:
    """Simulates career trajectories, income projections, and switch risk analysis."""
    
    def simulate_career_switch(
        self, db: Session,
        current_career_name: str, target_career_name: str,
        current_salary_lpa: float, experience_years: int,
        user_skills: List[str],
    ) -> Dict:
        """Simulate a career switch with 5-year projections."""
        current = self._get_career_data(db, current_career_name)
        target = self._get_career_data(db, target_career_name)
        
        if not current or not target:
            return {"error": "Career not found in database"}
        
        # 5-year income projection for both paths
        current_projection = self._project_income(current_salary_lpa, current, 5)
        
        # Target starts lower due to switch, compensated by growth
        switch_salary_hit = 0.85  # 15% initial salary cut on average
        target_start = current_salary_lpa * switch_salary_hit
        target_projection = self._project_income(target_start, target, 5)
        
        # Skill transition difficulty
        target_skills = [s.skill_name.lower() for s in (target.get("skills") or [])]
        user_skills_lower = [s.lower() for s in user_skills]
        overlap = len(set(user_skills_lower) & set(target_skills))
        total_needed = max(len(target_skills), 1)
        skill_transition_score = round((1 - overlap / total_needed) * 100, 1)
        
        # Risk score (composite)
        demand_diff = (target.get("demand", 50) - current.get("demand", 50))
        growth_diff = (target.get("growth", 50) - current.get("growth", 50))
        auto_risk_change = target.get("auto_risk", 50) - current.get("auto_risk", 50)
        
        risk_score = max(0, min(100, round(
            50 - demand_diff * 0.3 - growth_diff * 0.3 + auto_risk_change * 0.2 + skill_transition_score * 0.2
        )))
        
        # Career stability score
        stability = max(0, min(100, round(
            target.get("demand", 50) * 0.4 +
            target.get("growth", 50) * 0.3 +
            (100 - target.get("auto_risk", 50)) * 0.3
        )))
        
        # Work-life balance estimate
        wlb = self._estimate_wlb(target.get("industry", ""))
        
        return {
            "current_career": current_career_name,
            "target_career": target_career_name,
            "current_salary_lpa": current_salary_lpa,
            "estimated_target_starting_salary_lpa": round(target_start, 1),
            "five_year_projection": {
                "current_path": current_projection,
                "target_path": target_projection,
            },
            "year_5_salary_current": current_projection[-1],
            "year_5_salary_target": target_projection[-1],
            "salary_advantage_year_5": round(target_projection[-1] - current_projection[-1], 1),
            "switching_risk_score": risk_score,
            "career_stability_score": stability,
            "skill_transition_difficulty": skill_transition_score,
            "automation_risk_change": auto_risk_change,
            "demand_comparison": {
                "current": current.get("demand", 50),
                "target": target.get("demand", 50),
            },
            "work_life_balance": wlb,
            "recommendation": self._make_recommendation(risk_score, target_projection[-1], current_projection[-1]),
        }
    
    def _get_career_data(self, db: Session, career_name: str) -> Dict:
        career = db.query(CareerRole).filter(
            CareerRole.career_name == career_name,
            CareerRole.experience_level == "Mid"
        ).first()
        if not career:
            career = db.query(CareerRole).filter(CareerRole.career_name == career_name).first()
        if not career:
            return {}
        from database.models import CareerSkill
        skills = db.query(CareerSkill).filter(CareerSkill.career_id == career.id).all()
        return {
            "id": career.id, "name": career.career_name, "industry": career.industry,
            "demand": career.demand_score, "growth": career.growth_score,
            "auto_risk": career.automation_risk,
            "avg_salary": career.avg_salary_lpa, "skills": skills,
        }
    
    @staticmethod
    def _project_income(start_salary: float, career_data: Dict, years: int) -> List[float]:
        growth_rate = (career_data.get("growth", 50) / 100) * 0.15 + 0.05
        projections = []
        salary = start_salary
        for y in range(1, years + 1):
            annual_raise = growth_rate * (1 + 0.02 * y)
            salary *= (1 + annual_raise)
            projections.append(round(salary, 1))
        return projections
    
    @staticmethod
    def _estimate_wlb(industry: str) -> Dict:
        scores = {
            "Technology": 7, "Healthcare": 5, "Finance": 4, "Creative": 8,
            "Business": 6, "Engineering": 6, "Marketing": 7, "Education": 8,
        }
        base = 6
        for key, val in scores.items():
            if key.lower() in industry.lower():
                base = val
                break
        return {"score": base, "out_of": 10, "label": "Good" if base >= 7 else "Moderate" if base >= 5 else "Challenging"}
    
    @staticmethod
    def _make_recommendation(risk: int, target_5yr: float, current_5yr: float) -> str:
        if risk < 30 and target_5yr > current_5yr:
            return "Strongly Recommended — Low risk with higher earning potential."
        elif risk < 50 and target_5yr > current_5yr * 0.9:
            return "Recommended — Moderate risk with competitive earning potential."
        elif risk < 70:
            return "Consider Carefully — Some risk involved, but growth opportunity exists."
        else:
            return "High Risk — Significant skill gap and market uncertainty. Plan extensively before switching."
