
from google import genai
from dotenv import load_dotenv
import os

# Load API key from .env
load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

print("Testing NIYAM multilingual embeddings...")

response = client.models.embed_content(
    model="gemini-embedding-2",
    contents="What are the operational guidelines for Model Solar Village under PM Surya Ghar?"
)

embedding = response.embeddings[0].values

print("\nEmbedding generated successfully!")
print("Number of dimensions:", len(embedding))
print("First 5 values:", embedding[:5])
