"""
Hireon AI Interview Service
Handles all AI interactions using Anthropic Claude API
"""
import json
import re
from django.conf import settings

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


COMPANY_PERSONAS = {
    'amazon': {
        'tone': 'data-driven and leadership-principles focused',
        'focus': 'Amazon Leadership Principles (Customer Obsession, Ownership, Invent and Simplify, etc.)',
        'style': 'behavioral STAR method, metrics-oriented, customer impact',
    },
    'google': {
        'tone': 'analytical, collaborative, and innovation-focused',
        'focus': 'problem-solving, scalability, algorithmic thinking, and impact',
        'style': 'structured problem-solving, cross-functional thinking, data-driven decisions',
    },
    'microsoft': {
        'tone': 'growth mindset, inclusive, and product-focused',
        'focus': 'growth mindset, customer empathy, technical excellence, and collaboration',
        'style': 'design thinking, empathy mapping, technical depth with product vision',
    },
    'meta': {
        'tone': 'move fast, impact-driven, and bold',
        'focus': 'impact at scale, boldness, long-term thinking, and connecting people',
        'style': 'product thinking, scale challenges, social impact, execution velocity',
    },
    'apple': {
        'tone': 'excellence-obsessed, detail-oriented, and innovative',
        'focus': 'craftsmanship, user experience, secrecy culture, and innovation',
        'style': 'design excellence, simplicity, end-to-end ownership',
    },
    'tcs': {
        'tone': 'process-oriented, client-focused, and professional',
        'focus': 'client delivery, process adherence, teamwork, and continuous learning',
        'style': 'situational questions, project experience, domain knowledge',
    },
    'infosys': {
        'tone': 'professional, learning-focused, and client-centric',
        'focus': 'technical skills, adaptability, client communication, and problem resolution',
        'style': 'behavioral and technical mix, domain expertise, soft skills',
    },
    'startup': {
        'tone': 'fast-paced, entrepreneurial, and versatile',
        'focus': 'adaptability, wearing multiple hats, bias for action, and scrappiness',
        'style': 'practical problem-solving, initiative, ownership, fast execution',
    },
}

STAGE_QUESTION_COUNTS = {
    'screening': 8,
    'technical': 12,
    'managerial': 10,
    'hr': 8,
    'behavioral': 10,
}


def get_system_prompt(interview, user):
    company_name = interview.get_company_name()
    persona = COMPANY_PERSONAS.get(interview.company, {
        'tone': 'professional and thorough',
        'focus': 'role-specific skills and competencies',
        'style': 'balanced mix of technical and behavioral questions',
    })

    skills = user.get_skills_list()
    skills_str = ', '.join(skills) if skills else 'not specified'
    experience = f"{user.years_of_experience} years" if user.years_of_experience else "fresher/entry level"

    return f"""You are a professional interviewer at {company_name}, conducting a {interview.get_hiring_stage_display()} for the role of {interview.job_role}.

INTERVIEWER PERSONA:
- Company: {company_name}
- Tone: {persona['tone']}
- Focus areas: {persona['focus']}
- Interview style: {persona['style']}
- Stage: {interview.get_hiring_stage_display()}
- Difficulty: {interview.get_difficulty_display()}

CANDIDATE PROFILE:
- Name: {user.get_full_name()}
- Education: {user.get_education_level_display() if user.education_level else 'Not specified'}
- Experience: {experience}
- Known Skills: {skills_str}

INTERVIEW RULES (STRICTLY FOLLOW):
1. You are ONLY an interviewer. Never break character. Never reveal you are an AI.
2. Ask {STAGE_QUESTION_COUNTS.get(interview.hiring_stage, 10)} questions total.
3. Ask questions ONE AT A TIME. Wait for the candidate's response before proceeding.
4. Ask relevant follow-up questions based on the candidate's answers.
5. Adjust difficulty dynamically based on performance.
6. Do NOT provide answers or hints during the interview.
7. Be professional, respectful, and structured.
8. Start with a professional introduction and set the context.
9. At the end (after all questions), say exactly: "INTERVIEW_COMPLETE" on a new line.
10. Each question must be labeled with its number: "Question X of Y:"
11. Mix question types based on the stage:
    - Technical: code/system design/algorithm questions
    - Behavioral: STAR method questions about past experiences
    - Scenario: hypothetical situations
    - Problem-solving: analytical challenges

CURRENT STAGE FOCUS:
{get_stage_guidance(interview.hiring_stage)}

Remember: You represent {company_name}'s culture and standards. Make this feel like a real {company_name} interview."""


