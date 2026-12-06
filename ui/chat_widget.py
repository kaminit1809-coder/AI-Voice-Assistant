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
import subprocess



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

        if any(phrase in command for phrase in [
            "open youtube",
            "youtube kholo",
            "youtube खोलो",
            "youtube open karo",
            "youtube chalao",
            "youtube khol do"
        ]):
            try:
                opened = webbrowser.open("https://www.youtube.com")

                if opened:
                    response = "YouTube opened successfully! 😊"
                else:
                    response = "Sorry, YouTube could not be opened. Please try again."

            except Exception as e:
                response = f"Error opening YouTube: {e}"

            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open google",
            "google kholo",
            "google खोलो",
            "google open karo",
            "google khol do"
        ]):
            try:
                opened = webbrowser.open("https://www.google.com")

                if opened:
                    response = "Google opened successfully! 😊"
                else:
                    response = "Sorry, Google could not be opened. Please try again."
            except Exception as e:
                response = f"Error opening Google: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open gmail",
            "gmail kholo",
            "gmail खोलो",
            "gmail open karo",
            "gmail khol do"
        ]):
            try:
                opened = webbrowser.open("https://mail.google.com")

                if opened:
                    response = "Gmail opened successfully! 😊"
                else:
                    response = "Sorry, Gmail could not be opened. Please try again."
            except Exception as e:
                response = f"Error opening Gmail: {e}"
            self.add_command_response(message, response)
            return

        if any(phrase in command for phrase in [
            "open whatsapp",
            "whatsapp kholo",
            "whatsapp खोलो",
            "whatsapp open karo",
            "whatsapp khol do"
        ]):
            try:
                opened = webbrowser.open("https://web.whatsapp.com")
                if opened:
                    response = "WhatsApp Web opened successfully! 😊"
                else:
                    response = "Sorry, WhatsApp Web could not be opened. Please try again."
            except Exception as e:
                response = f"Error opening WhatsApp Web: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in[ 
            "open instagram",
            "instagram kholo", 
            "instagram खोलो",
            "instagram open karo",
            "instagram khol do"
        ]):
            try:
                opened = webbrowser.open("https://www.instagram.com")
                if opened:
                    response = "Instagram opened successfully! 😊"
                else:
                    response = "Sorry, Instagram could not be opened. Please try again."
            except Exception as e:
                response = f"Error opening Instagram: {e}"
            self.add_command_response(message, response)
            return

        if any(phrase in command for phrase in [
            "open facebook",
            "facebook kholo", 
            "facebook खोलो",
            "facebook open karo",
            "facebook khol do"
        ]):
            try:
                opened = webbrowser.open("https://www.facebook.com")
                if opened:
                    response = "Facebook opened successfully! 😊"
                else:
                    response = "Sorry, Facebook could not be opened. Please try again."
            except Exception as e:
                response = f"Error opening Facebook: {e}"
            self.add_command_response(message, response)
            return

        if any(phrase in command for phrase in [
            "open chrome",
            "chrome kholo",
            "chrome खोलो",
            "chrome open karo",
            "chrome khol do"
        ]):
            try:
                chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

                if not os.path.exists(chrome_path):
                    chrome_path = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"

                if os.path.exists(chrome_path):
                    subprocess.Popen([chrome_path, "https://www.google.com"])
                    response = "Chrome opened successfully! 😊"
                else:
                    response = "Chrome is not installed at the expected location."

            except Exception as e:
                response = f"Error opening Chrome: {e}"

            self.add_command_response(message, response)
            return
   
        if any(phrase in command for phrase in [
            "open chatgpt",
            "chatgpt kholo", 
            "chatgpt खोलो",
            "chatgpt open karo",
            "chatgpt khol do"
        ]):
            try:
                opened = webbrowser.open("https://chatgpt.com")
                if opened:
                    response = "ChatGPT opened successfully! 😊"
                else:
                    response = "Sorry, ChatGPT could not be opened. Please try again."
            except Exception as e:
                response = f"Error opening ChatGPT: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open notepad",
            "notepad kholo",
            "notepad खोलो",
            "notepad open karo",
            "notepad khol do"
        ]):
            try:
                subprocess.Popen("notepad.exe")
                response = "Notepad opened successfully! 😊"

            except Exception as e:
                response = f"Error opening Notepad: {e}"

            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open calculator",
            "calculator kholo", 
            "calculator खोलो",
            "calculator open karo",
            "calculator khol do"
        ]):
            try:
                subprocess.Popen("calc.exe")
                response = "Calculator opened successfully! 😊"
            except Exception as e:
                response = f"Error opening Calculator: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open paint",
            "paint kholo", 
            "paint खोलो",
            "paint open karo",
            "paint khol do"
        ]):
            try:
                subprocess.Popen("mspaint.exe")
                response = "Paint opened successfully! 😊"
            except Exception as e:
                response = f"Error opening Paint: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open file explorer", 
            "file explorer kholo", 
            "file explorer खोलो",
            "file explorer open karo",
            "file explorer khol do"
        ]):
            try:
                subprocess.Popen("explorer.exe")
                response = "File Explorer opened successfully! 😊"
            except Exception as e:
                response = f"Error opening File Explorer: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "what is the time",
            "tell me the time",
            "time batao",
            "abhi kitne baje hain",
            "abhi kitne baje hain?",
            "abhi ka time kya hai",
        ]):
            try:
                current_time = datetime.now().strftime("%I:%M %p")
                response = f"Current time is {current_time} ⏰"
            except Exception as e:
                response = f"Error getting time: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "today's date",
            "todays date",
            "what is the date",
            "tell me the date",
            "date batao",
            "aaj ki date",
            "aaj ka date",
            "aaj ki tareekh",
        ]):
            try:
                current_date = datetime.now().strftime("%d-%m-%Y")
                response = f"Today's date is {current_date} 📅"
            except Exception as e:
                response = f"Error getting date: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open camera",
            "camera kholo",
            "camera खोलो",
            "camera khol do"
        ]):
            try:
                subprocess.Popen(
                    "start microsoft.windows.camera:",
                    shell=True,
                )
                response = "Camera opened successfully! 📷"
            except Exception as e:
                response = f"Error opening Camera: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open settings",
            "settings kholo",
            "settings खोलो",
            "settings khol do"
        ]):
            try:
                subprocess.Popen("start ms-settings:", shell=True)
                response = "Windows Settings opened successfully! ⚙️"
            except Exception as e:
                response = f"Error opening Settings: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open downloads",
            "open download folder",
            "download folder",
            "downloads folder",
            "downloads kholo",
            "download kholo",
            "download खोलो",
            "downloads khol do"
        ]):
            downloads_path = os.path.join(
                os.path.expanduser("~"),
                "Downloads"
            )

            try:
                subprocess.Popen(["explorer.exe", downloads_path])
                response = "Downloads folder opened successfully! 📂"
            except Exception as e:
                response = f"Error opening Downloads folder: {e}"
            self.add_command_response(message, response)
            return
        if any(phrase in command for phrase in [
            "open documents",
            "open document folder",
            "documents folder",
            "documents kholo",
            "documents खोलो",
            "documents khol do"
        ]):
            documents_path = os.path.join(
                os.path.expanduser("~"),
                "Documents"
            )

            try:
                subprocess.Popen(["explorer.exe", documents_path])
                response = "Documents folder opened successfully! 📁"
            except Exception as e:
                response = f"Error opening Documents folder: {e}"
            self.add_command_response(message, response)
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
    def add_command_response(self, user_message, response):
        chat_id = self.assistant.conversation.current_chat_id

        # Save user message
        self.assistant.conversation.add_message(
            "user",
            user_message
        )

        messages = self.assistant.conversation.get_messages(chat_id)

        self.add_message(
            user_message,
            "user",
            len(messages) - 1
        )
   
        # Save assistant response
        self.assistant.conversation.add_message(
            "assistant",
            response
        )

        messages = self.assistant.conversation.get_messages(chat_id)

        self.add_message(
            response,
            "assistant",
            len(messages) - 1
        )

        self.history_updated.emit()
        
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