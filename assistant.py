from gtts import gTTS
from playsound import playsound
import tempfile
import os

def speak_tamil_fast(text):
    tts = gTTS(text=text, lang='ta', slow=False)
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        temp_file = f.name
    tts.save(temp_file)
    playsound(temp_file)
    os.unlink(temp_file)

sentences = '''
அடுத்து இங்கிலீஷ் class la மாஸ் காட்ரோ,
class la உள்ள யல்லா வாயும் போலக வைக்குறோம்.
'''

speak_tamil_fast(sentences)