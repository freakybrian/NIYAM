
import os
import asyncio
import sounddevice as sd
import numpy as np

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-4-live"

MIC_DEVICE = 1
SPEAKER_DEVICE = 5

INPUT_RATE = 16000
OUTPUT_RATE = 24000
RECORD_SECONDS = 5


async def main():

    if not API_KEY:
        print("Gemini API key not found!")
        return

    client = genai.Client(
        api_key=API_KEY,
        http_options={"api_version": "v1beta"}
    )

    print("\nConnecting to NIYAM...")

    try:
        async with client.aio.live.connect(
            model=MODEL,
            config={"response_modalities": ["AUDIO"]}
        ) as session:

            print("Connected successfully!")

            print("\nSpeak your question after the beep...")
            sd.sleep(1000)

            recording = sd.rec(
                int(RECORD_SECONDS * INPUT_RATE),
                samplerate=INPUT_RATE,
                channels=1,
                dtype="int16",
                device=MIC_DEVICE
            )

            sd.wait()

            print("Recording completed!")
            print("Sending your voice to NIYAM...")

            audio_bytes = recording.tobytes()

            await session.send_realtime_input(
                audio=types.Blob(
                    data=audio_bytes,
                    mime_type="audio/pcm;rate=16000"
                )
            )

            print("\nNIYAM is thinking...")

            audio_chunks = []
            transcript = []

            async for response in session.receive():

                content = response.server_content

                if content:

                    if content.output_transcription:
                        transcript.append(
                            content.output_transcription.text
                        )

                    if content.model_turn:
                        for part in content.model_turn.parts:
                            if part.inline_data:
                                audio_chunks.append(
                                    part.inline_data.data
                                )

                    if content.turn_complete:
                        break

            print("\nNIYAM says:")
            print("".join(transcript))

            if audio_chunks:
                audio_data = b"".join(audio_chunks)

                audio_array = np.frombuffer(
                    audio_data,
                    dtype=np.int16
                )

                print("\nPlaying NIYAM's voice...")

                sd.play(
                    audio_array,
                    samplerate=OUTPUT_RATE,
                    device=SPEAKER_DEVICE
                )

                sd.wait()

                print("\nVoice conversation completed!")

            else:
                print("No audio response received.")

    except Exception as e:
        print("\nNIYAM Voice Error:")
        print(e)


if __name__ == "__main__":
    asyncio.run(main())
