# list_devices.py
import sounddevice as sd

devices = sd.query_devices()
for i, dev in enumerate(devices):
    name = dev.get('name', '')
    in_ch = dev.get('max_input_channels', 0)
    out_ch = dev.get('max_output_channels', 0)
    print(f"{i}: {name}  (in:{in_ch}, out:{out_ch})")