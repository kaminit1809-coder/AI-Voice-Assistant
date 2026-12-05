
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLabel,
    QPushButton
)

from config.settings import load_settings
from ui.settings_page import SettingsPage


class TopBar(QWidget):

    voice_toggled = Signal(bool)
    clear_requested = Signal()
    export_requested = Signal()
    settings_saved = Signal()

    def __init__(self):
        super().__init__()

        self.setFixedHeight(60)

        layout = QHBoxLayout()
        layout.setContentsMargins(15, 5, 15, 5)

        # App title
        self.title = QLabel("🤖 Voice Assistant AI")
        self.title.setObjectName("titleLabel")

        # Status
        self.status = QLabel("🟢 Online")
        self.status.setObjectName("statusLabel")

        # Voice ON/OFF button
        self.voice_button = QPushButton("🔊")
        self.voice_button.setFixedSize(40, 40)
        self.voice_button.setCheckable(True)
        self.voice_button.setChecked(True)
        self.voice_button.setToolTip("Voice ON")

        self.voice_button.clicked.connect(
            self.toggle_voice
        )

        # Clear Chat button
        self.clear_button = QPushButton("🗑")
        self.clear_button.setFixedSize(40, 40)
        self.clear_button.setToolTip(
            "Clear Current Conversation"
        )

        self.clear_button.clicked.connect(
            self.clear_requested.emit
        )

        # Export Chat button
        self.export_button = QPushButton("📥")
        self.export_button.setFixedSize(40, 40)
        self.export_button.setToolTip(
            "Export Current Conversation"
        )

        self.export_button.clicked.connect(
            self.export_requested.emit
        )

        # Settings button
        self.settings_button = QPushButton("⚙")
        self.settings_button.setFixedSize(40, 40)
        self.settings_button.setToolTip("Settings")

        self.settings_button.clicked.connect(
            self.open_settings
        )

        # Add widgets to layout
        layout.addWidget(self.title)
        layout.addSpacing(15)
        layout.addWidget(self.status)
        layout.addStretch()

        layout.addWidget(self.voice_button)
        layout.addWidget(self.clear_button)
        layout.addWidget(self.export_button)
        layout.addWidget(self.settings_button)

        self.setLayout(layout)

        # Apply saved theme
        self.apply_theme()
        # Update TopBar when settings are saved
        self.settings_saved.connect(self.apply_theme)

    # Voice ON/OFF
    def toggle_voice(self, checked):

        if checked:
            self.voice_button.setText("🔊")
            self.voice_button.setToolTip("Voice ON")
        else:
            self.voice_button.setText("🔇")
            self.voice_button.setToolTip("Voice OFF")

        self.voice_toggled.emit(checked)

    # Apply Dark/Light Theme
    def apply_theme(self):

        settings = load_settings()
        theme = settings.get("theme", "Dark")

        if theme == "Light":
            bg_color = "#ffffff"
            border_color = "#dddddd"
            text_color = "#222222"
            status_color = "#666666"
            hover_color = "#eeeeee"

        else:
            bg_color = "#171717"
            border_color = "#333333"
            text_color = "#ffffff"
            status_color = "#aaaaaa"
            hover_color = "#333333"

        self.setStyleSheet(f"""
            TopBar {{
                background-color: {bg_color};
                border-bottom: 1px solid {border_color};
            }}

            QLabel {{
                background-color: transparent;
            }}

            #titleLabel {{
                color: {text_color};
                font-size: 18px;
                font-weight: bold;
            }}

            #statusLabel {{
                color: {status_color};
                font-size: 13px;
            }}

            QPushButton {{
                background-color: transparent;
                color: {text_color};
                border: none;
                font-size: 20px;
                border-radius: 10px;
            }}

            QPushButton:hover {{
                background-color: {hover_color};
            }}
        """)

    # Open Settings Window
    def open_settings(self):

        self.settings_window = SettingsPage()

        self.settings_window.settings_saved.connect(
            self.settings_saved.emit
        )

        self.settings_window.show()
