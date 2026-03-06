"""Generate 500+ career datasets for PathFinder One AI Engine."""
import csv, os, random

random.seed(42)

CLUSTERS = [
    ("Artificial Intelligence", ["AI Engineer","ML Engineer","NLP Scientist","Computer Vision Engineer","AI Research Scientist","Deep Learning Engineer","MLOps Engineer","AI Ethics Consultant","Robotics AI Developer","Conversational AI Designer"]),
    ("Software Development", ["Software Engineer","Full Stack Developer","Frontend Developer","Backend Developer","Mobile App Developer","DevOps Engineer","Site Reliability Engineer","Software Architect","QA Engineer","Embedded Systems Developer"]),
    ("Data Science", ["Data Scientist","Data Analyst","Business Intelligence Analyst","Data Engineer","Statistician","Quantitative Analyst","Analytics Manager","Research Data Scientist","Decision Scientist","Data Visualization Specialist"]),
    ("Cybersecurity", ["Cybersecurity Analyst","Penetration Tester","Security Architect","SOC Analyst","Incident Response Specialist","Cryptographer","Security Consultant","Threat Intelligence Analyst","Cloud Security Engineer","Digital Forensics Analyst"]),
    ("Cloud Computing", ["Cloud Engineer","Cloud Architect","Cloud Solutions Consultant","AWS Specialist","Azure Administrator","GCP Engineer","Cloud DevOps Engineer","Cloud Migration Specialist","Serverless Developer","Cloud Cost Analyst"]),
    ("FinTech", ["FinTech Developer","Blockchain Developer","Quantitative Trader","Risk Analyst","Payment Systems Engineer","RegTech Specialist","InsurTech Developer","DeFi Developer","Financial Data Analyst","Algorithmic Trading Engineer"]),
    ("HealthTech", ["Health Informatics Specialist","Biomedical Engineer","Clinical Data Analyst","Telemedicine Developer","Health AI Researcher","Medical Device Engineer","Genomics Data Scientist","Digital Health Product Manager","Pharmaceutical Data Scientist","Healthcare UX Designer"]),
    ("EdTech", ["EdTech Developer","Instructional Designer","Learning Experience Designer","Curriculum Technologist","Education Data Analyst","E-Learning Developer","Gamification Specialist","LMS Administrator","Educational AI Developer","Assessment Designer"]),
    ("Renewable Energy", ["Solar Energy Engineer","Wind Energy Engineer","Energy Data Analyst","Sustainability Consultant","Green Building Designer","Energy Storage Engineer","Carbon Credit Analyst","Clean Energy Policy Analyst","Smart Grid Engineer","Environmental Engineer"]),
    ("Space Technology", ["Aerospace Engineer","Satellite Systems Engineer","Space Mission Analyst","Rocket Propulsion Engineer","Space Data Scientist","Orbital Mechanics Engineer","Space Policy Analyst","Astrobiology Researcher","Launch Operations Engineer","Space Communication Engineer"]),
    ("Web3 & Blockchain", ["Blockchain Developer","Smart Contract Engineer","Web3 Frontend Developer","Tokenomics Designer","DAO Specialist","NFT Platform Developer","Crypto Security Analyst","Protocol Engineer","Consensus Algorithm Researcher","Web3 Product Manager"]),
    ("Creative Media", ["UI/UX Designer","Graphic Designer","Motion Graphics Artist","3D Artist","Video Game Designer","Animation Director","Creative Director","Brand Strategist","Visual Effects Artist","Sound Designer"]),
    ("Digital Marketing", ["Digital Marketing Manager","SEO Specialist","Content Strategist","Social Media Manager","Growth Hacker","PPC Specialist","Email Marketing Manager","Influencer Marketing Manager","Marketing Analytics Lead","Conversion Rate Optimizer"]),
    ("Product Management", ["Product Manager","Technical Product Manager","Growth Product Manager","Platform Product Manager","AI Product Manager","Product Analyst","Product Design Lead","Chief Product Officer","Product Operations Manager","Product Marketing Manager"]),
    ("Business & Consulting", ["Management Consultant","Strategy Analyst","Business Analyst","Operations Manager","Business Development Manager","Change Management Consultant","Process Improvement Analyst","Corporate Strategist","Mergers & Acquisitions Analyst","Organizational Development Specialist"]),
    ("Finance & Banking", ["Investment Banker","Financial Analyst","Portfolio Manager","Credit Analyst","Equity Research Analyst","Treasury Manager","Wealth Manager","Compliance Officer","Actuarial Analyst","Tax Consultant"]),
    ("Healthcare", ["Doctor (MBBS)","Surgeon","Dentist","Pharmacist","Clinical Psychologist","Physiotherapist","Radiologist","Pathologist","Pediatrician","Dermatologist"]),
    ("Legal", ["Corporate Lawyer","Intellectual Property Lawyer","Cyber Law Specialist","Litigation Lawyer","Legal Analyst","Compliance Attorney","Patent Attorney","Tax Lawyer","Criminal Defense Lawyer","Legal Tech Developer"]),
    ("Government & Policy", ["Policy Analyst","Public Administration Officer","Urban Planner","Diplomat","Intelligence Analyst","Government Data Scientist","Public Health Administrator","Defense Analyst","Civil Services Officer","Regulatory Affairs Specialist"]),
    ("Robotics", ["Robotics Engineer","Automation Engineer","Control Systems Engineer","Mechatronics Engineer","Industrial Robot Programmer","Robot Perception Engineer","Swarm Robotics Researcher","Human-Robot Interaction Designer","Drone Systems Engineer","Robotic Process Automation Developer"]),
    ("Telecommunications", ["Telecom Engineer","Network Architect","5G Specialist","RF Engineer","Fiber Optics Engineer","VoIP Engineer","Telecom Project Manager","Network Security Analyst","Wireless Systems Designer","Spectrum Management Analyst"]),
    ("Manufacturing", ["Manufacturing Engineer","Quality Control Manager","Supply Chain Analyst","Lean Manufacturing Specialist","CNC Programmer","Industrial Designer","Production Planner","Plant Manager","Packaging Engineer","Process Engineer"]),
    ("Automotive", ["Automotive Engineer","EV Battery Engineer","Autonomous Vehicle Developer","Vehicle Dynamics Engineer","Automotive Software Developer","Powertrain Engineer","Connected Car Developer","Automotive UX Designer","EV Charging Infrastructure Engineer","Vehicle Safety Engineer"]),
    ("Real Estate", ["Real Estate Analyst","Property Manager","Real Estate Developer","PropTech Developer","Urban Development Consultant","Real Estate Investment Analyst","Construction Project Manager","Interior Designer","Landscape Architect","Building Information Modeler"]),
    ("Agriculture & AgriTech", ["Agricultural Scientist","AgriTech Developer","Precision Farming Specialist","Agricultural Data Analyst","Food Technologist","Soil Scientist","Agri-Business Manager","Drone Agriculture Specialist","Hydroponics Engineer","Agricultural Economist"]),
    ("Media & Journalism", ["Journalist","News Producer","Investigative Reporter","Documentary Filmmaker","Podcast Producer","Media Analyst","Video Journalist","Photojournalist","News Editor","Media Relations Specialist"]),
    ("Sports & Fitness", ["Sports Analyst","Sports Data Scientist","Fitness Technology Developer","Sports Marketing Manager","Athletic Trainer","Esports Manager","Sports Psychologist","Sports Medicine Doctor","Performance Analyst","Sports Event Manager"]),
    ("E-Commerce", ["E-Commerce Manager","Marketplace Developer","Supply Chain Optimizer","Pricing Analyst","E-Commerce Data Analyst","Fulfillment Operations Manager","Last-Mile Delivery Specialist","Catalog Manager","Customer Experience Manager","Retail Technology Developer"]),
    ("Human Resources", ["HR Manager","Talent Acquisition Specialist","HR Analytics Manager","Compensation & Benefits Analyst","Learning & Development Manager","Employee Experience Designer","HR Tech Developer","Diversity & Inclusion Manager","Organizational Psychologist","HR Business Partner"]),
    ("Gaming", ["Game Developer","Game Designer","Game Producer","Technical Artist","Gameplay Programmer","Level Designer","Game QA Tester","Game Narrative Designer","Game Economy Designer","Esports Commentator"]),
    ("Hospitality & Tourism", ["Hotel Manager","Tourism Data Analyst","Revenue Manager","Hospitality Technology Manager","Travel Product Manager","Destination Marketing Manager","Airline Operations Analyst","Cruise Operations Manager","Food & Beverage Director","Resort Planner"]),
    ("Fashion & Retail", ["Fashion Designer","Retail Data Analyst","Fashion Technology Developer","Visual Merchandiser","Textile Engineer","Fashion Marketing Manager","Retail Operations Manager","E-Commerce Fashion Manager","Sustainable Fashion Consultant","Apparel Supply Chain Manager"]),
    ("Insurance", ["Insurance Analyst","Underwriter","Claims Manager","Insurance Technology Developer","Risk Assessment Specialist","Insurance Product Manager","Actuarial Consultant","Insurance Fraud Investigator","Reinsurance Analyst","Insurance Data Scientist"]),
    ("Logistics & Supply Chain", ["Logistics Manager","Supply Chain Data Analyst","Warehouse Automation Engineer","Fleet Manager","Freight Analyst","Procurement Specialist","Demand Planning Analyst","Logistics Technology Developer","Cold Chain Specialist","Import/Export Manager"]),
    ("Environmental Science", ["Environmental Scientist","Climate Data Analyst","Conservation Biologist","Waste Management Specialist","Water Resources Engineer","Environmental Impact Assessor","Pollution Control Engineer","Ecology Researcher","Carbon Footprint Analyst","Sustainability Manager"]),
    ("Pharma & Biotech", ["Biotech Researcher","Pharmaceutical Scientist","Clinical Research Associate","Drug Safety Specialist","Bioinformatics Analyst","Bioprocess Engineer","Regulatory Affairs Specialist","Medical Science Liaison","Vaccine Developer","Pharmacovigilance Analyst"]),
    ("Architecture & Construction", ["Architect","Structural Engineer","Construction Manager","BIM Specialist","Green Building Consultant","Quantity Surveyor","Site Engineer","Urban Designer","Heritage Conservation Architect","Fire Safety Engineer"]),
    ("Research & Academia", ["Professor","Research Scientist","Postdoctoral Fellow","Lab Manager","Academic Administrator","Research Grant Writer","Science Communicator","Academic Editor","Research Methodology Consultant","University Librarian"]),
    ("Aviation", ["Pilot","Air Traffic Controller","Aviation Safety Inspector","Aircraft Maintenance Engineer","Airline Operations Manager","Aviation Data Analyst","Flight Dispatcher","Aviation Meteorologist","Airport Planner","Avionics Engineer"]),
    ("NGO & Social Impact", ["Social Impact Analyst","NGO Program Manager","Fundraising Manager","Community Development Officer","Impact Measurement Specialist","Grant Writer","Social Entrepreneur","CSR Manager","Development Economist","Humanitarian Aid Worker"]),
    ("Wellness & Mental Health", ["Clinical Therapist","Wellness Coach","Mental Health App Developer","Mindfulness Instructor","Art Therapist","Addiction Counselor","Psychiatric Social Worker","Behavioral Health Analyst","Occupational Therapist","Speech Language Pathologist"]),
    ("Content & Writing", ["Content Writer","Technical Writer","Copywriter","UX Writer","Scriptwriter","Ghostwriter","Blog Strategist","Editorial Manager","Grant Proposal Writer","Localization Specialist"]),
    ("Astronomy & Physics", ["Astrophysicist","Particle Physicist","Cosmologist","Optical Engineer","Plasma Physicist","Observatory Technician","Quantum Computing Researcher","Physics Lab Manager","Theoretical Physicist","Geophysicist"]),
    ("Maritime", ["Marine Engineer","Naval Architect","Port Operations Manager","Maritime Lawyer","Oceanographer","Ship Inspector","Marine Biologist","Fishing Industry Analyst","Maritime Security Specialist","Harbor Master"]),
    ("Defense & Security", ["Defense Analyst","Weapons Systems Engineer","Military Intelligence Analyst","Cybersecurity Defense Specialist","Defense Project Manager","Ballistics Engineer","Surveillance Systems Engineer","Defense Data Scientist","Military Logistics Manager","Counter-Terrorism Analyst"]),
    ("Shared Services", ["BPO Operations Manager","KPO Analyst","Customer Support Lead","Process Automation Lead","Shared Services Director","Quality Assurance Manager","Service Delivery Manager","Transition Manager","Business Process Analyst","Workforce Management Analyst"]),
    ("Food & Beverage", ["Food Scientist","Chef/Culinary Director","Food Safety Inspector","Nutritionist","Brewery Engineer","Food Product Developer","Restaurant Technology Manager","Flavor Chemist","Food Supply Chain Manager","Dietitian"]),
    ("Music & Entertainment", ["Music Producer","Sound Engineer","Entertainment Manager","Music Data Analyst","Concert Promoter","Music Licensing Manager","Audio Software Developer","Music Therapist","Talent Agent","Live Events Technician"]),
    ("Coaching & Training", ["Executive Coach","Corporate Trainer","Life Coach","Career Counselor","Sales Trainer","Leadership Development Consultant","Public Speaking Coach","Academic Tutor","Skill Assessment Specialist","Certification Program Manager"]),
    ("Quantum Computing", ["Quantum Software Developer","Quantum Algorithm Researcher","Quantum Hardware Engineer","Quantum Cryptographer","Quantum ML Researcher","Quantum Error Correction Specialist","Quantum Applications Scientist","Quantum Computing Consultant","Quantum Network Engineer","Quantum Simulation Specialist"]),
]

