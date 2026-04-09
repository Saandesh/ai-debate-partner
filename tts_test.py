from gtts import gTTS
import os

def speak_text(text, filename="reply.mp3"):
    # Convert text to speech
    tts = gTTS(text=text, lang='en')
    tts.save(filename)
    print(f"✅ Saved audio as {filename}")
    
    # Play the audio file (Windows)
    os.system(f"start {filename}")  # For Mac use: os.system(f"afplay {filename}")

if __name__ == "__main__":
    # Example text to test TTS
    sample_reply = "Artificial intelligence creates both challenges and opportunities in modern jobs."
    speak_text(sample_reply)