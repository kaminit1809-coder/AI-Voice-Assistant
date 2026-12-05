import os

from PySide6.QtWidgets import (
    QLabel,
    QWidget,
    QVBoxLayout,
    QScrollArea,
    QMessageBox,
    QFileDialog,
    QInputDialog,
)
from PySide6.QtCore import Signal, Qt
import webbrowser
import re
import subprocess
import datetime


from ui.message_bubble import MessageBubble
from ui.input_box import InputBox
from ui.top_bar import TopBar
from core.assistant import Assistant
from core.worker import AIWorker
from voice.text_to_speech import TextToSpeech
from config.settings import load_settings
from datetime import datetime

class ChatWidget(QWidget):



    history_updated = Signal()

    def __init__(self):
        super().__init__()
        print("ChatWidget loaded!")

        # Assistant
        self.assistant = Assistant()
        self.tts = TextToSpeech()
        settings = load_settings()
        self.voice_enabled = True
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Top bar
        self.top_bar = TopBar()
        self.top_bar.export_requested.connect(
            self.export_conversation
        )
        main_layout.addWidget(self.top_bar)

       # Connect Voice ON/OFF button
        self.top_bar.voice_toggled.connect(self.toggle_voice)

        # Chat area
        self.chat_area = QScrollArea()
        self.chat_area.setWidgetResizable(True)
        self.chat_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOn
        )
        self.chat_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.chat_container = QWidget()
        self.chat_layout = QVBoxLayout(self.chat_container)
        self.chat_layout.addStretch()

        # AI Typing Indicator
        self.typing_label = QLabel("🤖 AI is thinking...")
        self.typing_label.setStyleSheet("""
            color: #888888;
            font-size: 13px;
            padding: 8px;
        """)
        self.typing_label.hide()

        self.chat_layout.insertWidget(
            self.chat_layout.count() - 1,
            self.typing_label
        )

        self.chat_area.setWidget(self.chat_container)
        main_layout.addWidget(self.chat_area)

        self.top_bar.settings_saved.connect(
            self.apply_theme
        )

        self.apply_theme()

        
        # Load saved conversation
        saved_messages = self.assistant.conversation.get_messages()

        if saved_messages:
            for index, message in enumerate(saved_messages):
                self.add_message(
                    message["content"],
                    message["role"],
                    index
                )
        else:
            self.add_message(
                "Hello! 👋 How can I help you today?",
                "assistant"
            )

        # Input area
        self.input_box = InputBox()
        self.input_box.stop_requested.connect(self.stop_generation)
        self.top_bar.settings_saved.connect(
            self.input_box.apply_theme
        )
        self.input_box.message_sent.connect(
            self.handle_message
        )
        main_layout.addWidget(self.input_box)
        # Apply Dark/Light Theme
    def apply_theme(self):
        settings = load_settings()
        theme = settings.get("theme", "Dark")

        if theme == "Light":
            self.chat_area.setStyleSheet("""
                QScrollArea {
                    background-color: #f5f5f5;
                    border: none;
                }
                QWidget {
                    background-color: #f5f5f5;
                    color: #222222;
                }
            """)
            self.chat_container.setStyleSheet("""
                QWidget {
                    background-color: #f5f5f5;
                }
            """)
        else:
            self.chat_area.setStyleSheet("""
                QScrollArea {
                    background-color: #1e1e1e;
                    border: none;
                }
                QWidget {
                    background-color: #1e1e1e;
                    color: #ffffff;
                }
            """)
            self.chat_container.setStyleSheet("""
                QWidget {
                    background-color: #1e1e1e;
                }
            """)


        # Update existing message bubbles
        for index in range(self.chat_layout.count()):
            item = self.chat_layout.itemAt(index)
            widget = item.widget()

            if isinstance(widget, MessageBubble):
                widget.apply_theme()

    # Add message
    def add_message(self, message, sender, message_index=None):
        bubble = MessageBubble(message, sender, message_index)

        if sender == "assistant":
            bubble.regenerate_requested.connect(
                self.regenerate_response
            )

        elif sender == "user":
            bubble.edit_requested.connect(self.edit_message)
            bubble.delete_requested.connect(self.delete_message)

        index = self.chat_layout.indexOf(self.typing_label)
        self.chat_layout.insertWidget(index, bubble)

        from PySide6.QtCore import QTimer

        QTimer.singleShot(100, self.scroll_to_bottom)

    def scroll_to_bottom(self):
        from PySide6.QtCore import QTimer

        self.chat_layout.activate()

        QTimer.singleShot(
            100,
            lambda: self.chat_area.verticalScrollBar().setValue(
                self.chat_area.verticalScrollBar().maximum()
            )
        )
    # Handle user message 
    def handle_message(self, message):
        if not message.strip():
           return
        command = message.lower().strip()

        if command in ["open youtube", "youtube kholo", "youtube खोलो"]:
            webbrowser.open("https://www.youtube.com")
            self.add_message("YouTube opened successfully! 😊", "assistant")
            return

        if command in ["open google", "google kholo", "google खोलो"]:
            webbrowser.open("https://www.google.com")
            self.add_message("Google opened successfully! 😊", "assistant")
            return
        if command in ["open gmail", "gmail kholo", "gmail खोलो"]:
            webbrowser.open("https://mail.google.com")
            self.add_message("Gmail opened successfully! 😊", "assistant")
            return

        if command in ["open whatsapp", "whatsapp kholo", "whatsapp खोलो"]:
            webbrowser.open("https://web.whatsapp.com")
            self.add_message("WhatsApp Web opened successfully! 😊", "assistant")
            return
        if command in ["open instagram", "instagram kholo", "instagram खोलो"]:
            webbrowser.open("https://www.instagram.com")
            self.add_message("Instagram opened successfully! 😊", "assistant")
            return

        if command in ["open facebook", "facebook kholo", "facebook खोलो"]:
            webbrowser.open("https://www.facebook.com")
            self.add_message("Facebook opened successfully! 😊", "assistant")
            return

        if command in ["open chrome", "chrome kholo", "chrome खोलो"]:
            webbrowser.open("https://www.google.com")
            self.add_message("Chrome browser opened website! 😊", "assistant")
            return

        if command in ["open chatgpt", "chatgpt kholo", "chatgpt खोलो"]:
            webbrowser.open("https://chatgpt.com")
            self.add_message("ChatGPT opened successfully! 😊", "assistant")
            return
        if command in ["open notepad", "notepad kholo", "notepad खोलो"]:
            subprocess.Popen("notepad.exe")
            self.add_message("Notepad opened successfully! 😊", "assistant")
            return
        if command in ["open calculator", "calculator kholo", "calculator खोलो"]:
            subprocess.Popen("calc.exe")
            self.add_message("Calculator opened successfully! 😊", "assistant")
            return
        if command in ["open paint", "paint kholo", "paint खोलो"]:
            subprocess.Popen("mspaint.exe")
            self.add_message("Paint opened successfully! 😊", "assistant")
            return
        if command in ["open file explorer", "file explorer kholo", "file explorer खोलो"]:
            subprocess.Popen("explorer.exe")
            self.add_message("File Explorer opened successfully! 😊", "assistant")
            return
        if command in [
            "what is the time",
            "tell me the time",
            "time batao",
            "abhi kitne baje hain"
        ]:
            current_time = datetime.now().strftime("%I:%M %p")
            self.add_message(
                f"Current time is {current_time} ⏰",
                "assistant"
            )
            return
        if any(phrase in command for phrase in [
            "today's date",
            "todays date",
            "what is the date",
            "tell me the date",
            "date batao",
            "aaj ki date",
            "aaj ka date"
        ]):
            current_date = datetime.now().strftime("%d-%m-%Y")
            self.add_message(
                f"Today's date is {current_date} 📅",
                "assistant"
            )
            return
        if command in [
            "open camera",
            "camera kholo",
            "camera खोलो"
        ]:
            subprocess.Popen(
                "start microsoft.windows.camera:",
                shell=True
            )
            self.add_message(
                "Camera opened successfully! 📷",
                "assistant"
            )
            return
        if command in [
            "open settings",
            "settings kholo",
            "settings खोलो"
        ]:
            subprocess.Popen("start ms-settings:", shell=True)
            self.add_message(
                "Windows Settings opened successfully! ⚙️",
                "assistant"
            )
            return
        if any(phrase in command for phrase in [
            "open downloads",
            "open download folder",
            "download folder",
            "downloads folder",
            "downloads kholo",
            "download kholo",
            "download खोलो"
        ]):
            downloads_path = os.path.join(
                os.path.expanduser("~"),
                "Downloads"
            )

            subprocess.Popen(["explorer.exe", downloads_path])

            self.add_message(
                "Downloads folder opened successfully! 📂",
                "assistant"
            )
            return
        if any(phrase in command for phrase in [
            "open documents",
            "open document folder",
            "documents folder",
            "documents kholo",
            "documents खोलो"
        ]):
            documents_path = os.path.join(
                os.path.expanduser("~"),
                "Documents"
            )

            subprocess.Popen(["explorer.exe", documents_path])

            self.add_message(
                "Documents folder opened successfully! 📁",
                "assistant"
            )
            return
        chat_id = self.assistant.conversation.current_chat_id

        messages = self.assistant.conversation.get_messages(chat_id)
        message_index = len(messages)

        self.add_message(message,"user",message_index)
        self.history_updated.emit()

        self.input_box.message_input.setEnabled(False)
        self.input_box.microphone_button.setEnabled(False)

        self.input_box.send_button.hide()
        self.input_box.stop_button.show()
        self.input_box.stop_button.setEnabled(True)

        self.typing_label.show()
        self.scroll_to_bottom()

        self.worker = AIWorker(message, self.assistant, chat_id)

        self.worker.response_ready.connect(self.show_ai_response)
        self.worker.error_occurred.connect(self.show_ai_error)
        self.worker.finished.connect(self.enable_input)

        self.worker.start()
        
    def toggle_voice(self, enabled):
        self.voice_enabled = enabled

        if enabled:
            print("Voice ON")
        else:
            print("Voice OFF")

    # Show AI response
    
    def show_ai_response(self, chat_id, response):
        current_chat_id = self.assistant.conversation.current_chat_id

        if chat_id != current_chat_id:
           return
        self.typing_label.hide()
        self.add_message(response, "assistant")
        from PySide6.QtCore import QTimer

        QTimer.singleShot(300, self.scroll_to_bottom)
        self.history_updated.emit()

        settings = load_settings()

        if self.voice_enabled and settings.get("voice_responses", True):

            selected_voice = settings.get(
                "voice",
                "Default Voice"
            )

            self.tts.speak(response, selected_voice)
            print("Selected Voice:", selected_voice)

    # Show error
    
    def show_ai_error(self, chat_id, error):
        current_chat_id = self.assistant.conversation.current_chat_id

        if chat_id != current_chat_id:
           return
        self.typing_label.hide()
        self.add_message(f"Sorry, an error occurred: {error}", "assistant")


    # Enable input after response
    def enable_input(self):
        self.input_box.setEnabled(True)

        self.input_box.stop_button.hide()
        self.input_box.stop_button.setEnabled(True)
        self.typing_label.setText("🤖 AI is thinking...")

        self.input_box.send_button.show()
        self.input_box.message_input.setFocus()
    def edit_message(self, message_index):
        if hasattr(self, "worker") and self.worker.isRunning():
            QMessageBox.information(
                self,
                "Please Wait",
                "Please wait until AI finishes responding."
            )
            return

        chat_id = self.assistant.conversation.current_chat_id

        messages = self.assistant.conversation.get_messages(chat_id)

        if message_index is None:
            return
        
        if message_index < 0:
            return

        if message_index >= len(messages):
            return

        if messages[message_index]["role"] != "user":
            return

        old_message = messages[message_index]["content"]

        new_message, ok = QInputDialog.getMultiLineText(
            self,
            "Edit Message",
            "Edit your message:",
            old_message
        )

        if not ok or not new_message.strip():
            return
        # Remove old message and all messages after it
        chat = self.assistant.conversation.conversations[chat_id]

        chat["messages"] = messages[:message_index]

        # Update chat title if the first message was edited
        if message_index == 0:
            chat["title"] = new_message.strip()[:35]

        self.assistant.conversation.save_history()

        # Refresh sidebar history
        self.history_updated.emit()
        # Refresh chat screen
        self.load_chat(chat_id)

        # Send edited message to AI
        self.handle_message(new_message.strip())
    def delete_message(self, message_index):
        if hasattr(self, "worker") and self.worker.isRunning():
            QMessageBox.information(self,"Please Wait","Please wait until AI finishes responding.")
            return
        chat_id = self.assistant.conversation.current_chat_id

        messages = self.assistant.conversation.get_messages(chat_id)

        if message_index is None or message_index < 0:
            return

        if message_index >= len(messages):
                return

        if messages[message_index]["role"] != "user":
            return

        reply = QMessageBox.question(
            self,
            "Delete Message",
            "Are you sure you want to delete this message and all messages after it?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        chat = self.assistant.conversation.conversations[chat_id]

        chat["messages"] = messages[:message_index]

        if not chat["messages"]:
            chat["title"] = "New Chat"
        elif message_index == 0:
            chat["title"] = chat["messages"][0]["content"][:35]

        self.assistant.conversation.save_history()

        self.load_chat(chat_id)

        self.history_updated.emit()
        
    def regenerate_response(self):

        chat_id = self.assistant.conversation.current_chat_id

        messages = self.assistant.conversation.get_messages(chat_id)

        if not messages or messages[-1]["role"] != "assistant":
            QMessageBox.information(
                self,
                "Regenerate",
                "No previous AI response to regenerate."
            )
            return

        # Remove the previous AI response from the visible chat
        for index in range(self.chat_layout.count() - 1, -1, -1):
            item = self.chat_layout.itemAt(index)
            widget = item.widget()

            if (
                isinstance(widget, MessageBubble)
                and widget.sender == "assistant"
            ):
                self.chat_layout.removeWidget(widget)
                widget.deleteLater()
                break

        # Disable input while regenerating
        self.input_box.message_input.setEnabled(False)
        self.input_box.microphone_button.setEnabled(False)
        self.input_box.send_button.hide()

        self.input_box.stop_button.show()
        self.input_box.stop_button.setEnabled(True)

        self.typing_label.setText("🤖 Regenerating response...")
        self.typing_label.show()

        self.scroll_to_bottom()

        # Start regeneration worker
        self.worker = AIWorker(
            "",
            self.assistant,
            chat_id,
            regenerate=True
        )

        self.worker.response_ready.connect(self.show_ai_response)
        self.worker.error_occurred.connect(self.show_ai_error)
        self.worker.finished.connect(self.enable_input)

        self.worker.start()

    # Stop AI Generation
    def stop_generation(self):
        if hasattr(self, "worker") and self.worker.isRunning():

            self.worker.stop()

            self.typing_label.setText("⏹ Stopping AI...")
            self.input_box.stop_button.setEnabled(False)

    # Load an existing conversation
    def load_chat(self, chat_id):
        # Switch to selected conversation
        success = self.assistant.conversation.switch_chat(chat_id)

        if not success:
           return
    # Remove old message widgets
        while self.chat_layout.count() > 0:
            item = self.chat_layout.takeAt(0)
            widget = item.widget()

            if widget is not None and widget is not self.typing_label:
                widget.deleteLater()

        # Restore typing indicator and stretch
        self.typing_label.hide()
        self.chat_layout.addWidget(self.typing_label)
        self.chat_layout.addStretch()

    # Load only the selected chat's messages
        messages = self.assistant.conversation.get_messages(chat_id)

        if messages:
            for index, message in enumerate(messages):
                self.add_message(
                    message["content"],
                    message["role"],
                    index
                )

        else:
            self.add_message(
                "Hello! 👋 How can I help you today?",
                "assistant"
            )

    # Reset input box
        self.input_box.setEnabled(True)
        self.input_box.message_input.clear()
        self.input_box.message_input.setFocus()

        self.input_box.stop_button.hide()
        self.input_box.send_button.show()
        self.input_box.microphone_button.setEnabled(True)

        self.history_updated.emit()


# New Chat
    def new_chat(self):
        print("New Chat button clicked!")

        self.assistant.conversation.create_new_chat()

        while self.chat_layout.count() > 0:
            item = self.chat_layout.takeAt(0)
            widget = item.widget()

            if widget is not None and widget is not self.typing_label:
                widget.deleteLater()

        self.typing_label.hide()
        self.chat_layout.addWidget(self.typing_label)
        self.chat_layout.addStretch()
        self.add_message(
            "Hello! 👋 How can I help you today?",
            "assistant"
        )

        self.input_box.setEnabled(True)
        self.input_box.message_input.clear()
        self.input_box.message_input.setFocus()

        self.input_box.stop_button.hide()
        self.input_box.send_button.show()
        self.input_box.microphone_button.setEnabled(True)

        self.history_updated.emit()

    # Clear Current Conversation
    def clear_conversation(self):
        reply = QMessageBox.question(
            self,
            "Clear Conversation",
            "Are you sure you want to clear this conversation?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.No:
            return
        self.assistant.conversation.clear_history()

        while self.chat_layout.count() > 0:
            item = self.chat_layout.takeAt(0)
            widget = item.widget()

            if widget is not None and widget is not self.typing_label:
                widget.deleteLater()

        self.typing_label.hide()
        self.chat_layout.addWidget(self.typing_label)
        self.chat_layout.addStretch()

        self.add_message(
            "Hello! 👋 How can I help you today?",
            "assistant"
        )

        self.input_box.setEnabled(True)
        self.input_box.message_input.clear()
        self.input_box.message_input.setFocus()

        self.history_updated.emit()

        print("Conversation cleared!")

        # Rename Current Chat
    def rename_chat(self):
        chat_id = self.assistant.conversation.current_chat_id

        if not chat_id:
            return

        chat = self.assistant.conversation.conversations.get(chat_id)

        if not chat:
            return

        old_title = chat["title"]

        new_title, ok = QInputDialog.getText(
            self,
            "Rename Chat",
            "Enter new chat name:",
            text=old_title
        )

        if not ok:
            return

        new_title = new_title.strip()

        if not new_title:
            QMessageBox.warning(
                self,
                "Rename Chat",
                "Chat name cannot be empty."
            )
            return

        chat["title"] = new_title
        self.assistant.conversation.save_history()
        self.history_updated.emit()

        print("Chat renamed successfully!")
        
        # Delete Selected Chat
    def delete_selected_chat(self):
        chat_id = self.assistant.conversation.current_chat_id

        if not chat_id:
            return

        reply = QMessageBox.question(
            self,
            "Delete Chat",
            "Are you sure you want to delete this chat?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.No:
            return

        self.assistant.conversation.delete_chat(chat_id)

        self.load_chat(
            self.assistant.conversation.current_chat_id
        )

        self.history_updated.emit()

        print("Chat deleted successfully!")

    # Export Current Conversation
    def export_conversation(self):
        messages = self.assistant.conversation.export_current_chat()

        if not messages:
            QMessageBox.information(
                self,
                "Export Chat",
                "There are no messages to export."
            )
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Chat",
            "conversation.txt",
            "Text Files (*.txt)"
        )

        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as file:
                for message in messages:
                    role = "You" if message["role"] == "user" else "Assistant"
                    file.write(f"{role}:\n{message['content']}\n\n")

            QMessageBox.information(
                self,
                "Export Chat",
                "Conversation exported successfully!"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
                )