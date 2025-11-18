import pyttsx3

def speak(text):
    engine = pyttsx3.init()
    
    # Ultra fast settings
    engine.setProperty('rate', 130)  # Very fast speech (default is 200)
    engine.setProperty('volume', 1.0)  # Maximum volume
    
    # Try to find Tamil voice
    voices = engine.getProperty('voices')
    for voice in voices:
        if any(lang in voice.name.lower() for lang in ['tamil', 'india', 'hindi']):
            engine.setProperty('voice', voice.id)
            break
    
    engine.say(text)
    engine.runAndWait()
