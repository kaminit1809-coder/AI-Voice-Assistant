import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QMessageBox,
    QInputDialog,
    QFileDialog,
)

from config.settings import load_settings
from PySide6.QtCore import Qt
from ui.sidebar import Sidebar
from ui.chat_widget import ChatWidget


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        # Window settings
        self.setWindowTitle("Voice Assistant AI")
        self.resize(1200, 750)

        # Main container
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.setFixedWidth(280)
        main_layout.addWidget(self.sidebar)

        # Chat area
        self.chat_widget = ChatWidget()
        main_layout.addWidget(self.chat_widget, 1)

        # Conversation manager
        self.conversation = self.chat_widget.assistant.conversation

        # Show saved chat titles
        self.refresh_chats()

        # Refresh sidebar when history changes
        self.chat_widget.history_updated.connect(
            self.refresh_chats
        )
        self.chat_widget.top_bar.settings_saved.connect(
            self.apply_theme
        )

        # New Chat button
        self.sidebar.new_chat_button.clicked.connect(
            self.create_new_chat
        )

        # Open an old chat when clicked
        self.sidebar.chat_list.itemClicked.connect(
            self.open_selected_chat
        )
        # Delete Chat button
        self.sidebar.delete_chat_button.clicked.connect(
        self.delete_selected_chat
        )
        # Rename Chat button
        self.sidebar.rename_chat_button.clicked.connect(
            self.rename_selected_chat
        )
        self.sidebar.pin_chat_button.clicked.connect(
            self.pin_selected_chat
        )
        self.sidebar.archive_chat_button.clicked.connect(
            self.archive_selected_chat
        )
        self.sidebar.category_button.clicked.connect(
            self.change_chat_category
        )
        self.sidebar.move_chat_button.clicked.connect(
            self.move_chat_to_folder
        )
        self.sidebar.export_chat_button.clicked.connect(
            self.export_selected_chat
        )
        self.sidebar.import_chat_button.clicked.connect(
            self.import_chat
        )
        self.sidebar.backup_button.clicked.connect(
            self.backup_all_chats
        )
        self.sidebar.restore_button.clicked.connect(
            self.restore_all_chats
        )
        self.sidebar.statistics_button.clicked.connect(
            self.show_chat_statistics
        )
        self.sidebar.create_folder_button.clicked.connect(
            self.create_custom_folder
        )
        self.sidebar.delete_folder_button.clicked.connect(
            self.delete_custom_folder
        )
        self.sidebar.rename_folder_button.clicked.connect(
            self.rename_custom_folder
        )

        # Apply saved theme
        self.apply_theme()

        print("Chat history connected!")
    # Apply application theme
    def apply_theme(self):
        settings = load_settings()
        theme = settings.get("theme", "Dark")

        if theme == "Light":
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #f5f5f5;
                    color: #222222;
                }
                QWidget {
                    color: #222222;
                }
            """)
        else:
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #1e1e1e;
                    color: #ffffff;
                }
                QWidget {
                    color: #ffffff;
                }
            """)


    # Refresh saved chat titles in sidebar
    def refresh_chats(self):
        self.sidebar.refresh_chat_list(
            self.conversation
        )


    # Create a new conversation
    def create_new_chat(self):
        self.chat_widget.new_chat()
        self.refresh_chats()


    # Open selected saved conversation
    def open_selected_chat(self, item):
        chat_id = item.data(Qt.ItemDataRole.UserRole)

        if chat_id:
            self.chat_widget.load_chat(chat_id)
    
    # Delete selected chat
    def delete_selected_chat(self):
        item = self.sidebar.chat_list.currentItem()

        if item is None:
            QMessageBox.information(
                self,
                "No Chat Selected",
                "Please select a chat first."
            )
            return

        chat_id = item.data(Qt.ItemDataRole.UserRole)
        title = item.text()

        answer = QMessageBox.question(
            self,
            "Delete Chat",
            f"Are you sure you want to delete '{title}'?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        was_current = (
            chat_id == self.conversation.current_chat_id
        )

        if self.conversation.delete_chat(chat_id):
            self.refresh_chats()

            if was_current:
                current_id = self.conversation.current_chat_id

                if current_id:
                    self.chat_widget.load_chat(current_id)
    # Rename selected chat
    def rename_selected_chat(self):
        item = self.sidebar.chat_list.currentItem()

        if item is None:
            QMessageBox.information(
                self,
                "No Chat Selected",
                "Please select a chat first."
            )
            return

        chat_id = item.data(Qt.ItemDataRole.UserRole)
        old_title = item.text()

        new_title, ok = QInputDialog.getText(
            self,
            "Rename Chat",
            "Enter the new chat name:",
            text=old_title
        )

        if not ok:
            return

        new_title = new_title.strip()

        if not new_title:
            QMessageBox.warning(
                self,
                "Invalid Name",
                "Chat name cannot be empty."
            )
            return

        if self.conversation.rename_chat(chat_id, new_title):
            self.refresh_chats()
        else:
            QMessageBox.warning(
                self,
                "Rename Failed",
                "Could not rename this chat."
            )
    # Pin / Unpin selected chat
    def pin_selected_chat(self):
        item = self.sidebar.chat_list.currentItem()

        if item is None:
            QMessageBox.information(
                self,
                "No Chat Selected",
                "Please select a chat first."
           )
            return

        chat_id = item.data(Qt.ItemDataRole.UserRole)

        pinned = self.conversation.toggle_pin_chat(chat_id)

        self.refresh_chats()

        if pinned:
            QMessageBox.information(
                self,
                "Chat Pinned",
                "Chat pinned successfully!"
            )
        else:
            QMessageBox.information(
                self,
                "Chat Unpinned",
                "Chat unpinned successfully!"
            )
    # Archive / Unarchive selected chat
    def archive_selected_chat(self):
        item = self.sidebar.chat_list.currentItem()

        if item is None:
            QMessageBox.information(
                self,
                "No Chat Selected",
                "Please select a chat first."
            )
            return

        chat_id = item.data(Qt.ItemDataRole.UserRole)
        was_current = (
            chat_id == self.conversation.current_chat_id
        )

        archived = self.conversation.toggle_archive_chat(chat_id)

        self.refresh_chats()
        if archived and was_current:
            available_chats = [
                chat for chat in self.conversation.get_all_chats()
                if not chat.get("archived", False)
            ]

            if available_chats:
                next_chat_id = available_chats[-1]["id"]
                self.chat_widget.load_chat(next_chat_id)
            else:
                self.chat_widget.new_chat()
                self.refresh_chats()

        if archived:
            QMessageBox.information(
                self,
                "Chat Archived",
                "Chat archived successfully!"
            )
        else:
            QMessageBox.information(
                self,
                "Chat Unarchived",
                "Chat unarchived successfully!"
            )
    # Change selected chat category
    def change_chat_category(self):
        item = self.sidebar.chat_list.currentItem()

        if item is None:
            QMessageBox.information(
                self,
                "No Chat Selected",
                "Please select a chat first."
            )
            return

        chat_id = item.data(Qt.ItemDataRole.UserRole)
        categories = self.conversation.get_folders()

        category, ok = QInputDialog.getItem(
            self,
            "Change Chat Category",
            "Select a category:",
            categories,
            0,
            False
        )

        if not ok:
            return

        if self.conversation.set_chat_category(
            chat_id, category
        ):
            QMessageBox.information(
                self,
                "Category Updated",
                f"Chat moved to {category} category!"
            )
            self.refresh_chats()

    def move_chat_to_folder(self):
        item = self.sidebar.chat_list.currentItem()

        if item is None:
            QMessageBox.information(
                self,
                "No Chat Selected",
                "Please select a chat first."
            )
            return

        chat_id = item.data(Qt.ItemDataRole.UserRole)
        folders = self.conversation.get_folders()

        folder, ok = QInputDialog.getItem(
            self,
            "Move Chat to Folder",
            "Select destination folder:",
            folders,
            0,
            False
        )

        if not ok:
            return

        if self.conversation.set_chat_category(chat_id, folder):
            QMessageBox.information(
                self,
                "Chat Moved",
                f"Chat successfully moved to {folder} folder!"
            )
            self.refresh_chats()
        else:
            QMessageBox.warning(
                self,
                "Move Failed",
                "Could not move chat to the selected folder."
            )

    # Create Custom Folder
    def create_custom_folder(self):
        folder_name, ok = QInputDialog.getText(
            self,
            "Create Folder",
            "Enter folder name:"
        )

        if not ok:
            return

        if self.conversation.create_folder(folder_name):
            self.sidebar.category_filter.addItem(
                folder_name.strip()
            )
            QMessageBox.information(
                self,
                "Folder Created",
                f"Folder '{folder_name.strip()}' created successfully!"
            )
        else:
            QMessageBox.warning(
                self,
                "Invalid Folder",
                "Folder name is empty or already exists."
            )
    # Delete Custom Folder
    def delete_custom_folder(self):
        print("DELETE FOLDER FUNCTION STARTED")
        folders = self.conversation.get_folders()
        print("ALL FOLDERS:", folders)

        custom_folders = [
            folder for folder in folders
            if folder not in [
                "Study",
                "Projects",
                "Personal",
                "Work"
            ]
        ]
        print("CUSTOM FOLDERS:", custom_folders)

        if not custom_folders:
            QMessageBox.information(
                self,
                "No Custom Folders",
                "There are no custom folders to delete."
            )
            return

        folder_name, ok = QInputDialog.getItem(
            self,
            "Delete Custom Folder",
            "Select folder to delete:",
            custom_folders,
            0,
            False
        )

        if not ok:
            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete '{folder_name}'?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        if self.conversation.delete_folder(folder_name):
            self.sidebar.refresh_chat_list(self.conversation)

            QMessageBox.information(
                self,
                "Folder Deleted",
                f"Folder '{folder_name}' deleted successfully!"
            )

    def rename_custom_folder(self):
        folders = self.conversation.get_folders()

        default_folders = [
            "Study", "Projects", "Personal", "Work"
        ]

        custom_folders = [
            folder for folder in folders
            if folder not in default_folders
        ]

        if not custom_folders:
            QMessageBox.information(
                self,
                "No Custom Folders",
                "There are no custom folders to rename."
            )
            return

        old_name, ok = QInputDialog.getItem(
            self,
            "Rename Custom Folder",
            "Select folder to rename:",
            custom_folders,
            0,
            False
        )

        if not ok:
            return

        new_name, ok = QInputDialog.getText(
            self,
            "Rename Custom Folder",
            "Enter new folder name:"
        )

        if not ok:
            return

        new_name = new_name.strip()

        if not new_name:
            QMessageBox.warning(
                self,
                "Invalid Name",
                "Folder name cannot be empty."
            )
            return

        if self.conversation.rename_folder(old_name, new_name):
            self.sidebar.refresh_chat_list(self.conversation)

            QMessageBox.information(
                self,
                "Folder Renamed",
                f"Folder '{old_name}' renamed to '{new_name}'."
            )
        
        else:
            QMessageBox.warning(
                self,
                "Rename Failed",
                "Folder name already exists or cannot be renamed."
            )

    def export_selected_chat(self):
        item = self.sidebar.chat_list.currentItem()

        if item is None:
            QMessageBox.information(
                self,
                "No Chat Selected",
                "Please select a chat first."
            )
            return

        chat_id = item.data(Qt.ItemDataRole.UserRole)
        messages = self.conversation.export_chat(chat_id)                                             

        if messages is None:
            QMessageBox.warning(
                self,
                "Export Failed",
                "Chat not found."
            )
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Export Chat",
            "",
            "Text Files (*.txt);;JSON Files (*.json)"
        )

        if not file_path:
            return

        try:
            import json

            if file_path.lower().endswith(".json"):
                with open(file_path, "w", encoding="utf-8") as file:
                    json.dump(
                        messages,
                        file,
                        indent=4,
                        ensure_ascii=False
                    )
            else:
                if not file_path.lower().endswith(".txt"):
                    file_path += ".txt"

                with open(file_path, "w", encoding="utf-8") as file:
                    for message in messages:
                        role = message.get("role", message.get("sender", "unknown"))

                        if role == "user":
                            sender = "You"
                        elif role == "assistant":
                            sender = "Assistant"
                        else:
                            sender = role.capitalize()

                        content = message.get("content", "")

                        file.write(f"{sender.capitalize()}: {content}\n\n")

            QMessageBox.information(
                self,
                "Export Successful",
                "Chat exported successfully!"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
            )
    def import_chat(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Chat",
            "",
            "JSON Files (*.json)"
        )

        if not file_path:
            return

        try:
            import json

            with open(file_path, "r", encoding="utf-8") as file:
                imported_data = json.load(file)

            # Exported JSON contains a messages list
            if isinstance(imported_data, list):
                chat_data = {
                    "title": file_path.replace("\\", "/").split("/")[-1].rsplit(".", 1)[0],
                    "messages": imported_data
                }

            elif isinstance(imported_data, dict):
                chat_data = imported_data

            else:
                raise ValueError("Invalid chat file format.")

            if not isinstance(chat_data.get("messages"), list):
                raise ValueError("Chat messages are missing or invalid.")

            chat_id = self.conversation.import_chat(chat_data)
            if chat_id is None:
                QMessageBox.information(
                    self,
                    "Duplicate Chat",
                    "This chat has already been imported."
                )
                return

            self.refresh_chats()

            QMessageBox.information(
                self,
                "Import Successful",
                "Chat imported successfully!"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Import Error",
                str(error)
            )
    def backup_all_chats(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Backup All Chats",
            "voice_assistant_backup.json",
            "JSON Files (*.json)"
        )

        if not file_path:
            return

        try:
            import json

            if not file_path.lower().endswith(".json"):
                file_path += ".json"

            backup_data = self.conversation.get_backup_data()

            with open(file_path, "w", encoding="utf-8") as file:
                json.dump(
                    backup_data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            QMessageBox.information(
                self,
                "Backup Successful",
                "All chats backed up successfully!"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Backup Error",
                str(error)
            )
    def restore_all_chats(self):
        reply = QMessageBox.question(
            self,
            "Confirm Restore",
            "Restoring backup will replace all current chats. Continue?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Restore Chats",
            "",
            "JSON Files (*.json)"
        )

        if not file_path:
            return

        try:
            import json

            with open(file_path, "r", encoding="utf-8") as file:
                backup_data = json.load(file)

            self.conversation.restore_backup_data(backup_data)

            self.refresh_chats()

            QMessageBox.information(
                self,
                "Restore Successful",
                "All chats restored successfully!"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Restore Error",
                str(error)
            )
    def show_chat_statistics(self):
        stats = self.conversation.get_chat_statistics()

        statistics_text = (
            f"📊 Chat Statistics\n\n"
            f"Total Chats: {stats['total_chats']}\n"
            f"Total Messages: {stats['total_messages']}\n"
            f"User Messages: {stats['user_messages']}\n"
            f"AI Responses: {stats['ai_responses']}\n"
            f"Archived Chats: {stats['archived_chats']}\n"
            f"Total Folders: {stats['total_folders']}"
        )

        QMessageBox.information(
            self,
            "Chat Statistics",
            statistics_text
        )


def main():
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()