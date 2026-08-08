import speech_recognition as sr
import pyttsx3
import subprocess
import webbrowser
import datetime
import os
import requests
from dotenv import load_dotenv


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# ==========================================
# VOICE ENGINE
# ==========================================

engine = pyttsx3.init()

engine.setProperty("rate", 170)
engine.setProperty("volume", 1.0)

voices = engine.getProperty("voices")

if len(voices) > 0:
    engine.setProperty("voice", voices[0].id)


def speak(text):
    print("Jarvis:", text)

    engine.say(text)
    engine.runAndWait()


# ==========================================
# LISTEN
# ==========================================

recognizer = sr.Recognizer()


def listen():

    with sr.Microphone() as source:

        print("\nListening...")

        recognizer.adjust_for_ambient_noise(source, duration=0.5)

        try:

            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=8
            )

            print("Recognizing...")

            command = recognizer.recognize_google(
                audio,
                language="en-IN"
            )

            command = command.lower()

            print("You:", command)

            return command

        except sr.WaitTimeoutError:

            return ""

        except sr.UnknownValueError:

            speak("Sorry, I could not understand that.")

            return ""

        except sr.RequestError:

            speak("Speech recognition service is unavailable.")

            return ""


# ==========================================
# OPEN APPLICATIONS
# ==========================================

def open_application(command):

    if "notepad" in command:

        speak("Opening Notepad.")

        subprocess.Popen(["notepad.exe"])

        return True


    if "calculator" in command or "calc" in command:

        speak("Opening Calculator.")

        subprocess.Popen(["calc.exe"])

        return True


    if "paint" in command:

        speak("Opening Paint.")

        subprocess.Popen(["mspaint.exe"])

        return True


    if "file explorer" in command or "explorer" in command:

        speak("Opening File Explorer.")

        subprocess.Popen(["explorer.exe"])

        return True


    if "command prompt" in command or command == "open cmd":

        speak("Opening Command Prompt.")

        subprocess.Popen(["cmd.exe"])

        return True


    if "vs code" in command or "visual studio code" in command:

        speak("Opening Visual Studio Code.")

        subprocess.Popen(["code"])

        return True


    return False


# ==========================================
# WEBSITES
# ==========================================

def open_website(command):

    if "youtube" in command:

        speak("Opening YouTube.")

        webbrowser.open("https://www.youtube.com")

        return True


    if "google" in command:

        speak("Opening Google.")

        webbrowser.open("https://www.google.com")

        return True


    if "github" in command:

        speak("Opening GitHub.")

        webbrowser.open("https://github.com")

        return True


    if "chat gpt" in command or "chatgpt" in command:

        speak("Opening ChatGPT.")

        webbrowser.open("https://chatgpt.com")

        return True


    return False


# ==========================================
# TIME AND DATE
# ==========================================

def tell_time(command):

    if "time" in command:

        current_time = datetime.datetime.now().strftime("%I:%M %p")

        speak(f"The current time is {current_time}.")

        return True


    if "date" in command or "today" in command:

        current_date = datetime.datetime.now().strftime(
            "%A, %d %B %Y"
        )

        speak(f"Today is {current_date}.")

        return True


    return False


# ==========================================
# LAPTOP CONTROLS
# ==========================================

def laptop_control(command):

    # Volume up

    if "volume up" in command:

        speak("Increasing volume.")

        for _ in range(5):

            subprocess.run(
                [
                    "powershell",
                    "-Command",
                    "(New-Object -ComObject WScript.Shell).SendKeys([char]175)"
                ],
                creationflags=subprocess.CREATE_NO_WINDOW
            )

        return True


    # Volume down

    if "volume down" in command:

        speak("Decreasing volume.")

        for _ in range(5):

            subprocess.run(
                [
                    "powershell",
                    "-Command",
                    "(New-Object -ComObject WScript.Shell).SendKeys([char]174)"
                ],
                creationflags=subprocess.CREATE_NO_WINDOW
            )

        return True


    # Mute

    if "mute" in command:

        speak("Muting volume.")

        subprocess.run(
            [
                "powershell",
                "-Command",
                "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"
            ],
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        return True


    return False


# ==========================================
# GEMINI AI ANSWERS
# ==========================================

def ask_ai(question):

    if not GEMINI_API_KEY:

        speak(
            "AI answering is not configured yet. "
            "Please add your Gemini API key in the environment file."
        )

        return


    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-2.0-flash:generateContent"
        "?key=" + GEMINI_API_KEY
    )


    data = {

        "contents": [

            {
                "parts": [

                    {
                        "text":
                        "You are Jarvis, a helpful voice assistant. "
                        "Answer briefly and clearly because your answer "
                        "will be spoken aloud.\n\n"
                        "Question: " + question
                    }

                ]
            }

        ]

    }


    try:

        response = requests.post(
            url,
            json=data,
            timeout=20
        )


        if response.status_code != 200:

            speak("I could not get an answer right now.")

            print(response.text)

            return


        result = response.json()

        answer = result[
            "candidates"
        ][0][
            "content"
        ][
            "parts"
        ][0][
            "text"
        ]


        speak(answer)


    except Exception as error:

        print("AI Error:", error)

        speak("There was a problem connecting to the AI service.")


# ==========================================
# COMMAND PROCESSOR
# ==========================================

def process_command(command):

    if not command:

        return True


    # --------------------------------------
    # EXIT
    # --------------------------------------

    if command in [
        "exit",
        "quit",
        "stop",
        "goodbye",
        "shutdown jarvis"
    ]:

        speak("Goodbye.")

        return False


    # --------------------------------------
    # GREETING
    # --------------------------------------

    if "hello" in command or "hi jarvis" in command:

        speak("Hello. How can I help you?")

        return True


    # --------------------------------------
    # OPEN APPS
    # --------------------------------------

    if open_application(command):

        return True


    # --------------------------------------
    # WEBSITES
    # --------------------------------------

    if open_website(command):

        return True


    # --------------------------------------
    # TIME / DATE
    # --------------------------------------

    if tell_time(command):

        return True


    # --------------------------------------
    # LAPTOP CONTROLS
    # --------------------------------------

    if laptop_control(command):

        return True


    # --------------------------------------
    # AI QUESTION
    # --------------------------------------

    ask_ai(command)

    return True


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print("=" * 50)

    print("             JARVIS AI ASSISTANT")

    print("=" * 50)

    speak(
        "Jarvis is online. "
        "Tell me what you need."
    )


    while True:

        command = listen()

        if not process_command(command):

            break


# ==========================================
# START
# ==========================================

if __name__ == "__main__":

    main()
