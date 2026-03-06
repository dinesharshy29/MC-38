import urllib.request, json

data = json.dumps({
    "skills": {"Python": 8, "Machine Learning": 7, "Statistics": 6, "SQL": 5},
    "interests": ["AI", "Technology", "Data"],
    "personality": {"openness": 0.8, "conscientiousness": 0.7, "extraversion": 0.5, "agreeableness": 0.6, "neuroticism": 0.3},
    "experience_years": 2
}).encode()

req = urllib.request.Request("http://127.0.0.1:8000/api/analyze", data=data, headers={"Content-Type": "application/json"})
resp = urllib.request.urlopen(req)
result = json.loads(resp.read().decode())

print("=== TOP 5 CAREER RECOMMENDATIONS ===")
for r in result["recommendations"][:5]:
    print(f"  {r['match_score']}% - {r['career_name']} ({r['industry']}) - {r['avg_salary_lpa']} LPA")
    print(f"    Skill Match: {r['skill_match']}% | Personality: {r['personality_match']}% | Demand: {r['demand_score']}")
    print(f"    {r['explanation']}")
    print()
