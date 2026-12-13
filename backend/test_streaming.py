
import os
import asyncio
import sounddevice as sd
import numpy as np
import queue
import threading

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
# Load NIYAM's permanent instructions
with open("niyam_instructions.txt", "r", encoding="utf-8") as file:
    NIYAM_INSTRUCTIONS = file.read()
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-4-live"

MIC_DEVICE = 1
SPEAKER_DEVICE = 5

INPUT_RATE = 16000
OUTPUT_RATE = 24000

CHUNK_SIZE = 1600  # 100 milliseconds

audio_queue = queue.Queue(maxsize=30)
interrupt_event = threading.Event()


def create_audio_callback():

    state = {
        "current": None,
        "offset": 0
    }

    def callback(outdata, frames, time, status):

        outdata.fill(0)

        # Stop current playback when Gemini detects interruption.
        if interrupt_event.is_set():

            state["current"] = None
            state["offset"] = 0

            while not audio_queue.empty():
                try:
                    audio_queue.get_nowait()
                except queue.Empty:
                    break

            interrupt_event.clear()
            return

        written = 0

        while written < frames:

            if state["current"] is None:

                try:
                    data = audio_queue.get_nowait()
                    state["current"] = np.frombuffer(
                        data, dtype=np.int16
                    )
                    state["offset"] = 0

                except queue.Empty:
                    break

            current = state["current"]

            remaining = len(current) - state["offset"]
            count = min(frames - written, remaining)

            outdata[written:written + count, 0] = (
                current[state["offset"]:state["offset"] + count]
            )

            written += count
            state["offset"] += count

            if state["offset"] >= len(current):
                state["current"] = None
                state["offset"] = 0

    return callback


async def send_microphone(session, stream):

    print("\nMicrophone active. Speak naturally.")

    while True:

        audio_chunk, overflowed = await asyncio.to_thread(
            stream.read, CHUNK_SIZE
        )

        if overflowed:
            print("Microphone buffer overflow!")

        await session.send_realtime_input(
            audio=types.Blob(
                data=audio_chunk.tobytes(),
                mime_type="audio/pcm;rate=16000"
            )
        )


async def receive_gemini(session):

    print("Waiting for NIYAM's response...")

    while True:

        async for response in session.receive():

            content = response.server_content

            if not content:
                continue

            # Handle barge-in.
            if content.interrupted:
                print("\n[INTERRUPTED] NIYAM stopped speaking.")
                interrupt_event.set()

            # Receive and queue all audio chunks.
            if content.model_turn:

                for part in content.model_turn.parts:

                    if part.inline_data:

                        try:
                            audio_queue.put_nowait(
                                part.inline_data.data
                            )

                        except queue.Full:
                            print("Playback queue full; dropping audio.")

            if content.input_transcription:
                print(
                    "\nYou: ",
                    content.input_transcription.text,
                    end=""
                )

            if content.output_transcription:
                print(
                    "\nNIYAM: ",
                    content.output_transcription.text,
                    end=""
                )

            if content.turn_complete:
                print("\n[NIYAM finished this response]")


async def main():

    if not API_KEY:
        print("Gemini API key not found!")
        return

    client = genai.Client(
        api_key=API_KEY,
        http_options={"api_version": "v1beta"}
    )

    print("\nConnecting to NIYAM Live...")

    try:

        async with client.aio.live.connect(
            model=MODEL,
            config={
                "response_modalities": ["AUDIO"],
                "system_instruction": NIYAM_INSTRUCTIONS
            }
        ) as session:

            print("NIYAM connected successfully!")

            with sd.InputStream(
                samplerate=INPUT_RATE,
                channels=1,
                dtype="int16",
                device=MIC_DEVICE,
                blocksize=CHUNK_SIZE
            ) as mic_stream:

                with sd.OutputStream(
                    samplerate=OUTPUT_RATE,
                    channels=1,
                    dtype="int16",
                    device=SPEAKER_DEVICE,
                    callback=create_audio_callback()
                ):

                    print("\n================================")
                    print("NIYAM VOICE CONVERSATION ACTIVE")
                    print("Speak to NIYAM. Interrupt anytime.")
                    print("Press Ctrl+C to exit.")
                    print("================================\n")

                    await asyncio.gather(
                        send_microphone(session, mic_stream),
                        receive_gemini(session)
                    )

    except asyncio.CancelledError:
        pass

    except Exception as e:
        print("\nNIYAM Voice Error:")
        print(e)


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nNIYAM conversation stopped.")