SALARY_RANGES = {
    "Artificial Intelligence": {"entry": (8,18), "mid": (18,40), "senior": (35,80)},
    "Software Development": {"entry": (5,12), "mid": (12,28), "senior": (25,55)},
    "Data Science": {"entry": (6,15), "mid": (14,32), "senior": (28,60)},
    "Cybersecurity": {"entry": (5,12), "mid": (12,28), "senior": (25,55)},
    "Cloud Computing": {"entry": (6,14), "mid": (14,30), "senior": (28,60)},
    "FinTech": {"entry": (7,16), "mid": (15,35), "senior": (30,70)},
    "HealthTech": {"entry": (5,12), "mid": (10,25), "senior": (22,50)},
    "EdTech": {"entry": (4,10), "mid": (9,20), "senior": (18,40)},
    "Renewable Energy": {"entry": (4,10), "mid": (9,22), "senior": (20,45)},
    "Space Technology": {"entry": (6,14), "mid": (13,30), "senior": (28,60)},
    "Web3 & Blockchain": {"entry": (7,16), "mid": (15,35), "senior": (30,70)},
    "Creative Media": {"entry": (3,9), "mid": (8,20), "senior": (18,40)},
    "Digital Marketing": {"entry": (3,8), "mid": (7,18), "senior": (16,35)},
    "Product Management": {"entry": (8,16), "mid": (16,35), "senior": (32,70)},
    "Business & Consulting": {"entry": (6,14), "mid": (13,30), "senior": (28,65)},
    "Finance & Banking": {"entry": (6,15), "mid": (14,30), "senior": (28,65)},
    "Healthcare": {"entry": (5,15), "mid": (12,35), "senior": (25,80)},
    "Legal": {"entry": (5,12), "mid": (10,25), "senior": (22,55)},
    "Government & Policy": {"entry": (4,10), "mid": (9,20), "senior": (18,40)},
    "Robotics": {"entry": (5,12), "mid": (11,25), "senior": (22,50)},
    "Telecommunications": {"entry": (4,10), "mid": (9,22), "senior": (20,45)},
    "Manufacturing": {"entry": (3,8), "mid": (7,18), "senior": (16,35)},
    "Automotive": {"entry": (4,10), "mid": (9,22), "senior": (20,48)},
    "Real Estate": {"entry": (3,8), "mid": (7,18), "senior": (16,40)},
    "Agriculture & AgriTech": {"entry": (3,8), "mid": (7,16), "senior": (14,30)},
    "Media & Journalism": {"entry": (3,8), "mid": (7,16), "senior": (14,30)},
    "Sports & Fitness": {"entry": (3,8), "mid": (7,16), "senior": (14,32)},
    "E-Commerce": {"entry": (4,10), "mid": (9,22), "senior": (20,45)},
    "Human Resources": {"entry": (4,9), "mid": (8,20), "senior": (18,40)},
    "Gaming": {"entry": (4,10), "mid": (9,22), "senior": (20,45)},
    "Hospitality & Tourism": {"entry": (3,7), "mid": (6,15), "senior": (13,30)},
    "Fashion & Retail": {"entry": (3,7), "mid": (6,15), "senior": (13,30)},
    "Insurance": {"entry": (4,9), "mid": (8,20), "senior": (18,40)},
    "Logistics & Supply Chain": {"entry": (3,8), "mid": (7,18), "senior": (16,35)},
    "Environmental Science": {"entry": (3,8), "mid": (7,16), "senior": (14,30)},
    "Pharma & Biotech": {"entry": (4,10), "mid": (9,22), "senior": (20,48)},
    "Architecture & Construction": {"entry": (3,8), "mid": (7,18), "senior": (16,38)},
    "Research & Academia": {"entry": (4,10), "mid": (8,20), "senior": (16,35)},
    "Aviation": {"entry": (5,12), "mid": (10,25), "senior": (22,55)},
    "NGO & Social Impact": {"entry": (3,7), "mid": (6,14), "senior": (12,28)},
    "Wellness & Mental Health": {"entry": (3,8), "mid": (7,16), "senior": (14,32)},
    "Content & Writing": {"entry": (3,7), "mid": (6,14), "senior": (12,28)},
    "Astronomy & Physics": {"entry": (4,10), "mid": (8,20), "senior": (16,38)},
    "Maritime": {"entry": (4,10), "mid": (8,20), "senior": (18,40)},
    "Defense & Security": {"entry": (5,12), "mid": (10,25), "senior": (22,50)},
    "Shared Services": {"entry": (3,7), "mid": (6,15), "senior": (13,30)},
    "Food & Beverage": {"entry": (3,7), "mid": (6,14), "senior": (12,28)},
    "Music & Entertainment": {"entry": (2,6), "mid": (5,14), "senior": (12,30)},
    "Coaching & Training": {"entry": (3,7), "mid": (6,15), "senior": (13,32)},
    "Quantum Computing": {"entry": (8,18), "mid": (16,35), "senior": (30,70)},
}

