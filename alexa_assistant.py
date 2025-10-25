import speech_recognition as sr
import pyttsx3
import pywhatkit
import datetime
import wikipedia
import pyjokes
import subprocess
import sys
import time
import pytz

listener = sr.Recognizer()
engine = pyttsx3.init()
voices = engine.getProperty('voices')
# choose second voice if available
if len(voices) > 1:
    engine.setProperty('voice', voices[1].id)
engine.setProperty('rate', 120)  # slower speaking rate

def talk(text):
    print(f"[Assistant]: {text}")
    # Use macOS female Siri-like voice ("Samantha") with slower rate
    try:
        subprocess.run(["say", "-v", "Samantha", "-r", "160", text], check=True)
    except Exception:
        engine.say(text)
        engine.runAndWait()

def take_command():
    command = ""  # ensure defined
    try:
        with sr.Microphone() as source:
            print('listening...')
            listener.adjust_for_ambient_noise(source, duration=0.5)
            voice = listener.listen(source, timeout=5, phrase_time_limit=6)
            command = listener.recognize_google(voice)
            command = command.lower()
            if 'mini' in command:
                command = command.replace('mini', '').strip()
                print(command)
            else:
                return ""  # ignore if wake word not present
    except Exception as e:
        print(f"[take_command error]: {e}")
    return command

# --------- TIMEZONE FUNCTION ---------
def get_country_time(country):
    try:
        tz_map = {
            "india": "Asia/Kolkata",
            "uk": "Europe/London",
            "united kingdom": "Europe/London",
            "usa": "US/Eastern",
            "america": "US/Eastern",
            "united states": "US/Eastern",
            "australia": "Australia/Sydney",
            "sydney": "Australia/Sydney"
        }
        country_clean = country.lower().strip()
        for word in ["what is", "the", "time", "in", "tell me", "current"]:
            country_clean = country_clean.replace(word, "")
        country_clean = country_clean.strip()

        if country_clean in tz_map:
            tz = pytz.timezone(tz_map[country_clean])
            local_time = datetime.datetime.now(tz).strftime('%I:%M %p')
            talk(f"The current time in {country_clean.title()} is {local_time}")
        else:
            talk("Sorry, I don't have timezone data for that country.")
    except Exception as e:
        talk("Sorry, I could not get the time for that location.")
        print(f"[time error]: {e}")

def run_alexa():
    command = take_command()
    print(f"[command received]: {command}")
    if 'play' in command:
        song = command.replace('play', '').strip()
        if song:
            talk('playing ' + song)
            pywhatkit.playonyt(song)
        else:
            talk('Please specify a song to play.')

    elif 'time' in command:
        if 'in' in command:
            country = command.split('in')[-1].strip()
            get_country_time(country)
        else:
            countries = ["india", "uk", "usa", "australia"]
            for c in countries:
                get_country_time(c)

    elif 'who the heck is' in command:
        person = command.replace('who the heck is', '').strip()
        if person:
            try:
                info = wikipedia.summary(person, 1, auto_suggest=False, redirect=True)
                print(info)
                talk(info)
            except Exception as e:
                print(f"[wikipedia error]: {e}")
                talk("Sorry, I couldn't find that person.")
        else:
            talk("Please specify who you want to know about.")
    
    elif 'who are you' in command:
        talk("Hey! I am your AI assistant.")
    elif 'who' in command:
        talk("Iam AI")
    elif 'what is your name' in command or "what's your name" in command:
        talk("Hey! Hai, I am your AI assistant Mini.")
    elif 'Who are you' in command:
        talk("I am Mini, your personal AI assistant.")
    elif 'who invented you' in command or 'who created you' in command:
        talk("I was created by a team of CMR University Student.")
    elif 'open youtube' in command or 'youtube' in command:
        talk("Opening YouTube in Chrome.")
        try:
            subprocess.run(["open", "-a", "Google Chrome", "https://www.youtube.com"], check=True)
        except Exception as e:
            print(f"[open youtube error]: {e}")
            pywhatkit.playonyt("")
    elif 'date' in command:
        talk('sorry, I have a headache')
    elif 'are you single' in command:
        talk('I am in a relationship with wifi')
    elif 'joke' in command:
        talk(pyjokes.get_joke())
    elif 'Are you From' in command:
        talk("I am from Internet.")

    elif 'good' in command:
        hour = datetime.datetime.now().hour
        if 5 <= hour < 12:
            talk("Good morning!")
        elif 12 <= hour < 17:
            talk("Good afternoon!")
        elif 17 <= hour < 21:
            talk("Good evening!")
        else:
            talk("Good night!")

    elif any(op in command for op in [
        'plus', 'minus', 'times', 'multiplied', 'divided',
        '+', '-', '*', '/', 'add', 'subtract', 'multiply', 'divide'
    ]):
        try:
            math_exp = command
            math_exp = math_exp.replace('plus', '+').replace('minus', '-') \
                               .replace('times', '*').replace('multiplied by', '*') \
                               .replace('divided by', '/').replace('add', '+') \
                               .replace('subtract', '-').replace('multiply', '*') \
                               .replace('divide', '/')
            math_exp = math_exp.replace('what is', '').replace('calculate', '') \
                               .replace('from', '').replace('and', '').strip()
            result = eval(math_exp)
            talk(f"The answer is {result}")
        except Exception as e:
            talk("Sorry, I could not calculate that.")
            print(f"[math error]: {e}")

    elif any(k in command for k in ['exit', 'quit', 'stop']):
        talk("Goodbye!")
        return False
    else:
        if command:
            talk('Please say the command again.')
    return True

if __name__ == "__main__":
    running = True
    talk("Assistant initialized. Say Mini before your command.")
    while running:
        try:
            running = run_alexa()
            time.sleep(0.2)
        except KeyboardInterrupt:
            talk("Shutting down.")
            break
        except Exception as e:
            print(f"[Unhandled Exception]: {e}")
            time.sleep(0.5)
