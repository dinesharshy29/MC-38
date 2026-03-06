import sys
sys.path.append('C:\\Users\\HP\\OneDrive\\Desktop\\MC3.exe\\PathFinder-One\\backend')
from database.config import SessionLocal
from api.analysis_routes import AnalyzeRequest, _generate_ai_summary

req = AnalyzeRequest(
    skills={'Python': 7},
    interests=['Medical', 'Healthcare'],
    personality={},
    experience_years=0,
    education_level='Bachelor',
    full_name='Test'
)
top_career = {
    'career_name': 'Medical Science Liaison',
    'industry': 'Healthcare',
    'demand_score': 85
}
res = _generate_ai_summary(req, top_career, [])
feed = res.get('linkedin_feed', [])
if len(feed) > 0:
    print('Found feed length:', len(feed))
    print('Description:', feed[0].get('description'))
    print('Skills:', feed[0].get('required_skills'))
else:
    print('No feed found')
