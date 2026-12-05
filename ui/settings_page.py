
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QComboBox,
    QCheckBox,
    QPushButton,
    QMessageBox,
    QDoubleSpinBox
)
from PySide6.QtCore import Signal

from config.settings import load_settings, save_settings


class SettingsPage(QWidget):
    settings_saved = Signal()

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Voice Assistant AI - Settings")
        self.resize(650, 600)

        # Load saved settings
        settings = load_settings()

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(15)

        # Heading
        title = QLabel("⚙ Settings")
        title.setStyleSheet(
            "font-size: 26px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Customize your Voice Assistant experience"
        )

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Appearance
        theme_title = QLabel("Appearance")
        theme_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        self.theme_combo.setCurrentText(settings["theme"])
        self.theme_combo.setMinimumHeight(38)

        main_layout.addWidget(theme_title)
        main_layout.addWidget(QLabel("Choose Theme"))
        main_layout.addWidget(self.theme_combo)

        # Voice settings
        voice_title = QLabel("Voice Settings")
        voice_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        self.voice_combo = QComboBox()
        self.voice_combo.addItems([
            "Default Voice",
            "Female Voice",
            "Male Voice"
        ])
        voice_value = settings.get("voice", "Default Voice")

        if voice_value == "Default":
            voice_value = "Default Voice"

        self.voice_combo.setCurrentText(voice_value)
        self.voice_combo.setMinimumHeight(38)

        self.voice_checkbox = QCheckBox(
            "Enable voice responses"
        )
        self.voice_checkbox.setChecked(
            settings["voice_responses"]
        )

        main_layout.addWidget(voice_title)
        main_layout.addWidget(QLabel("Assistant Voice"))
        main_layout.addWidget(self.voice_combo)
        main_layout.addWidget(self.voice_checkbox)

        # AI settings
        ai_title = QLabel("AI Settings")
        ai_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        self.ai_combo = QComboBox()
        self.ai_combo.addItems([
            "Ollama (Local AI)",
            "Other AI Provider"
        ])
        self.ai_combo.setCurrentText(settings["ai_provider"])
        self.ai_combo.setMinimumHeight(38)

        main_layout.addWidget(ai_title)
        main_layout.addWidget(QLabel("AI Provider"))
        main_layout.addWidget(self.ai_combo)


        
        # Save button
        self.save_button = QPushButton("Save Settings")
        self.save_button.setMinimumHeight(42)
        model_label = QLabel("AI Model")

        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "llama3.2:3b",
            "llama3.2:1b",
            "phi3:mini",
            "qwen2.5:3b"
        ])
        self.model_combo.setCurrentText(
            settings["ai_model"]
        )

        main_layout.addWidget(model_label)
        main_layout.addWidget(self.model_combo)


        # Temperature Setting
        temperature_label = QLabel("AI Temperature")

        self.temperature_spin = QDoubleSpinBox()
        self.temperature_spin.setRange(0.0, 2.0)
        self.temperature_spin.setSingleStep(0.1)
        self.temperature_spin.setValue(
            settings["temperature"]
        )

        main_layout.addWidget(temperature_label)
        main_layout.addWidget(self.temperature_spin)


        # Response Length
        response_label = QLabel("Response Length")

        self.response_combo = QComboBox()
        self.response_combo.addItems([
            "Short",
            "Medium",
            "Long"
        ])
        self.response_combo.setCurrentText(
            settings["response_length"]
        )

        main_layout.addWidget(response_label)
        main_layout.addWidget(self.response_combo)
        self.save_button.clicked.connect(
            self.save_user_settings
        )

        main_layout.addWidget(self.save_button)
        main_layout.addStretch()

        # Apply saved theme
        self.apply_theme()
    def apply_theme(self):

        settings = load_settings()
        theme = settings.get("theme", "Dark")

        if theme == "Light":
            bg_color = "#f5f5f5"
            text_color = "#222222"
            input_bg = "#ffffff"
            border_color = "#cccccc"
        else:
            bg_color = "#212121"
            text_color = "#dddddd"
            input_bg = "#303030"
            border_color = "#505050"

        self.setStyleSheet(f"""
            SettingsPage {{
                background-color: {bg_color};
            }}

            QLabel {{
                color: {text_color};
                font-size: 14px;
            }}

            QComboBox, QDoubleSpinBox {{
                background-color: {input_bg};
                color: {text_color};
                border: 1px solid {border_color};
                border-radius: 8px;
                padding: 8px;
            }}

            QCheckBox {{
                color: {text_color};
                spacing: 10px;
            }}

            QPushButton {{
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
                padding: 8px;
            }}

            QPushButton:hover {{
                background-color: #1d4ed8;
            }}
        """)

    def save_user_settings(self):
        settings = {
            "theme": self.theme_combo.currentText(),
            "voice": self.voice_combo.currentText(),
            "voice_responses": self.voice_checkbox.isChecked(),
            "ai_provider": self.ai_combo.currentText(),
            "ai_model": self.model_combo.currentText(),
            "temperature": self.temperature_spin.value(),
            "response_length": self.response_combo.currentText()
        }

        try:
            save_settings(settings)
            self.apply_theme()
            self.settings_saved.emit()

            QMessageBox.information(
                self,
                "Settings Saved",
                "Your settings have been saved successfully!"
            )

        except OSError as error:
            QMessageBox.critical(
                self,
                "Save Error",
                f"Could not save settings:\n{error}"
            )