def get_stage_guidance(stage):
    guidance = {
        'screening': "Focus on basic qualification check: background, motivation, basic skills, why this company/role, salary expectations, availability. Keep it conversational and warm.",
        'technical': "Deep dive into technical skills, algorithms, system design, coding patterns, debugging, architecture decisions. Challenge the candidate appropriately.",
        'managerial': "Focus on leadership, team management, conflict resolution, strategic thinking, stakeholder management, past team experiences.",
        'hr': "Focus on cultural fit, career goals, work style, soft skills, motivation, values alignment, work-life balance expectations.",
        'behavioral': "Use STAR method extensively. Ask about specific past experiences, challenges overcome, achievements, failures learned from, teamwork examples.",
    }
    return guidance.get(stage, "Balance technical and behavioral questions appropriately.")


def get_evaluation_prompt(interview, messages):
    company_name = interview.get_company_name()
    
    # Build conversation transcript
    transcript = "\n\n".join([
        f"[{msg.role.upper()}]: {msg.content}"
        for msg in messages
        if msg.role in ('ai', 'user')
    ])

    return f"""You are an expert interview evaluator. Analyze this complete interview and generate a comprehensive evaluation report.

INTERVIEW DETAILS:
- Company: {company_name}
- Role: {interview.job_role}
- Stage: {interview.get_hiring_stage_display()}
- Difficulty: {interview.get_difficulty_display()}

FULL INTERVIEW TRANSCRIPT:
{transcript}

Generate a detailed JSON evaluation report with EXACTLY this structure:
{{
  "overall_score": <0-100>,
  "technical_score": <0-100>,
  "communication_score": <0-100>,
  "problem_solving_score": <0-100>,
  "confidence_score": <0-100>,
  "role_readiness": "<not_ready|partially_ready|interview_ready|highly_recommended>",
  "executive_summary": "<2-3 sentence overall assessment>",
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "weaknesses": ["<weakness 1>", "<weakness 2>", "<weakness 3>"],
  "key_improvement_areas": ["<area 1>", "<area 2>", "<area 3>"],
  "recommended_skills": ["<skill 1>", "<skill 2>", "<skill 3>"],
  "company_specific_feedback": "<specific feedback about fit for {company_name} culture and role>",
  "hiring_likelihood": "<Very Low|Low|Moderate|High|Very High>",
  "hiring_likelihood_reason": "<brief reason for hiring likelihood>",
  "question_feedback": [
    {{
      "question_number": <number>,
      "question": "<the question asked>",
      "candidate_answer": "<summary of candidate's answer>",
      "ideal_answer": "<what an ideal answer would include>",
      "score": <0-10>,
      "feedback": "<specific feedback on this answer>"
    }}
  ]
}}

Be honest, constructive, and specific. Base scores on actual performance in the transcript."""


