import sounddevice as sd
import vosk
import sys
import queue
import json

# Load the Vosk model
print("📦 Loading Vosk model...")
model = vosk.Model("model")  # folder name must be "model"
print("✅ Model Loaded")

q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

# Record and transcribe
def record_and_transcribe(duration=5):
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                           channels=1, callback=callback):
        print("🎤 Speak now...")
        rec = vosk.KaldiRecognizer(model, 16000)
        for _ in range(int(duration * 16000 / 8000)):
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                return result.get("text", "")
        result = json.loads(rec.FinalResult())
        return result.get("text", "")

if __name__ == "__main__":
    text = record_and_transcribe(5)  # record 5 seconds
    print("📝 You said:", text)