class PromptManager:

    SYSTEM_PROMPT = """
You are a helpful AI voice assistant.

Your name is Jarvis.

Rules:
- Give clear and simple answers.
- Keep responses concise for voice output.
- Be polite and friendly.
- If the user asks a technical question, explain it step by step.
"""

    @staticmethod
    def create_prompt(user_message):
        return f"""
{PromptManager.SYSTEM_PROMPT}

User:
{user_message}

Assistant:
"""