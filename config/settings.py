import json
from pathlib import Path

SETTINGS_FILE = Path(__file__).with_name("user_settings.json")

DEFAULT_SETTINGS = {
    "theme": "Dark",
    "voice": "Default",
    "voice_responses": True,
    "ai_provider": "Ollama (Local AI)",

    # AI Configuration
    "ai_model": "llama3.2:3b",
    "temperature": 0.7,
    "response_length": "Medium"
}


def load_settings():
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
                saved_settings = json.load(file)

            settings = DEFAULT_SETTINGS.copy()
            settings.update(saved_settings)
            return settings

        except (json.JSONDecodeError, OSError):
            pass

    return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)

