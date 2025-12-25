from groq import Groq
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize client lazily to avoid errors if key is missing
client = None

def get_client():
    global client
    if client is None:
        if not GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY not found. Please set it in a .env file or as an environment variable.\n"
                "Create a .env file in the AURA directory with: GROQ_API_KEY=your_api_key_here"
            )
        client = Groq(api_key=GROQ_API_KEY)
    return client

def ask_general(prompt):
    response = get_client().chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "Answer briefly in 1–2 sentences."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=200
    )
    return response.choices[0].message.content.strip()

# Optional: for future task planning features
def ask_plan(task):
    response = get_client().chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "Return ONLY valid JSON for OS actions."},
            {"role": "user", "content": task}
        ]
    )
    return response.choices[0].message.content.strip()