import sys
sys.path.append('C:\\Users\\HP\\OneDrive\\Desktop\\MC3.exe\\PathFinder-One\\backend')
from database.config import SessionLocal
from api.analysis_routes import AnalyzeRequest
from ai_engine.recommendation_engine import RecommendationEngine

db = SessionLocal()
req = AnalyzeRequest(
    skills={'Python': 7},
    interests=['Medical', 'Healthcare'],
    personality={},
    experience_years=0,
    education_level='Bachelor',
    full_name='Test'
)
engine = RecommendationEngine(db)
res = engine.recommend(req.skills, req.interests, req.personality, req.experience_years, 8)
for r in res:
    print(f"{r['career_name']} (Score: {r['match_score']}) - {r['explanation']}")
