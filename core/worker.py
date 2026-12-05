
from PySide6.QtCore import QThread, Signal
from core.assistant import Assistant


class AIWorker(QThread):
    response_ready = Signal(str, str)
    error_occurred = Signal(str, str)

    def __init__(self, message, assistant=None, chat_id=None, regenerate=False):
        super().__init__()

        self.message = message
        self.assistant = assistant or Assistant()
        self.chat_id = chat_id
        self.stop_requested = False
        self.regenerate = regenerate

    def stop(self):
        self.stop_requested = True

        if hasattr(self.assistant, "ollama"):
            self.assistant.ollama.stop_generation()
  
    def run(self):
        try:
            if self.regenerate:
                response = self.assistant.regenerate_response(
                    self.chat_id
                )
            else:
                response = self.assistant.get_response(
                    self.message,
                    self.chat_id
                )

            if not self.stop_requested:
                self.response_ready.emit(
                    self.chat_id,
                    response
                )

        except Exception as error:
            if not self.stop_requested:
                self.error_occurred.emit(
                    self.chat_id,
                    str(error)
                )
