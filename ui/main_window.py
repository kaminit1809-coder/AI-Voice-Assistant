
import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout
)

from PySide6.QtCore import Qt

from ui.chat_widget import ChatWidget
from ui.sidebar import Sidebar
from config.settings import load_settings


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Voice Assistant AI")
        self.resize(1000, 700)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.setFixedWidth(250)
        main_layout.addWidget(self.sidebar)

        # Chat area
        self.chat_widget = ChatWidget()

        # Update Sidebar when theme changes
        self.chat_widget.top_bar.settings_saved.connect(
            self.sidebar.apply_theme
        )

        # Update MainWindow when theme changes
        self.chat_widget.top_bar.settings_saved.connect(
            self.apply_theme
        )

        # Refresh sidebar whenever chat history changes
        self.chat_widget.history_updated.connect(
            self.refresh_sidebar
        )

        # Load sidebar chat history on startup
        self.refresh_sidebar()

        # Apply saved theme on startup
        self.apply_theme()

        main_layout.addWidget(self.chat_widget, 1)

        # New Chat button connection
        self.sidebar.new_chat_button.clicked.connect(
            self.chat_widget.new_chat
        )

        self.sidebar.rename_chat_button.clicked.connect(
            self.chat_widget.rename_chat
        )

        self.sidebar.delete_chat_button.clicked.connect(
            self.chat_widget.delete_selected_chat
        )

        # Old chat selection connection
        self.sidebar.chat_list.itemClicked.connect(
            self.open_selected_chat
        )

        print("Chat buttons connected!")

    # Apply MainWindow Dark/Light Theme
    def apply_theme(self):
        settings = load_settings()
        theme = settings.get("theme", "Dark")

        if theme == "Light":
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #f5f5f5;
                }
            """)
        else:
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #1e1e1e;
                }
            """)

    # Open selected saved chat
    def open_selected_chat(self, item):
        chat_id = item.data(Qt.ItemDataRole.UserRole)

        if chat_id:
            self.chat_widget.load_chat(chat_id)

    # Refresh sidebar
    def refresh_sidebar(self):
        self.sidebar.refresh_chat_list(
            self.chat_widget.assistant.conversation
        )


def main():
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