SKILL_POOL = {
    "technical": ["Python","Java","JavaScript","TypeScript","C++","SQL","R","Go","Rust","Kotlin",
        "React","Node.js","Django","FastAPI","TensorFlow","PyTorch","Docker","Kubernetes","AWS","Azure",
        "GCP","Git","Linux","Machine Learning","Deep Learning","NLP","Computer Vision","Data Analysis",
        "Statistics","Excel","Power BI","Tableau","Figma","Adobe Creative Suite","AutoCAD","MATLAB",
        "Solidity","Blockchain","Cybersecurity","Networking","Embedded Systems","IoT","3D Modeling",
        "Unity","Unreal Engine","Selenium","Jenkins","Terraform","Spark","Hadoop"],
    "soft": ["Communication","Leadership","Problem Solving","Critical Thinking","Teamwork","Creativity",
        "Adaptability","Time Management","Negotiation","Emotional Intelligence","Presentation Skills",
        "Conflict Resolution","Decision Making","Strategic Thinking","Mentoring"],
    "business": ["Project Management","Agile","Scrum","Business Analysis","Financial Modeling",
        "Marketing Strategy","Product Strategy","Sales","Client Management","Risk Management",
        "Supply Chain","Operations Management","Consulting","Market Research","Entrepreneurship"]
}

