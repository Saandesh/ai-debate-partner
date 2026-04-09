import sounddevice as sd
import vosk
import queue, sys, json

# ✅ Set your mic index here (from the list above)
DEVICE_INDEX = 1

q = queue.Queue()
model = vosk.Model("model")

def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                       channels=1, callback=callback, device=DEVICE_INDEX):
    print("🎤 Speak now...")
    rec = vosk.KaldiRecognizer(model, 16000)
    for _ in range(int(5 * 16000 / 8000)):
        data = q.get()
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            print("✅ Transcribed:", result.get("text", ""))
            break
    print("✅ Final:", json.loads(rec.FinalResult()).get("text", ""))