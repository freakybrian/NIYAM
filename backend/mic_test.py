
import sounddevice as sd

print("\nAvailable audio devices:\n")
print(sd.query_devices())

print("\nDefault microphone:")
print(sd.query_devices(kind="input"))

print("\nDefault speaker:")
print(sd.query_devices(kind="output"))