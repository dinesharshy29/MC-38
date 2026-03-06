"""AI Career Recommendation Engine using cosine similarity and weighted scoring."""
import numpy as np
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session
from database.models import CareerRole, CareerSkill, PersonalityProfile, UserPersonality


class RecommendationEngine:
    """ML-powered career recommendation using vector similarity and multi-factor scoring."""
    
    # Weights for final score composition (Strict Alignment)
    SKILL_WEIGHT = 0.50
    PERSONALITY_WEIGHT = 0.10
    DEMAND_WEIGHT = 0.10
    GROWTH_WEIGHT = 0.05
    AUTOMATION_PENALTY_WEIGHT = 0.05
    INTEREST_WEIGHT = 0.20
    
    def __init__(self, db: Session):
        self.db = db
        self._skill_universe: List[str] = []
        self._career_vectors: Dict[int, np.ndarray] = {}
        self._build_skill_universe()
    
    def _build_skill_universe(self):
        """Build the universal skill vocabulary from all career skills."""
        skills = self.db.query(CareerSkill.skill_name).distinct().all()
        self._skill_universe = sorted(set(s[0].lower() for s in skills))
    
    def _vectorize_skills(self, skills: Dict[str, int]) -> np.ndarray:
        """Convert a skill dict {name: proficiency} into a normalized vector."""
        vec = np.zeros(len(self._skill_universe))
        skill_lower = {k.lower(): v for k, v in skills.items()}
        for i, skill_name in enumerate(self._skill_universe):
            if skill_name in skill_lower:
                vec[i] = skill_lower[skill_name] / 10.0
        return vec
    
    def _get_career_skill_vector(self, career_id: int) -> np.ndarray:
        """Get or compute the skill vector for a career."""
        if career_id in self._career_vectors:
            return self._career_vectors[career_id]
        career_skills = self.db.query(CareerSkill).filter(CareerSkill.career_id == career_id).all()
        skills = {cs.skill_name: cs.importance_weight for cs in career_skills}
        vec = self._vectorize_skills(skills)
        self._career_vectors[career_id] = vec
        return vec
    
    @staticmethod
    def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
        """Compute cosine similarity between two vectors."""
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))
    
    def _personality_match(self, user_personality: Dict[str, float], career_id: int) -> float:
        """Calculate Big Five personality alignment score."""
        profile = self.db.query(PersonalityProfile).filter(
            PersonalityProfile.career_id == career_id).first()
        if not profile or not user_personality:
            return 0.5
        user_vec = np.array([
            user_personality.get("openness", 0.5),
            user_personality.get("conscientiousness", 0.5),
            user_personality.get("extraversion", 0.5),
            user_personality.get("agreeableness", 0.5),
            user_personality.get("neuroticism", 0.5),
        ])
        career_vec = np.array([
            profile.openness, profile.conscientiousness,
            profile.extraversion, profile.agreeableness, profile.neuroticism
        ])
        return self.cosine_similarity(user_vec, career_vec)
    
    def _interest_match(self, user_interests: List[str], career: CareerRole) -> float:
        """Calculate interest alignment using keyword overlap to catch broader categories."""
        if not user_interests:
            return 0.5
        score = 0.0
        career_text = f"{career.career_name} {career.industry}".lower()
        
        # Split career text into tokens to match against parts of user interests
        career_tokens = set(career_text.split())
        
        for interest in user_interests:
            interest_lower = interest.lower()
            # Direct match
            if interest_lower in career_text:
                score += 1.0
            else:
                # Token match (e.g. user selects "AI & ML", career is "Machine Learning Engineer")
                interest_tokens = set(interest_lower.replace("&", "").split())
                if any(len(tok) > 2 and tok in career_text for tok in interest_tokens):
                    score += 0.5

        return min(score / max(len(user_interests), 1), 1.0)
    
    def recommend(
        self,
        user_skills: Dict[str, int],
        user_interests: List[str],
        user_personality: Dict[str, float],
        experience_years: int = 0,
        top_n: int = 10,
    ) -> List[Dict]:
        """Generate career recommendations using multi-factor weighted scoring.
        
        Algorithm:
        1. Vectorize user skills against universal skill vocabulary
        2. For each career: compute cosine similarity of skill vectors
        3. Compute personality alignment (Big Five cosine similarity)
        4. Apply demand boost, growth multiplier, automation penalty
        5. Combine with configurable weights
        6. Rank and return top N careers with explanations
        """
        user_vec = self._vectorize_skills(user_skills)
        
        # Determine experience level filter
        if experience_years < 3:
            exp_level = "Entry"
        elif experience_years < 7:
            exp_level = "Mid"
        else:
            exp_level = "Senior"
        
        # Get careers matching experience level
        careers = self.db.query(CareerRole).filter(
            CareerRole.experience_level == exp_level
        ).all()
        
        results = []
        seen_names = set()
        
        for career in careers:
            if career.career_name in seen_names:
                continue
            seen_names.add(career.career_name)
            
            # 1. Skill similarity (cosine)
            career_vec = self._get_career_skill_vector(career.id)
            skill_sim = self.cosine_similarity(user_vec, career_vec)
            
            # 2. Personality match
            pers_match = self._personality_match(user_personality, career.id)
            
            # 3. Interest match
            int_match = self._interest_match(user_interests, career)
            
            # 4. Market factors (normalized to 0-1)
            demand_norm = (career.demand_score or 50) / 100.0
            growth_norm = (career.growth_score or 50) / 100.0
            auto_penalty = (career.automation_risk or 50) / 100.0
            
            # 5. Weighted final score
            final_score = (
                self.SKILL_WEIGHT * skill_sim +
                self.PERSONALITY_WEIGHT * pers_match +
                self.DEMAND_WEIGHT * demand_norm +
                self.GROWTH_WEIGHT * growth_norm -
                self.AUTOMATION_PENALTY_WEIGHT * auto_penalty +
                self.INTEREST_WEIGHT * int_match
            )
            
            # 6. Apply STRICT alignment penalty
            # If the user specified interests, but this career matches NONE of them, 
            # heavily penalize it (unless they are a near-perfect >80% skill match).
            if user_interests and int_match == 0 and skill_sim < 0.8:
                final_score *= 0.3  # 70% penalty
                
            # If both skill and interest are terrible, completely drop it from contention.
            if skill_sim < 0.1 and int_match == 0:
                final_score *= 0.01
            
            # Build explanation
            explanations = []
            if skill_sim > 0.3:
                explanations.append(f"Strong skill alignment ({skill_sim:.0%})")
            if pers_match > 0.7:
                explanations.append(f"Great personality fit ({pers_match:.0%})")
            if demand_norm > 0.7:
                explanations.append(f"High market demand ({career.demand_score}/100)")
            if growth_norm > 0.7:
                explanations.append(f"Strong growth trajectory ({career.growth_score}%)")
            if auto_penalty < 0.3:
                explanations.append("Low automation risk")
            if not explanations:
                explanations.append("Good overall career match")
            
            results.append({
                "career_id": career.id,
                "career_name": career.career_name,
                "industry": career.industry,
                "match_score": round(final_score * 100, 1),
                "skill_match": round(skill_sim * 100, 1),
                "personality_match": round(pers_match * 100, 1),
                "demand_score": career.demand_score,
                "growth_score": career.growth_score,
                "automation_risk": career.automation_risk,
                "avg_salary_lpa": career.avg_salary_lpa,
                "min_salary_lpa": career.min_salary_lpa,
                "max_salary_lpa": career.max_salary_lpa,
                "education_level": career.education_level,
                "remote_possible": career.remote_possible,
                "experience_level": exp_level,
                "explanation": " | ".join(explanations),
            })
        
        results.sort(key=lambda x: x["match_score"], reverse=True)
        return results[:top_n]
