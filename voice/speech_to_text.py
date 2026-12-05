import sounddevice as sd
from scipy.io.wavfile import write
import speech_recognition as sr
import os


class SpeechToText:

    def __init__(self):
        self.recognizer = sr.Recognizer()

    def listen(self):

        duration = 5
        sample_rate = 44100
        file_path = "voice_recording.wav"

        try:
            print("Listening... Speak now!")

            audio_data = sd.rec(
                int(duration * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype="int16",
                device=1
            )

            sd.wait()

            write(file_path, sample_rate, audio_data)

            with sr.AudioFile(file_path) as source:
                audio = self.recognizer.record(source)

            text = self.recognizer.recognize_google(audio)

            print("You:", text)
            return text

        except sr.UnknownValueError:
            print("Sorry, I could not understand.")
            return ""

        except sr.RequestError:
            print("Speech recognition service is unavailable.")
            return ""

        except Exception as error:
            print("Microphone error:", error)
            return ""

        finally:
            if os.path.exists(file_path):
                os.remove(file_path)