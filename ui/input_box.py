
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLineEdit,
    QPushButton
)
from PySide6.QtCore import Signal, QThread

from voice.speech_to_text import SpeechToText
from config.settings import load_settings


class VoiceWorker(QThread):
    text_ready = Signal(str)

    def __init__(self):
        super().__init__()
        self.stt = SpeechToText()

    def run(self):
        text = self.stt.listen()
        self.text_ready.emit(text)


class InputBox(QWidget):

    message_sent = Signal(str)
    stop_requested = Signal()

    def __init__(self):
        super().__init__()

        self.voice_worker = None
        self.setFixedHeight(70)

        layout = QHBoxLayout()
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText(
            "Message Voice Assistant..."
        )

        self.microphone_button = QPushButton("🎤")
        self.microphone_button.setFixedSize(50, 45)
        self.microphone_button.clicked.connect(
            self.microphone_clicked
        )

        self.send_button = QPushButton("➤")
        self.send_button.setFixedSize(50, 45)

        # Stop Generation Button
        self.stop_button = QPushButton("⏹")
        self.stop_button.setFixedSize(50, 45)
        self.stop_button.setToolTip("Stop AI Response")
        self.stop_button.hide()

        layout.addWidget(self.message_input)
        layout.addWidget(self.microphone_button)
        layout.addWidget(self.send_button)
        layout.addWidget(self.stop_button)

        self.setLayout(layout)

        self.send_button.clicked.connect(self.send_message)
        self.message_input.returnPressed.connect(self.send_message)
        self.stop_button.clicked.connect(self.stop_requested.emit)

        self.apply_theme()

    def apply_theme(self):

        settings = load_settings()
        theme = settings.get("theme", "Dark")

        if theme == "Light":
            background = "#ffffff"
            text = "#222222"
            border = "#cccccc"
            hover = "#e5e5e5"
        else:
            background = "#2f2f2f"
            text = "#ffffff"
            border = "#555555"
            hover = "#444444"

        self.setStyleSheet(f"""
            QLineEdit {{
                background-color: {background};
                color: {text};
                border: 1px solid {border};
                border-radius: 12px;
                padding: 12px;
                font-size: 15px;
            }}

            QLineEdit:focus {{
                border: 1px solid #777777;
            }}

            QPushButton {{
                background-color: {background};
                color: {text};
                border: 1px solid {border};
                border-radius: 12px;
                font-size: 20px;
            }}

            QPushButton:hover {{
                background-color: {hover};
            }}
        """)

    def microphone_clicked(self):

        self.microphone_button.setText("🔴")
        self.microphone_button.setToolTip("Listening...")
        self.microphone_button.setEnabled(False)

        self.voice_worker = VoiceWorker()
        self.voice_worker.text_ready.connect(
            self.voice_text_received
        )
        self.voice_worker.finished.connect(
            self.voice_finished
        )
        self.voice_worker.start()

    def voice_text_received(self, text):

        if text:
            self.message_input.setText(text)
            self.send_message()

    def voice_finished(self):

        self.microphone_button.setText("🎤")
        self.microphone_button.setToolTip("Voice Input")
        self.microphone_button.setEnabled(True)

    def send_message(self):

        message = self.message_input.text().strip()

        if message:
            self.message_sent.emit(message)
            self.message_input.clear()
