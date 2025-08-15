import httpx
import json
import re
from pathlib import Path
from typing import List, Dict, Any

from app.core.config import settings
from app.models.analysis import AnalysisKind

PROMPT_DIR = Path(__file__).parent.parent.parent / "packages" / "shared" / "prompts"

def _load_prompt(kind: AnalysisKind, prompt_type: str) -> str:
    """Loads a prompt from the shared prompts directory."""
    prompt_path = PROMPT_DIR / f"{kind.value.upper()}_{prompt_type}.prompt"
    return prompt_path.read_text()

async def transcribe_audio_file(file_path: Path) -> str:
    """
    Transcribes an audio file using the OpenAI Whisper API.
    """
    async with httpx.AsyncClient() as client:
        files = {'file': (file_path.name, file_path.open('rb'), 'audio/mpeg')} # Adjust mime type if needed
        data = {'model': settings.WHISPER_API_MODEL}
        headers = {'Authorization': f'Bearer {settings.OPENAI_API_KEY}'}

        response = await client.post(
            "https://api.openai.com/v1/audio/transcriptions",
            files=files,
            data=data,
            headers=headers,
            timeout=300 # 5 minutes timeout for transcription
        )
        response.raise_for_status()
        return response.json()["text"]

async def analyze_text(text: str, kind: AnalysisKind) -> Dict[str, Any] | List[Any]:
    """
    Analyzes text using the OpenAI Chat Completions API (GPT-4o).
    """
    system_prompt = _load_prompt(kind, "system")
    user_prompt = _load_prompt(kind, "user").format(text=text)

    async with httpx.AsyncClient() as client:
        headers = {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.LLM_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.2, # Lower temperature for more deterministic, factual output
        }
        # For JSON-only tasks, enforce JSON mode
        if kind in [AnalysisKind.SENTIMENT, AnalysisKind.KEYWORDS]:
            payload["response_format"] = {"type": "json_object"}

        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            json=payload,
            headers=headers,
            timeout=120
        )
        response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]

        if kind in [AnalysisKind.SENTIMENT, AnalysisKind.KEYWORDS]:
            return _parse_json_from_llm(content)
        else:
            return {"summary_markdown": content}


def _parse_json_from_llm(content: str) -> Dict[str, Any] | List[Any]:
    """
    Parses JSON from the LLM output, with fallbacks.
    """
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # Fallback 1: Try to extract the largest JSON block using regex
        json_match = re.search(r'\[.*\]|\{.*\}', content, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass # Fallback failed

    # If all parsing fails, raise an error
    raise ValueError("Failed to parse valid JSON from LLM output.")
