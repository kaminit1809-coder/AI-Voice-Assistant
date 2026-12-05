import json
from pathlib import Path
from uuid import uuid4

from config.settings import load_settings


class ConversationManager:

    def __init__(self):
        self.history_file = (
            Path(__file__).resolve().parent
            / "chat_history.json"
        )

        self.conversations = {}
        self.current_chat_id = None
        self.folders = [
            "Study",
            "Projects",
            "Personal",
            "Work"
        ]

        self.load_history()

        if not self.conversations:
            self.create_new_chat()
        else:
            self.current_chat_id = next(
                reversed(self.conversations)
            )

    def create_new_chat(self):
        chat_id = str(uuid4())

        self.conversations[chat_id] = {
            "title": "New Chat",
            "messages": [],
            "category": "Personal"
        }

        self.current_chat_id = chat_id
        self.save_history()

        return chat_id
    def import_chat(self, chat_data):
        messages = chat_data.get("messages", [])

        # Check for duplicate chat
        for existing_chat in self.conversations.values():
            if messages and existing_chat.get("messages", []) == messages:
                return None
        chat_id = str(uuid4())

        self.conversations[chat_id] = {
            "title": chat_data.get("title", "Imported Chat"),
            "messages": chat_data.get("messages", []),
            "category": "Personal",
            "pinned": False,
            "archived": False
        }

        self.current_chat_id = chat_id
        self.save_history()

        return chat_id

    def add_message(self, role, content):
        if self.current_chat_id is None:
            self.create_new_chat()

        chat = self.conversations[self.current_chat_id]

        chat["messages"].append({
            "role": role,
            "content": content
        })

        # Use the first user message as the chat title
        if role == "user" and chat["title"] == "New Chat":
            chat["title"] = content[:35]

        self.save_history()

    
    def get_messages(self, chat_id=None):
        # Agar chat_id nahi diya, to current chat use karo
        if chat_id is None:
           chat_id = self.current_chat_id

        # Agar chat available nahi hai
        if chat_id is None:
           return []

        # Selected chat ke messages return karo
        chat = self.conversations.get(chat_id)

        if chat is None:
           return []

        return chat["messages"].copy()

    def get_all_chats(self):
        return [
            {
                "id": chat_id,
                "title": chat["title"],
                "pinned": chat.get("pinned", False),
                "archived": chat.get("archived", False),
                "category": chat.get("category", "Personal")
            }
            for chat_id, chat in self.conversations.items()
        ]
    def export_current_chat(self):
        return self.get_messages()
    
    def export_chat(self, chat_id):
        if chat_id not in self.conversations:
            return None

        return self.conversations[chat_id].get("messages", [])

    def switch_chat(self, chat_id):
        if chat_id in self.conversations:
            self.current_chat_id = chat_id
            return True

        return False
    def toggle_pin_chat(self, chat_id):
        if chat_id not in self.conversations:
            return False

        chat = self.conversations[chat_id]

        chat["pinned"] = not chat.get("pinned", False)

        self.save_history()

        return chat["pinned"]
    def toggle_archive_chat(self, chat_id):
        if chat_id not in self.conversations:
            return False

        chat = self.conversations[chat_id]

        chat["archived"] = not chat.get("archived", False)

        self.save_history()

        return chat["archived"]
    def set_chat_category(self, chat_id, category):
        if chat_id not in self.conversations:
            return False

        if category not in self.folders:
             return False

        self.conversations[chat_id]["category"] = category

        self.save_history()
        return True
    def create_folder(self, folder_name):
        folder_name = folder_name.strip()

        if not folder_name:
            return False

        if folder_name in self.folders:
            return False

        self.folders.append(folder_name)
        self.save_history()
        return True
    def delete_folder(self, folder_name):
        if folder_name not in self.folders:
            return False

        default_folders = [
            "Study",
            "Projects",
            "Personal",
            "Work"
        ]

        if folder_name in default_folders:
            return False

        # Move chats to Personal category
        for chat in self.conversations.values():
            if chat.get("category") == folder_name:
                chat["category"] = "Personal"

        self.folders.remove(folder_name)

        self.save_history()
        return True
    
    def rename_folder(self, old_name, new_name):
        new_name = new_name.strip()

        if old_name not in self.folders:
            return False

        if old_name in ["Study", "Projects", "Personal", "Work"]:
             return False

        if not new_name or new_name in self.folders:
            return False

        # Rename folder in folder list
        index = self.folders.index(old_name)
        self.folders[index] = new_name

        # Update chats category
        for chat in self.conversations.values():
            if chat.get("category") == old_name:
                chat["category"] = new_name

        self.save_history()
        return True
    def get_folders(self):
        return self.folders
    
    def delete_chat(self, chat_id):
        # Check whether chat exists
        if chat_id not in self.conversations:
            return False

        # Delete selected chat
        del self.conversations[chat_id]

        # If the current chat was deleted
        if self.current_chat_id == chat_id:
            self.current_chat_id = None

            if self.conversations:
                self.current_chat_id = next(
                    reversed(self.conversations)
                )
            else:
                self.create_new_chat()
                return True

        self.save_history()
        return True
        
    def rename_chat(self, chat_id, new_title):
        if chat_id not in self.conversations:
            return False

        new_title = new_title.strip()

        if not new_title:
            return False

        self.conversations[chat_id]["title"] = new_title
        self.save_history()
        return True

    def clear_history(self):
        if self.current_chat_id is None:
            return

        self.conversations[self.current_chat_id][
            "messages"
        ].clear()

        self.conversations[self.current_chat_id][
            "title"
        ] = "New Chat"

        self.save_history()
    def load_history(self):
        try:
            with open(
                self.history_file,
                "r",
                encoding="utf-8"
            ) as file:
                data = json.load(file)

            # New JSON format
            if "conversations" in data:
                self.conversations = data.get(
                    "conversations", {}
                )
                self.folders = data.get(
                    "folders",
                    ["Study", "Projects", "Personal", "Work"]
                )

            # Old JSON format
            else:
                self.conversations = data
                self.folders = [
                    "Study",
                    "Projects",
                    "Personal",
                    "Work"
                ]

        except FileNotFoundError:
            self.conversations = {}

        except (json.JSONDecodeError, OSError) as error:
            print("History load error:", error)
            self.conversations = {}

    def save_history(self):
        try:
            data = {
                "conversations": self.conversations,
                "folders": self.folders
            }

            with open(
                self.history_file,
                "w",
                encoding="utf-8"
            ) as file:
                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

        except OSError as error:
            print("History save error:", error)
    def restore_backup_data(self, backup_data):
        if not isinstance(backup_data, dict):
            raise ValueError("Invalid backup file.")

        conversations = backup_data.get("conversations")
        folders = backup_data.get("folders")

        if not isinstance(conversations, dict):
            raise ValueError("Invalid conversations data.")

        if not isinstance(folders, list):
            raise ValueError("Invalid folders data.")

        self.conversations = conversations
        self.folders = folders

        self.current_chat_id = (
            next(reversed(self.conversations), None)
            if self.conversations else None
        )

        self.save_history()
    def get_backup_data(self):
        return {
            "conversations": self.conversations,
            "folders": self.folders
        }
    def get_chat_statistics(self):
        total_chats = len(self.conversations)
        total_messages = 0
        user_messages = 0
        ai_responses = 0
        archived_chats = 0

        for chat in self.conversations.values():
            messages = chat.get("messages", [])

            total_messages += len(messages)

            if chat.get("archived", False):
                archived_chats += 1

            for message in messages:
                role = message.get(
                    "role",
                    message.get("sender", "")
                )

                if role == "user":
                    user_messages += 1
                elif role == "assistant":
                    ai_responses += 1

        return {
            "total_chats": total_chats,
            "total_messages": total_messages,
            "user_messages": user_messages,
            "ai_responses": ai_responses,
            "archived_chats": archived_chats,
            "total_folders": len(self.folders)
        }

    