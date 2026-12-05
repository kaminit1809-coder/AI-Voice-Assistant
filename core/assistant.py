
from core.conversation_manager import ConversationManager
from llm.ollama_client import OllamaClient
from config.settings import load_settings


class Assistant:
    def __init__(self):
        self.name = "Voice Assistant AI"
        settings = load_settings()

        self.ollama = OllamaClient(
            model=settings["ai_model"],
            temperature=settings["temperature"],
            response_length=settings["response_length"]
        )
        self.conversation = ConversationManager()

    def get_response(self, message, chat_id=None):
        message = message.strip()

        if not message:
            return "Please enter a message."
        # Reload latest AI settings
        settings = load_settings()

        self.ollama.model = settings["ai_model"]
        self.ollama.temperature = settings["temperature"]
        self.ollama.response_length = settings["response_length"]

        # Capture the chat ID before generating the response
        if chat_id is None:
            chat_id = self.conversation.current_chat_id

        if chat_id not in self.conversation.conversations:
            return "This conversation no longer exists."

        # Save the user's message in the correct chat
        chat = self.conversation.conversations[chat_id]
        chat["messages"].append({
            "role": "user",
            "content": message
        })

        # Generate automatic chat title
        if chat["title"] == "New Chat":
            generated_title = self.ollama.generate_title(message)

            if generated_title:
                chat["title"] = generated_title
            else:
                chat["title"] = message[:35]
        self.conversation.save_history()

        # Generate response using this chat's context
        messages = chat["messages"][-10:].copy()
        response = self.ollama.generate_response(messages)

        # Save the response to the same chat, even if another chat is selected
        if chat_id in self.conversation.conversations:
            self.conversation.conversations[chat_id]["messages"].append({
                "role": "assistant",
                "content": response
            })
            self.conversation.save_history()

        return response
    
    def regenerate_response(self, chat_id=None):

        if chat_id is None:
            chat_id = self.conversation.current_chat_id

        if chat_id not in self.conversation.conversations:
            return "This conversation no longer exists."

        settings = load_settings()

        self.ollama.model = settings["ai_model"]
        self.ollama.temperature = settings["temperature"]
        self.ollama.response_length = settings["response_length"]

        chat = self.conversation.conversations[chat_id]
        messages = chat["messages"]

        if not messages or messages[-1]["role"] != "assistant":
            return "No previous AI response to regenerate."

        # Remove old assistant response from AI context
        context = messages[:-1].copy()

        response = self.ollama.generate_response(context)

        # Replace old response with new response
        if chat_id in self.conversation.conversations:
            chat["messages"][-1] = {
                "role": "assistant",
                "content": response
            }

            self.conversation.save_history()

        return response

    def clear_conversation(self):
        self.conversation.clear_history()
