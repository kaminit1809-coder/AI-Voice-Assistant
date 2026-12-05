
import requests
import json
import threading


class OllamaClient:

    def __init__(
        self,
        model="llama3.2:3b",
        temperature=0.7,
        response_length="Medium"
    ):
        self.url = "http://localhost:11434/api/chat"
        self.model = model
        self.temperature = temperature
        self.response_length = response_length

        self.stop_event = threading.Event()
        self.active_response = None

    def stop_generation(self):
        self.stop_event.set()

        if self.active_response is not None:
            self.active_response.close()

    def generate_response(self, messages):

        self.stop_event.clear()

        length_instructions = {
            "Short": "Give brief and direct answers.",
            "Medium": "Give balanced answers with useful details.",
            "Long": "Give detailed answers with explanations and examples."
        }

        system_message = {
            "role": "system",
            "content": length_instructions.get(
                self.response_length,
                length_instructions["Medium"]
            )
        }

        api_messages = [system_message] + messages

        try:
            with requests.post(
                self.url,
                json={
                    "model": self.model,
                    "messages": api_messages,
                    "stream": True,
                    "options": {
                        "temperature": self.temperature
                    }
                },
                stream=True,
                timeout=(10, 120)
            ) as response:

                self.active_response = response
                response.raise_for_status()

                full_response = ""

                for line in response.iter_lines():

                    if self.stop_event.is_set():
                        return ""

                    if not line:
                        continue

                    data = json.loads(line)

                    if data.get("done"):
                        break

                    content = data.get("message", {}).get("content", "")
                    full_response += content

                if self.stop_event.is_set():
                    return ""

                return full_response.strip()

        except requests.exceptions.RequestException as error:

            if self.stop_event.is_set():
                return ""

            return f"AI connection error: {error}"

        except Exception as error:

            if self.stop_event.is_set():
                return ""

            return f"AI error: {error}"

        finally:
            self.active_response = None
    def generate_title(self, message):

        prompt = (
            "Create a short, meaningful chat title "
            "based on this user message. "
            "Use 2 to 5 words only. "
            "Do not use quotes or explanations.\n\n"
            f"User message: {message}"
        )

        try:
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "stream": False,
                    "options": {
                        "temperature": 0.2
                    }
                },
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            title = data.get(
                "message", {}
            ).get("content", "").strip()

            title = title.strip('"\'').strip()

            if title:
                return title[:50]

            return None

        except Exception as error:
            print("Title generation error:", error)
            return None
