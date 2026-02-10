
import os
from typing import List, Dict, Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, root_validator
import math
import requests

app = FastAPI(title="BFHL API")

OFFICIAL_EMAIL = os.getenv("OFFICIAL_EMAIL", "your_email@chitkara.edu.in")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ---------- Utility Functions ----------

def fibonacci_series(n: int) -> List[int]:
    if n < 0:
        raise ValueError("Fibonacci input must be non-negative.")
    if n == 0:
        return []
    if n == 1:
        return [0]

    series = [0, 1]
    while len(series) < n:
        series.append(series[-1] + series[-2])
    return series

def filter_primes(arr: List[int]) -> List[int]:
    def is_prime(x: int) -> bool:
        if x < 2:
            return False
        for i in range(2, int(math.sqrt(x)) + 1):
            if x % i == 0:
                return False
        return True

    return [x for x in arr if is_prime(x)]

def compute_lcm(arr: List[int]) -> int:
    def lcm(a, b):
        return abs(a * b) // math.gcd(a, b)

    result = arr[0]
    for num in arr[1:]:
        result = lcm(result, num)
    return result

def compute_hcf(arr: List[int]) -> int:
    result = arr[0]
    for num in arr[1:]:
        result = math.gcd(result, num)
    return result

# ---------- AI Integration ----------

def ask_gemini(question: str) -> str:
    if not GEMINI_API_KEY:
        # Fallback minimal response if key not configured
        return "AI_KEY_NOT_CONFIGURED"

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={GEMINI_API_KEY}"

    payload = {
        "contents": [{"parts": [{"text": question}]}]
    }

    response = requests.post(url, json=payload, timeout=10)
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="AI service failure")

    data = response.json()
    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        # Ensure single word output
        return text.strip().split()[0]
    except Exception:
        return "UNKNOWN"

# ---------- Request Schema ----------

class BFHLRequest(BaseModel):
    fibonacci: int | None = None
    prime: List[int] | None = None
    lcm: List[int] | None = None
    hcf: List[int] | None = None
    AI: str | None = None

    @root_validator(pre=True)
    def validate_single_key(cls, values):
        provided = [k for k, v in values.items() if v is not None]
        if len(provided) != 1:
            raise ValueError("Exactly one key must be provided.")
        return values

# ---------- Routes ----------

@app.get("/health")
def health():
    return {
        "is_success": True,
        "official_email": OFFICIAL_EMAIL
    }

@app.post("/bfhl")
def bfhl(req: BFHLRequest):
    try:
        if req.fibonacci is not None:
            data = fibonacci_series(req.fibonacci)

        elif req.prime is not None:
            if not req.prime:
                raise ValueError("Array cannot be empty.")
            data = filter_primes(req.prime)

        elif req.lcm is not None:
            if not req.lcm:
                raise ValueError("Array cannot be empty.")
            data = compute_lcm(req.lcm)

        elif req.hcf is not None:
            if not req.hcf:
                raise ValueError("Array cannot be empty.")
            data = compute_hcf(req.hcf)

        elif req.AI is not None:
            data = ask_gemini(req.AI)

        else:
            raise ValueError("Invalid request")

        return {
            "is_success": True,
            "official_email": OFFICIAL_EMAIL,
            "data": data
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")
