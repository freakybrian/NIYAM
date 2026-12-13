
import os
import asyncio
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-4-live"

async def main():

    if not API_KEY:
        print("Gemini API key not found!")
        return

    client = genai.Client(
        api_key=API_KEY,
        http_options={"api_version": "v1beta"}
    )

    print("Connecting to NIYAM Live...")

    try:
        async with client.aio.live.connect(
            model=MODEL,
            config={"response_modalities": ["AUDIO"]}
        ) as session:

            print("NIYAM Live connected successfully!")

            await session.send_realtime_input(
                text="Introduce yourself as NIYAM, your multilingual banking assistant."
            )

            print("Waiting for NIYAM's response...")

            async for response in session.receive():

                content = response.server_content

                if content:
                    if content.output_transcription:
                        print("NIYAM:", content.output_transcription.text)

                    if content.model_turn:
                        for part in content.model_turn.parts:
                            if part.inline_data:
                                print("Audio response received!")

                    if content.turn_complete:
                        print("Live response completed.")
                        break

    except Exception as e:
        print("Gemini Live error:")
        print(e)

if __name__ == "__main__":
    asyncio.run(main())
