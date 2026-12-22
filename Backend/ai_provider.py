"""
AI provider selection for EduMaster application.

AI_PROVIDER=gemini (default) uses Google's Gemini API and requires GEMINI_API_KEY.
AI_PROVIDER=fake returns fixed sample data and needs no network or API key.
"""

import json
import logging
import os
import re

logger = logging.getLogger(__name__)

GEMINI_MODEL_NAME = 'gemini-1.5-flash'


def create_model():
    """Return the AI model selected by the AI_PROVIDER environment variable."""
    provider = os.getenv('AI_PROVIDER', 'gemini').strip().lower()

    if provider == 'gemini':
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            logger.error("GEMINI_API_KEY not found in environment variables!")
            raise ValueError("GEMINI_API_KEY environment variable is required")

        # Imported here so the fake provider never loads the Gemini SDK
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        return genai.GenerativeModel(GEMINI_MODEL_NAME)

    if provider == 'fake':
        logger.warning("AI_PROVIDER=fake: AI responses are fixed sample data")
        return FakeModel()

    raise ValueError(f"Unknown AI_PROVIDER '{provider}'. Use 'gemini' or 'fake'.")


class FakeResponse:
    """Mirrors the part of the Gemini response object the app uses."""

    def __init__(self, text):
        self.text = text


class FakeModel:
    """
    Offline stand-in for the Gemini model.

    Prompts are recognised by their opening words, because the rest of a prompt
    can contain student messages or uploaded text that mentions quizzes. If the
    prompts in ai_endpoints.py or content_generator.py are reworded, update the
    patterns here too.
    """

    def generate_content(self, prompt):
        prompt = prompt.strip()

        if prompt.startswith('You are an expert examination creator'):
            return FakeResponse(self._dynamic_quiz(prompt))
        if prompt.startswith('Based on the following content from slides/presentation'):
            return FakeResponse(self._content_quiz(prompt))
        if prompt.startswith('Based on the following educational content'):
            return FakeResponse(self._checkpoints())
        if prompt.startswith('Please provide a comprehensive summary'):
            return FakeResponse(self._summary())
        return FakeResponse(self._chat())

    @staticmethod
    def _dynamic_quiz(prompt):
        """Quiz for /generate-dynamic-quiz, whose prompt asks for options on every type."""
        count = int(re.search(r'- Number of questions: (\d+)', prompt).group(1))
        difficulty = re.search(r'- Difficulty: (.+)', prompt).group(1).strip()
        quiz_type = re.search(r'- Question type: (.+)', prompt).group(1).strip()

        questions = [_mcq_question(n, difficulty) for n in range(1, count + 1)]
        for question in questions:
            question['type'] = quiz_type
        return json.dumps({'questions': questions})

    @staticmethod
    def _content_quiz(prompt):
        """Quiz for /generate-quiz, which uses a separate prompt for theory questions."""
        request = re.search(
            r'create a quiz with (\d+) (open-ended theory|multiple-choice) questions', prompt
        )
        count = int(request.group(1))
        make_question = _theory_question if request.group(2) == 'open-ended theory' else _mcq_question
        # The format example comes after the uploaded text, so the last match is the real one
        difficulty = re.findall(r'"difficulty": "([^"]*)"', prompt)[-1]

        return json.dumps({
            'questions': [make_question(n, difficulty) for n in range(1, count + 1)]
        })

    @staticmethod
    def _checkpoints():
        rows = [
            ('Recall the Key Ideas', 'List the main concepts from the material.', 'reflection', 'easy', '5 minutes'),
            ('Apply a Concept', 'Use one concept from the material to solve a small problem.', 'application', 'medium', '10 minutes'),
            ('Compare and Analyse', 'Compare two ideas from the material and explain how they relate.', 'analysis', 'hard', '15 minutes'),
        ]
        return json.dumps({
            'checkpoints': [
                {
                    'id': number,
                    'title': title,
                    'description': description,
                    'type': checkpoint_type,
                    'difficulty': difficulty,
                    'estimated_time': estimated_time,
                }
                for number, (title, description, checkpoint_type, difficulty, estimated_time)
                in enumerate(rows, start=1)
            ]
        })

    @staticmethod
    def _summary():
        return (
            "## Sample Summary (offline mode)\n\n"
            "- **Key concept**: the main idea of the material.\n"
            "- **Definition**: a short explanation of an important term.\n"
            "- **Example**: a simple case that shows the idea in use.\n\n"
            "This is fixed sample text, not a summary of your file."
        )

    @staticmethod
    def _chat():
        return (
            "**Sample tutor reply (offline mode)**\n\n"
            "- Start with the definition of the key term.\n"
            "- Work through a small example.\n"
            "- Explain the idea in your own words.\n\n"
            "This is fixed sample text. Set `AI_PROVIDER=gemini` for real answers."
        )


def _mcq_question(number, difficulty):
    return {
        'question': f'Sample question {number}: which option is correct?',
        'type': 'mcq',
        'difficulty': difficulty,
        'options': ['A) Correct answer', 'B) Wrong answer', 'C) Wrong answer', 'D) Wrong answer'],
        'correct_answer': 'A',
        'explanation': 'Option A is always correct in offline mode.',
        'topic': 'Sample topic',
    }


def _theory_question(number, difficulty):
    return {
        'question': f'Sample question {number}: explain a key concept from the material.',
        'type': 'theory',
        'difficulty': difficulty,
        'answer_guidelines': 'Define the concept, explain why it matters and give an example.',
        'topic': 'Sample topic',
    }