EDUCATION_LEVELS = ["Diploma","Bachelor","Bachelor/Master","Master","Master/PhD","PhD","Professional Degree"]

def gen_salary(cluster_name, level):
    r = SALARY_RANGES.get(cluster_name, {"entry":(3,8),"mid":(7,18),"senior":(15,35)})
    lo, hi = r[level]
    avg = round(random.uniform(lo, hi), 1)
    mn = round(avg * random.uniform(0.6, 0.8), 1)
    mx = round(avg * random.uniform(1.3, 1.7), 1)
    return avg, mn, mx

def main():
    os.makedirs(".", exist_ok=True)
    
    # 1. careers.csv
    career_id = 0
    careers_rows = []
    skills_rows = []
    trends_rows = []
    education_rows = []
    cluster_rows = []
    personality_rows = []
    
    for cluster_idx, (cluster_name, career_list) in enumerate(CLUSTERS, 1):
        cluster_rows.append([cluster_idx, cluster_name, len(career_list)])
        
        for career_name in career_list:
            career_id += 1
            demand = random.randint(40, 98)
            growth = random.randint(30, 95)
            auto_risk = random.randint(5, 75)
            remote = random.choice(["yes","yes","yes","no"])
            edu = random.choice(EDUCATION_LEVELS)
            
            for level in ["Entry","Mid","Senior"]:
                avg, mn, mx = gen_salary(cluster_name, level.lower())
                careers_rows.append([career_id, career_name, cluster_name, edu, remote,
                    level, avg, mn, mx, demand, growth, auto_risk])
            
            # Skills for this career
            n_tech = random.randint(3, 6)
            n_soft = random.randint(2, 4)
            n_biz = random.randint(1, 3)
            for sk in random.sample(SKILL_POOL["technical"], n_tech):
                skills_rows.append([career_id, sk, random.randint(5,10), "technical"])
            for sk in random.sample(SKILL_POOL["soft"], n_soft):
                skills_rows.append([career_id, sk, random.randint(4,9), "soft"])
            for sk in random.sample(SKILL_POOL["business"], n_biz):
                skills_rows.append([career_id, sk, random.randint(3,8), "business"])
            
            # Market trends
            for region in ["India","USA","UK"]:
                sal_lo, sal_hi = (mn, mx) if region == "India" else (mn*10, mx*10)
                trends_rows.append([career_id, career_name, region, demand + random.randint(-10,10),
                    round(sal_lo,1), round(sal_hi,1), growth + random.randint(-5,5)])
            
            # Education paths
            certs = random.sample(["AWS Certified","Google Cloud","Azure","PMP","CFA","CISSP",
                "Scrum Master","Six Sigma","IELTS","Digital Marketing Cert","Data Science Cert",
                "AI/ML Cert","Cybersecurity Cert","Product Management Cert","Full Stack Cert"], 2)
            courses = random.sample(["Coursera ML","Udemy Web Dev","edX AI","NPTEL DS",
                "LinkedIn Learning","Great Learning","Upgrad Program","IIT Online","BITS Pilani Online",
                "Stanford Online","MIT OCW","Khan Academy","Simplilearn","Unacademy"], 2)
            learn_months = random.randint(3, 24)
            education_rows.append([career_id, career_name, edu, ";".join(certs), ";".join(courses), learn_months])
            
            # Personality profile
            personality_rows.append([career_id, career_name,
                round(random.uniform(0.3, 1.0), 2),  # openness
                round(random.uniform(0.3, 1.0), 2),  # conscientiousness
                round(random.uniform(0.2, 1.0), 2),  # extraversion
                round(random.uniform(0.3, 1.0), 2),  # agreeableness
                round(random.uniform(0.1, 0.7), 2),  # neuroticism
            ])
    
    # Write CSVs
    with open("careers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["career_id","career_name","industry","education_level","remote_possible",
            "experience_level","avg_salary_lpa","min_salary_lpa","max_salary_lpa",
            "demand_score","growth_score","automation_risk"])
        w.writerows(careers_rows)
    
    with open("career_skills.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["career_id","skill_name","importance_weight","category"])
        w.writerows(skills_rows)
    
    with open("market_trends_india.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["career_id","career_name","region","demand_score","salary_low_lpa","salary_high_lpa","projected_growth_5yr"])
        w.writerows(trends_rows)
    
    with open("education_paths.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["career_id","career_name","degree_required","top_certifications","recommended_courses","estimated_learning_months"])
        w.writerows(education_rows)
    
    with open("industry_clusters.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cluster_id","cluster_name","num_careers"])
        w.writerows(cluster_rows)
    
    with open("personality_profiles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["career_id","career_name","openness","conscientiousness","extraversion","agreeableness","neuroticism"])
        w.writerows(personality_rows)
    
    print(f"Generated {career_id} careers across {len(CLUSTERS)} clusters")
    print(f"  careers.csv: {len(careers_rows)} rows (3 experience levels each)")
    print(f"  career_skills.csv: {len(skills_rows)} skill mappings")
    print(f"  market_trends_india.csv: {len(trends_rows)} trend entries")
    print(f"  education_paths.csv: {len(education_rows)} education paths")
    print(f"  personality_profiles.csv: {len(personality_rows)} personality profiles")

if __name__ == "__main__":
    main()
