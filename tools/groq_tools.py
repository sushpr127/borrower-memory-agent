import os
import json
import time
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_llm(prompt: str, temperature: float = 0.2) -> str:
    """Simple LLM call, returns raw string."""
    time.sleep(3)  # respect free tier rate limit
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature
    )
    return response.choices[0].message.content.strip()

def call_llm_json(prompt: str) -> dict:
    """LLM call that expects and parses JSON response."""
    raw = call_llm(prompt, temperature=0.1)
    
    # clean markdown if present
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    
    return json.loads(raw.strip())