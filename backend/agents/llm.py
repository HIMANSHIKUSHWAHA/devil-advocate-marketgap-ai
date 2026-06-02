"""
Unified LLM layer — Groq (free) primary, Gemini Flash fallback.
Both are free. No credit card needed.
"""

import os
import json
from groq import AsyncGroq
from google import genai
from google.genai import types

# Groq models ranked by capability (all free)
GROQ_MODELS = [
    "llama-3.3-70b-versatile",    # Best reasoning
    "llama3-70b-8192",            # Fallback
    "llama-3.1-8b-instant",       # Fast fallback
]

GEMINI_MODEL = "gemini-2.5-flash"


async def call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 1200) -> str:
    """
    Call LLM with automatic provider selection and fallback.
    Priority: Groq (free) → Gemini Flash (free)
    """
    groq_key = os.getenv("GROQ_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    # Try Groq first (fastest, free)
    if groq_key:
        try:
            return await _call_groq(system_prompt, user_prompt, max_tokens, groq_key)
        except Exception as e:
            print(f"[LLM] Groq failed: {e}, falling back to Gemini")

    # Fallback to Gemini Flash (free)
    if gemini_key:
        try:
            return await _call_gemini(system_prompt, user_prompt, max_tokens, gemini_key)
        except Exception as e:
            print(f"[LLM] Gemini failed: {e}")

    raise RuntimeError("No LLM API key configured. Set GROQ_API_KEY or GEMINI_API_KEY in .env")


async def call_llm_json(system_prompt: str, user_prompt: str, max_tokens: int = 1500) -> dict:
    """Call LLM and parse response as JSON."""
    raw = await call_llm(system_prompt, user_prompt, max_tokens)

    # Strip markdown code fences
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]  # remove opening fence
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)

    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        # Try to find JSON in the response
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            try:
                return json.loads(text[start:end])
            except json.JSONDecodeError:
                pass
        return {"raw_response": raw, "parse_error": True}


async def _call_groq(system_prompt: str, user_prompt: str, max_tokens: int, api_key: str) -> str:
    client = AsyncGroq(api_key=api_key)

    for model in GROQ_MODELS:
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=max_tokens,
                temperature=0.7,
            )
            return response.choices[0].message.content
        except Exception as e:
            if "rate_limit" in str(e).lower() or "429" in str(e):
                continue  # try next model
            raise

    raise RuntimeError("All Groq models rate-limited")


async def _call_gemini(system_prompt: str, user_prompt: str, max_tokens: int, api_key: str) -> str:
    client = genai.Client(api_key=api_key)

    response = await client.aio.models.generate_content(
        model=GEMINI_MODEL,
        contents=f"{user_prompt}",
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            max_output_tokens=max_tokens,
            temperature=0.7,
        ),
    )
    return response.text
