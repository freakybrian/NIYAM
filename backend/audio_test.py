
import sounddevice as sd

MIC_DEVICE = 1
SPEAKER_DEVICE = 5
SAMPLE_RATE = 44100
DURATION = 5

print("NIYAM Audio Test")
print("----------------")

print("\nSpeak something for 5 seconds...")

recording = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    device=MIC_DEVICE
)

sd.wait()

print("Recording completed!")

print("\nPlaying your recorded voice through JBL headset...")

sd.play(
    recording,
    samplerate=SAMPLE_RATE,
    device=SPEAKER_DEVICE
)

sd.wait()

print("\nAudio test completed!")