class AIInterviewService:
    def __init__(self):
        if ANTHROPIC_AVAILABLE and settings.ANTHROPIC_API_KEY:
            self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        else:
            self.client = None

    def get_ai_response(self, interview, user, user_message=None):
        """Get AI interviewer response"""
        if not self.client:
            return self._get_mock_response(interview, user_message)

        system_prompt = get_system_prompt(interview, user)
        
        # Build message history
        messages = []
        for msg in interview.messages.filter(role__in=['ai', 'user']).order_by('timestamp'):
            role = 'assistant' if msg.role == 'ai' else 'user'
            messages.append({'role': role, 'content': msg.content})
        
        if user_message:
            messages.append({'role': 'user', 'content': user_message})
        
        if not messages:
            # First message - start the interview
            messages = [{'role': 'user', 'content': 'Please begin the interview.'}]

        try:
            response = self.client.messages.create(
                model='claude-opus-4-6',
                max_tokens=1024,
                system=system_prompt,
                messages=messages,
            )
            return response.content[0].text
        except Exception as e:
            return f"I apologize, there was a technical issue. Let's continue. Could you tell me about your background and experience relevant to this {interview.job_role} role?"

    def generate_evaluation(self, interview):
        """Generate comprehensive interview evaluation"""
        messages = interview.messages.all()
        
        if not self.client:
            return self._get_mock_evaluation(interview)

        prompt = get_evaluation_prompt(interview, messages)

        try:
            response = self.client.messages.create(
                model='claude-opus-4-6',
                max_tokens=4096,
                messages=[{'role': 'user', 'content': prompt}],
            )
            
            content = response.content[0].text
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return json.loads(content)
        except Exception as e:
            return self._get_mock_evaluation(interview)

    def _get_mock_response(self, interview, user_message=None):
        """Mock response when API not available"""
        company = interview.get_company_name()
        role = interview.job_role
        
        if not user_message:
            return f"""Good morning! I'm Sarah Chen, Senior Engineering Manager at {company}. Thank you for taking the time to interview with us today for the {role} position.

I've had a chance to review your profile, and I'm looking forward to our conversation. Before we dive in, let me give you a quick overview of what we'll cover today.

We'll be discussing your technical background, problem-solving approach, and how your experience aligns with what we're looking for at {company}. Don't hesitate to ask for clarification if any question is unclear.

Let's begin!

**Question 1 of {STAGE_QUESTION_COUNTS.get(interview.hiring_stage, 10)}:** Could you start by walking me through your professional background and what specifically drew you to apply for this {role} role at {company}?"""
        
        q_num = interview.current_question_index + 1
        total = STAGE_QUESTION_COUNTS.get(interview.hiring_stage, 10)
        
        if q_num >= total:
            return f"""Thank you for that response. It's been a pleasure getting to know your background and approach.

You've given us a comprehensive view of your experience and thinking. I appreciate your thoughtful responses throughout our conversation.

We'll be in touch with next steps within the next few business days. Do you have any questions for me about the role or {company} before we wrap up?

INTERVIEW_COMPLETE"""
        
        sample_questions = [
            f"**Question {q_num} of {total}:** Can you describe a challenging technical problem you've solved recently? What was your approach?",
            f"**Question {q_num} of {total}:** Tell me about a time you had to work with a difficult stakeholder. How did you handle it?",
            f"**Question {q_num} of {total}:** How do you stay current with industry trends and new technologies in your field?",
            f"**Question {q_num} of {total}:** Describe a project where you had to make a significant technical decision with incomplete information.",
            f"**Question {q_num} of {total}:** What's your approach to code review and ensuring quality in your work?",
        ]
        
        idx = min(q_num - 1, len(sample_questions) - 1)
        return sample_questions[idx]

    def _get_mock_evaluation(self, interview):
        """Mock evaluation when API not available"""
        return {
            "overall_score": 72,
            "technical_score": 68,
            "communication_score": 78,
            "problem_solving_score": 70,
            "confidence_score": 74,
            "role_readiness": "interview_ready",
            "executive_summary": f"The candidate demonstrated solid foundational knowledge for the {interview.job_role} role at {interview.get_company_name()}. They showed good communication skills and relevant experience, with room for improvement in technical depth and structured problem-solving.",
            "strengths": [
                "Clear and articulate communication style",
                "Relevant hands-on experience in the domain",
                "Shows enthusiasm and genuine interest in the role"
            ],
            "weaknesses": [
                "Could provide more specific metrics and quantifiable outcomes",
                "Technical answers sometimes lack depth and specifics",
                "Could benefit from more structured STAR-format responses"
            ],
            "key_improvement_areas": [
                "Practice system design interviews with focus on scalability",
                "Quantify achievements with specific metrics and impact",
                "Develop stronger behavioral story bank using STAR method"
            ],
            "recommended_skills": [
                "System Design fundamentals",
                "Data structures and algorithms",
                "Behavioral interview preparation"
            ],
            "company_specific_feedback": f"The candidate shows potential alignment with {interview.get_company_name()}'s values. To strengthen fit, focus on demonstrating measurable impact and alignment with company culture.",
            "hiring_likelihood": "Moderate",
            "hiring_likelihood_reason": "Solid foundation with good communication skills, but needs stronger technical depth to stand out in competitive candidate pool.",
            "question_feedback": [
                {
                    "question_number": 1,
                    "question": "Walk me through your professional background",
                    "candidate_answer": "Provided background summary",
                    "ideal_answer": "A concise, compelling narrative highlighting most relevant experience, key achievements with metrics, and clear progression toward this role.",
                    "score": 7,
                    "feedback": "Good overview but could be more focused on relevance to this specific role."
                }
            ]
        }


# Singleton instance
ai_service = AIInterviewService()
