
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QHBoxLayout,
    QSizePolicy,
    QPushButton,
    QVBoxLayout,
)
from PySide6.QtCore import Qt, Signal, QTimer
from config.settings import load_settings


class MessageBubble(QFrame):
    regenerate_requested = Signal()
    edit_requested = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, message, sender="assistant", message_index=None):
        super().__init__()

        self.message = message
        self.sender = sender
        self.message_index = message_index

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 12, 4)
        layout.setSpacing(0)

        self.bubble = QFrame()
        self.bubble.setObjectName("messageBubble")

        bubble_layout = QVBoxLayout(self.bubble)
        bubble_layout.setContentsMargins(14, 10, 14, 10)

        self.label = QLabel()
        self.label.setTextFormat(Qt.TextFormat.MarkdownText)
        self.label.setText(message)
        self.label.setWordWrap(True)
        self.label.setTextInteractionFlags(
            Qt.TextSelectableByMouse
        )
        self.label.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Minimum
        )
        self.label.setMaximumWidth(650)

        bubble_layout.addWidget(self.label)

        self.copy_button = QPushButton("📋 Copy")
        self.copy_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_button.setFixedHeight(28)

        self.copy_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #888888;
                border: none;
                font-size: 12px;
                text-align: left;
            }

            QPushButton:hover {
                color: #3b82f6;
            }
        """)

        self.copy_button.clicked.connect(self.copy_message)

        bubble_layout.addWidget(self.copy_button)

        print("SENDER VALUE:", repr(sender))
        if sender == "user":
            self.edit_button = QPushButton("✏️ Edit")
            print("EDIT BUTTON CREATED")
            self.edit_button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            self.edit_button.setFixedHeight(28)

            self.edit_button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #888888;
                    border: none;
                    font-size: 12px;
                    text-align: left;
                }

                QPushButton:hover {
                    color: #3b82f6;
                }
            """)

            if self.message_index is not None:
                self.edit_button.clicked.connect(
                    lambda: self.edit_requested.emit(self.message_index)
                )
            else:
                self.edit_button.setEnabled(False)

            bubble_layout.addWidget(self.edit_button)

            # Delete Button
            self.delete_button = QPushButton("🗑 Delete")
            self.delete_button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            self.delete_button.setFixedHeight(28)

            self.delete_button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #888888;
                    border: none;
                    font-size: 12px;
                    text-align: left;
                }

                QPushButton:hover {
                    color: #ef4444;
                }
            """)

            if self.message_index is not None:
                self.delete_button.clicked.connect(
                    lambda: self.delete_requested.emit(self.message_index)
                )
            else:
                self.delete_button.setEnabled(False)

            bubble_layout.addWidget(self.delete_button)


        if sender == "assistant":

            self.regenerate_button = QPushButton("🔄 Regenerate")
            self.regenerate_button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            self.regenerate_button.setFixedHeight(30)

            self.regenerate_button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #888888;
                    border: none;
                    font-size: 12px;
                    text-align: left;
                }

                QPushButton:hover {
                    color: #3b82f6;
                }
            """)

            self.regenerate_button.clicked.connect(
                self.regenerate_requested.emit
            )

            bubble_layout.addWidget(self.regenerate_button)

        if sender == "user":
            layout.addStretch(1)
            layout.addWidget(
                self.bubble,
                0,
                Qt.AlignmentFlag.AlignRight
            )
        else:
            layout.addWidget(
                self.bubble,
                0,
                Qt.AlignmentFlag.AlignLeft
            )
            layout.addStretch(1)

        self.setStyleSheet("""
            QFrame {
                background: transparent;
                border: none;
            }
        """)

        self.apply_theme()
    def copy_message(self):
        from PySide6.QtWidgets import QApplication

        clipboard = QApplication.clipboard()
        clipboard.setText(self.message)

        self.copy_button.setText("✅ Copied!")

        QTimer.singleShot(
            1500,
            lambda: self.copy_button.setText("📋 Copy")
        )

    def apply_theme(self):
        settings = load_settings()
        theme = settings.get("theme", "Dark")

        if theme == "Light":
            if self.sender == "user":
                bubble_color = "#dbeafe"
                text_color = "#222222"
            else:
                bubble_color = "#eeeeee"
                text_color = "#222222"
        else:
            if self.sender == "user":
                bubble_color = "#343541"
                text_color = "#ffffff"
            else:
                bubble_color = "#25262b"
                text_color = "#f1f1f1"

        self.bubble.setStyleSheet(f"""
            QFrame#messageBubble {{
                background-color: {bubble_color};
                border-radius: 14px;
            }}

            QLabel {{
                color: {text_color};
                font-size: 15px;
                background: transparent;
            }}
        """)
