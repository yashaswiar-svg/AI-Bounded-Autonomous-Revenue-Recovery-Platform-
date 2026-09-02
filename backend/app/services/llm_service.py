"""
LLM Service wrapper for REVIVE AI.
Provides OpenAI integration for diagnosis and decision-making,
with robust automatic fallback mode when API key is missing.
"""

import os
import json
from typing import Dict, Any, Optional, Tuple


class LLMService:
    """
    Manages LLM API calls with structured Pydantic/JSON output.
    Automatically degrades to FALLBACK mode when OPENAI_API_KEY is not configured.
    """

    @classmethod
    def get_ai_mode(cls) -> str:
        """Return 'LLM' if OPENAI_API_KEY is configured, else 'FALLBACK'."""
        key = os.getenv("OPENAI_API_KEY", "").strip()
        return "LLM" if key and not key.startswith("your-") and len(key) > 10 else "FALLBACK"

    @classmethod
    def is_available(cls) -> bool:
        """Check if live LLM integration is active."""
        return cls.get_ai_mode() == "LLM"

    @classmethod
    def generate_completion(
        cls,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2
    ) -> Tuple[Optional[str], str]:
        """
        Execute completion with OpenAI API if configured.

        Args:
            system_prompt: System prompt instructing the model
            user_prompt: User context prompt
            temperature: Sampling temperature

        Returns:
            Tuple of (response_text_or_none, mode_used)
        """
        if not cls.is_available():
            return None, "FALLBACK"

        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        model_name = os.getenv("LLM_MODEL", "gpt-4o-mini")

        try:
            import httpx
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": model_name,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": temperature,
                "response_format": {"type": "json_object"},
            }

            with httpx.Client(timeout=15.0) as client:
                resp = client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers=headers,
                    json=payload,
                )

            if resp.status_code == 200:
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                return content, "LLM"
            else:
                print(f"⚠️  LLM API returned status {resp.status_code}: {resp.text}")
                return None, "FALLBACK"

        except Exception as e:
            print(f"⚠️  LLM Service exception: {e}. Falling back to deterministic logic.")
            return None, "FALLBACK"
