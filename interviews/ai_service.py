"""
AI Interview Service
Handles all Claude API interactions for Hireon.
"""

import json
import re
import random

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

from django.conf import settings


# ================================
# CONSTANTS
# ================================

STAGE_QUESTION_COUNTS = {
    'screening': 8,
    'technical': 12,
    'managerial': 10,
    'hr': 8,
    'behavioral': 10,
}

COMPANY_PERSONAS = {
    'amazon': {
        'tone': 'data-driven, direct, and leadership-principles focused',
        'focus': 'Amazon Leadership Principles',
        'style': 'STAR method, metrics-oriented',
    },
    'google': {
        'tone': 'analytical and innovation-focused',
        'focus': 'problem-solving and scalability',
        'style': 'structured thinking',
    },
    'microsoft': {
        'tone': 'growth mindset and collaborative',
        'focus': 'technical excellence and empathy',
        'style': 'product thinking',
    },
    'startup': {
        'tone': 'fast-paced and entrepreneurial',
        'focus': 'ownership and adaptability',
        'style': 'practical execution',
    },
}

DEFAULT_PERSONA = {
    'tone': 'professional',
    'focus': 'skills and problem-solving',
    'style': 'structured questions',
}


# ================================
# HELPERS
# ================================

def get_stage_guidance(stage):
    return {
        'screening': "Basic qualification and motivation check.",
        'technical': "Deep technical and problem-solving focus.",
        'managerial': "Leadership and decision-making.",
        'hr': "Culture fit and goals.",
        'behavioral': "STAR-based past experiences.",
    }.get(stage, "General interview")


def get_system_prompt(interview, user):
    persona = COMPANY_PERSONAS.get(interview.company, DEFAULT_PERSONA)
    total_questions = STAGE_QUESTION_COUNTS.get(interview.hiring_stage, 10)

    return f"""
You are an interviewer at {interview.get_company_display()}.

Role: {interview.job_role}
Stage: {interview.get_hiring_stage_display()}
Difficulty: {interview.get_difficulty_display()}

Candidate:
- Name: {user.get_full_name()}
- Experience: {user.years_of_experience} years
- Skills: {user.get_skills_list()}

Guidelines:
- Ask exactly {total_questions} questions
- One question at a time
- Be concise
- Maintain {persona['tone']} tone

Start with an introduction and first question.
"""


def get_evaluation_prompt(interview, messages):
    transcript = "\n".join(
        f"{m.role.upper()}: {m.content}" for m in messages
    )

    return f"""
Evaluate this interview:

{transcript}

Return ONLY JSON:
{{
  "overall_score": 0-100,
  "strengths": [],
  "weaknesses": [],
  "summary": ""
}}
"""


# ================================
# MAIN SERVICE
# ================================

class AIInterviewService:

    def __init__(self):
        api_key = getattr(settings, 'ANTHROPIC_API_KEY', None)
        if ANTHROPIC_AVAILABLE and api_key:
            self.client = anthropic.Anthropic(api_key=api_key)
        else:
            self.client = None

    # ================================
    # MAIN CHAT FLOW
    # ================================

    def get_ai_response(self, interview, user, user_message=None):

        # 👉 fallback if API not available
        if not self.client:
            return self._get_mock_response(interview, user_message)

        system_prompt = get_system_prompt(interview, user)

        history = []
        for msg in interview.messages.all().order_by('timestamp'):
            role = 'assistant' if msg.role == 'ai' else 'user'
            history.append({'role': role, 'content': msg.content})

        if user_message:
            history.append({'role': 'user', 'content': user_message})

        try:
            response = self.client.messages.create(
                model='claude-opus-4-5',
                max_tokens=1000,
                system=system_prompt,
                messages=history,
            )
            return response.content[0].text

        except Exception as e:
            print("AI Error:", e)
            return self._get_mock_response(interview, user_message)

    # ================================
    # EVALUATION
    # ================================

    def generate_evaluation(self, interview):

        if not self.client:
            return self._get_mock_evaluation()

        messages = interview.messages.all().order_by('timestamp')
        prompt = get_evaluation_prompt(interview, messages)

        try:
            response = self.client.messages.create(
                model='claude-opus-4-5',
                max_tokens=2000,
                messages=[{'role': 'user', 'content': prompt}],
            )

            content = response.content[0].text
            return json.loads(re.search(r'\{.*\}', content, re.DOTALL).group())

        except Exception as e:
            print("Eval Error:", e)
            return self._get_mock_evaluation()

    # ================================
    # MOCK (fallback)
    # ================================

    def _get_mock_response(self, interview, user_message=None):

        q_num = getattr(interview, "current_question_index", 0) + 1
        total = STAGE_QUESTION_COUNTS.get(interview.hiring_stage, 10)

        if not user_message:
            return "Hi, let's begin. Tell me about yourself."

        if q_num >= total:
            return "Thanks, that concludes our interview.\n\nINTERVIEW_COMPLETE"

        questions = [
            "Tell me about a challenging project.",
            "Describe a failure and what you learned.",
            "Explain a technical concept simply.",
            "How do you handle deadlines?",
            "What are your strengths?",
        ]

        return random.choice(questions)

    def _get_mock_evaluation(self):
        return {
            "overall_score": 75,
            "strengths": ["Communication", "Clarity"],
            "weaknesses": ["Depth", "Examples"],
            "summary": "Good candidate with improvement areas."
        }


# ================================
# ✅ CRITICAL FIX (YOUR ERROR)
# ================================

ai_service = AIInterviewService()