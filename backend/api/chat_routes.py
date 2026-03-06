"""AI Chatbot Mentor API Routes — Human-like conversational career advisor."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from database.config import get_db
from database.models import CareerRole, MarketTrend
import random

router = APIRouter()


class ChatMessage(BaseModel):
    message: str
    context: Optional[str] = None  # user profile context string


# Human-like response templates — warm, encouraging, real
RESPONSES = {
    "switch": [
        "Switching careers? That takes guts — and I respect that! Here's what I'd tell a friend in your shoes:\n\nFirst, don't panic. Most of your existing skills are more transferable than you think. The key is finding the overlap between what you already know and what the new field needs.\n\nHere's my honest advice:\n• Start by learning the basics of your target field on the side — don't quit your current job yet\n• Build 2-3 small projects that show you can do the work\n• Connect with people already in that field (LinkedIn is gold for this)\n• Aim for roles that value your previous experience as a plus\n\nMost career switches take 6-12 months of preparation. It's a marathon, not a sprint — but people do it every day, and so can you.",
        "Career switch? Let's talk about this honestly.\n\nThe biggest mistake people make is thinking they need to start from zero. You don't! Your experience, your problem-solving skills, your work ethic — all of that comes with you.\n\nHere's what I'd do if I were you:\n• Figure out which skills you already have that are valued in the new field\n• Take one really good course or certification (not five at once)\n• Build something real — a project, a case study, anything that proves you can do the job\n• Tell everyone you're making this move — you'd be surprised how many opportunities come from your existing network\n\nAnd honestly? The fact that you're even thinking about this means you're already ahead of most people.",
    ],
    "skills": [
        "Great question! Here's what I actually see working for people right now:\n\nThe skills that get you hired in 2025-2026 aren't just technical. Sure, Python and cloud stuff matter, but what really sets people apart is the ability to combine skills in interesting ways.\n\nMy honest recommendation:\n• Pick ONE core technical skill and get really good at it (not just tutorial-level)\n• Learn how to communicate your ideas clearly — this is criminally underrated\n• Get comfortable with data — every role now involves some data thinking\n• Build something in public — GitHub projects, blog posts, whatever shows your work\n\nDon't try to learn everything at once. Pick 2-3 skills max and go deep. A specialist who can communicate always beats a generalist who can't.",
        "Let me be real with you — the skills market changes fast, but some things stay constant.\n\nHere's what I'd focus on:\n• **Non-negotiable:** At least one programming/technical skill relevant to your field\n• **High-value:** Problem solving and critical thinking (sounds basic but it's rare)\n• **Underrated:** Writing clearly, presenting ideas, and working with teams\n• **Trending:** AI/ML basics, cloud computing, data analytics — even if you're not in tech\n\nThe secret most people miss? It's not about having the most skills on your resume. It's about being the person who can actually ship real work. Focus on building things, not collecting certificates.",
    ],
    "salary": [
        "Let's talk money! This is where most people leave a ton on the table.\n\nHere's what actually works in salary negotiations:\n• **Know your number:** Research on AmbitionBox, Glassdoor, Levels.fyi — know what the market pays\n• **Never give your number first:** Let them make the offer. Seriously.\n• **Think beyond base salary:** Stock options, bonuses, remote work flexibility, learning budgets — these add up fast\n• **Practice out loud:** Saying \"I'd like ₹X\" feels awkward until you've practiced it 10 times\n\nAnd here's a tip nobody tells you — the best time to negotiate is when you have another offer. Even if you don't plan to take it, it changes the entire dynamic.\n\nYou deserve to be paid what you're worth. Don't settle.",
        "Money talk — I love it! Let me share what I've seen work.\n\nThe biggest mistake? Not negotiating at all. Companies literally expect you to negotiate — they budget for it!\n\nHere's my step-by-step:\n1. Research the market rate for your role (use at least 3 sources)\n2. Add 15-20% to your target — you'll negotiate down from there\n3. When they ask your expectations, say: \"Based on my research and experience, I'm looking at the ₹X-Y range\"\n4. If they push back, ask: \"What would it take for me to earn that in 6 months?\"\n\nRemember — your salary from your first job compounds throughout your career. Getting even ₹2L more now can mean ₹20L+ over 10 years.",
    ],
    "interview": [
        "Interview prep — let me share what actually matters (not the fluff).\n\nForget memorizing 100 questions. Here's what interviewers really look for:\n• **Can this person actually do the job?** → Have real examples ready. Projects, results, impact.\n• **Will they fit with the team?** → Be genuine. Ask about the team culture.\n• **Are they curious?** → Ask smart questions about the product, challenges, vision.\n\nMy practical tips:\n• Use the STAR method for stories (Situation, Task, Action, Result) — but make it natural, not robotic\n• Before every interview, research the company's recent news/product launches\n• Practice talking about your work out loud — it's different from thinking about it\n• Send a thoughtful follow-up email within 24 hours\n\nAnd honestly? The best interviews feel like conversations, not interrogations. If you're passionate about what you do, that energy comes through naturally.",
    ],
    "roadmap": [
        "Building a career roadmap? Smart move — most people just wing it.\n\nHere's how I'd build a real, actionable plan:\n\n**Phase 1 (Month 1-3): Foundation**\n• Define your target role — be specific (\"Machine Learning Engineer at a product company\" not just \"something in tech\")\n• Identify your top 3 skill gaps\n• Start one focused course or project\n\n**Phase 2 (Month 3-6): Build Proof**\n• Complete 2-3 projects that demonstrate your skills\n• Get one certification if it's valued in your field\n• Start writing about what you're learning (LinkedIn, blog, wherever)\n\n**Phase 3 (Month 6-9): Network & Apply**\n• Connect with 10-15 people in your target role\n• Start applying — aim for 5-10 quality applications per week\n• Practice interviews with friends or online mock interviews\n\n**Phase 4 (Month 9-12): Land & Grow**\n• Negotiate your offer properly (don't leave money on the table!)\n• Set 90-day goals for your new role\n• Find a mentor in your new company\n\nThe key? Consistent small steps beat big bursts of effort every time.",
    ],
    "remote": [
        "Remote work — it's not just about working from home, it's a whole different game.\n\nHere's what actually gets you remote roles:\n• **Build an online presence:** Your GitHub, LinkedIn, and portfolio ARE your resume for remote companies\n• **Show you can communicate in writing:** Remote teams live and die by async communication\n• **Time zone flexibility helps:** If you're open to working with global teams, your options explode\n• **Look for remote-first companies:** There's a huge difference between \"we tolerate remote\" and \"we're built for remote\"\n\nPro tip: Many Indian developers land amazing remote roles with US/EU companies and earn in USD. If you've got the skills, this is honestly one of the best career moves you can make.",
    ],
    "trending": [
        "Let me pull up what's actually hot in the Indian job market right now...\n\n{trends_data}\n\nBut here's my take — don't just chase trends blindly. The best career moves combine what's trending WITH what you're genuinely good at and interested in. A passionate developer will always outperform someone who's just chasing the highest-paying role.\n\nThat said, if you can align your interests with these high-demand areas? That's the sweet spot.",
    ],
    "default": [
        "Hey! I'm your AI Career Mentor, and I genuinely want to help you figure this out. I can help with:\n\n• 🔄 Career switching advice (how to make the leap)\n• 🛠️ What skills to learn next\n• 💰 Salary negotiation tips\n• 🎤 Interview preparation\n• 🗺️ Building a career roadmap\n• 📈 What's trending in the market\n• 🏠 Remote work opportunities\n\nJust ask me anything — and I mean anything about careers. I'll give you my honest take, not generic advice!",
        "Hi there! Think of me as that friend who's obsessed with career strategy and always has advice 😄\n\nI can help you with career switches, skill recommendations, salary insights, interview prep, roadmaps, and market trends.\n\nWhat's on your mind? Ask me anything and I'll keep it real with you!",
    ],
}


def _generate_response(message: str, db: Session, context: str = None) -> dict:
    """Generate intelligent, human-like career advice based on message content."""
    msg_lower = message.lower()

    # Dynamic suggestions based on conversation flow
    suggestions = []

    # Check for career-specific queries
    if any(w in msg_lower for w in ["switch", "change career", "transition", "move to"]):
        base = random.choice(RESPONSES["switch"])
        suggestions = ["What skills do I need for this switch?", "How long will the transition take?", "Will my salary drop during the switch?"]
    elif any(w in msg_lower for w in ["skill", "learn", "course", "certification", "study"]):
        base = random.choice(RESPONSES["skills"])
        suggestions = ["What certifications are worth it?", "How do I learn faster?", "Should I do a bootcamp or self-study?"]
    elif any(w in msg_lower for w in ["salary", "pay", "compensation", "package", "money", "ctc", "lpa"]):
        base = random.choice(RESPONSES["salary"])
        suggestions = ["How do I negotiate my first offer?", "What's the salary for Data Scientists?", "Should I switch jobs for better pay?"]
    elif any(w in msg_lower for w in ["interview", "hiring", "apply", "resume", "cv"]):
        base = random.choice(RESPONSES["interview"])
        suggestions = ["How do I answer 'Tell me about yourself'?", "What questions should I ask the interviewer?", "How do I handle rejection?"]
    elif any(w in msg_lower for w in ["roadmap", "plan", "goal", "path", "strategy"]):
        base = random.choice(RESPONSES["roadmap"])
        suggestions = ["Can you make a 6-month plan for me?", "What should I focus on first?", "How do I stay motivated?"]
    elif any(w in msg_lower for w in ["remote", "work from home", "wfh", "freelance"]):
        base = random.choice(RESPONSES["remote"])
        suggestions = ["Which companies hire remote in India?", "How do I get a remote job abroad?", "Is freelancing a good career?"]
    elif any(w in msg_lower for w in ["trending", "demand", "hot", "top careers", "best career", "market"]):
        trends = db.query(MarketTrend).filter(
            MarketTrend.region == "India"
        ).order_by(MarketTrend.demand_score.desc()).limit(5).all()
        
        if trends:
            trends_text = "\n".join([
                f"• **{t.career_name}** — Demand: {t.demand_score}/100, Growth: {t.projected_growth_5yr}% over 5 years"
                for t in trends
            ])
        else:
            trends_text = "• AI/ML Engineers\n• Data Scientists\n• Cloud Architects\n• Full-Stack Developers\n• DevOps Engineers"
        
        template = random.choice(RESPONSES["trending"])
        base = template.replace("{trends_data}", trends_text)
        suggestions = ["Tell me more about AI/ML careers", "What skills do these roles need?", "Which has the best work-life balance?"]
    elif any(w in msg_lower for w in ["thank", "thanks", "helpful", "awesome", "great"]):
        base = random.choice([
            f"You're welcome! Seriously, I love helping people figure out their career path. If anything else comes up — whether it's next week or next month — just come back and ask. You've got this! 💪",
            f"Glad I could help! Remember, every career journey has ups and downs — but as long as you keep moving forward, you'll get where you want to be. I'm always here if you need a pep talk or advice!",
            f"Happy to help! And hey — the fact that you're actively thinking about your career growth puts you ahead of 90% of people. Keep that energy going! 🚀",
        ])
        suggestions = ["What should I do this week?", "Help me make an action plan", "What's the one thing that matters most?"]
    elif any(w in msg_lower for w in ["motivat", "stuck", "confused", "lost", "stress", "burnout", "anxiety"]):
        base = random.choice([
            f"Hey, I hear you — and feeling stuck is completely normal. Honestly, every successful person I know has felt exactly this way at some point.\n\nHere's what I'd say: don't try to figure out your entire career right now. Just focus on ONE thing you can do this week. Maybe it's learning something new, maybe it's having a coffee chat with someone you admire, maybe it's just updating your resume.\n\nSmall wins build momentum. And momentum beats motivation every single time.\n\nYou've already taken a step by being here — that counts for something!",
            f"I get it — career stuff can feel overwhelming. But let me tell you something: confusion is actually a sign that you're growing. You're questioning things because you want something better.\n\nHere's what works when you feel lost:\n• Write down 3 things you enjoy doing at work\n• Write down 3 things you're good at\n• Find the overlap — that's your direction\n\nYou don't need to have it all figured out. You just need to take the next step. What feels like the right next step for you?",
        ])
        suggestions = ["Help me find my strengths", "What career suits my personality?", "How do I get unstuck?"]
    else:
        base = random.choice(RESPONSES["default"])
        suggestions = ["What careers are trending in India?", "How do I switch to AI/ML?", "What skills should I learn?", "Help me plan my career"]

    # Add personal touch if context is provided
    if context and isinstance(context, str) and "Name=" in context:
        try:
            name_part = context.split("Name=")[1].split(",")[0].strip()
            first_name = name_part.split(" ")[0] if name_part else ""
            if first_name and first_name not in base:
                # Add personal touch at the start
                personal_touches = [
                    f"By the way {first_name}, ",
                    f"Also {first_name}, ",
                    f"And {first_name}, ",
                ]
                base += f"\n\n{random.choice(personal_touches)}based on what I know about your profile, I can give you even more specific advice if you tell me what role you're targeting!"
        except Exception:
            pass

    return {"response": base, "suggestions": suggestions}


@router.post("/chat")
def chat(msg: ChatMessage, db: Session = Depends(get_db)):
    result = _generate_response(msg.message, db, msg.context)
    return result
