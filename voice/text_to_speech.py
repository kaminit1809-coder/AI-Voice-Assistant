import pyttsx3


class TextToSpeech:

    def __init__(self):
        self.engine = pyttsx3.init()

    def speak(self, text, voice="Default Voice"):

        try:
            print("Assistant:", text)

            voices = self.engine.getProperty("voices")

            if voice == "Female Voice":
                self.engine.setProperty("voice", voices[1].id)

            elif voice == "Male Voice":
                self.engine.setProperty("voice", voices[0].id)

            else:
                self.engine.setProperty("voice", voices[0].id)

            self.engine.say(text)
            self.engine.runAndWait()

        except Exception as error:
            print("Text to speech error:", error)

    # Show Available Voices
    def show_available_voices(self):

        voices = self.engine.getProperty("voices")

        for index, voice in enumerate(voices):
            print(index, voice.name, voice.id)