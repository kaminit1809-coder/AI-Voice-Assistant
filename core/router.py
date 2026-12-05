class Router:

    def route(self, user_input):
        user_input = user_input.lower().strip()

        if user_input.startswith("play "):
            return "youtube"

        elif user_input.startswith("open "):
            return "system"

        else:
            return "llm"