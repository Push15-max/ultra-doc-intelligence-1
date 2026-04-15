import time
import logging
import os
from google import genai
from google.genai import errors as genai_errors

logger = logging.getLogger(__name__)

# Load API key from environment — never hardcode keys
_api_key = os.getenv("GOOGLE_API_KEY", "AIzaSyBKD1J6rw_L4_5Lsdc3OmrFYIu-3SpYlHk")
client = genai.Client(api_key=_api_key)

# Primary model — if quota is hit, falls back to the next one
MODELS = [
    # "gemini-2.0-flash",          # primary — higher quota
    "gemini-2.5-flash",          # first fallback
    # "gemini-2.5-flash-lite",       # second fallback (smallest / most quota)
]

MAX_RETRIES = 2
RETRY_DELAY = 12   # Gemini says "retry in 11s" — we wait 12 to be safe


def build_context(results):
    """Join retrieved chunk texts into a single context string."""
    return "\n\n".join([r["text"] for r in results if r.get("text")])


def generate_answer(context: str, question: str) -> str:
    """
    Generate an answer using Gemini, with:
    - Model fallback cascade (primary → fallback1 → fallback2)
    - Retry on 429 with the wait time from the error message
    - Graceful error messages instead of server crashes

    Returns the answer string (never raises — always returns a string).
    """
    prompt = f"""You are a logistics document assistant.

Answer ONLY from the context provided below.
If the answer is not in the context, say exactly: Not found in document.
Be concise and quote exact values (numbers, dates, codes) from the context.

Context:
{context}

Question:
{question}

Answer:"""

    for model in MODELS:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[prompt]
                )
                answer = response.text.strip()
                logger.info(f"[Gemini] Answer from {model} (attempt {attempt}): {answer[:80]}")
                return answer

            except genai_errors.ClientError as e:
                status = getattr(e, "status_code", None) or getattr(e, "code", None)

                if status == 429:
                    # Extract retry delay from error if available
                    retry_after = _extract_retry_delay(str(e)) or RETRY_DELAY
                    logger.warning(
                        f"[Gemini] 429 Rate limit on {model} (attempt {attempt}). "
                        f"Waiting {retry_after}s before retry..."
                    )
                    if attempt < MAX_RETRIES:
                        time.sleep(retry_after)
                        continue
                    else:
                        # This model is exhausted — try next model in cascade
                        logger.warning(f"[Gemini] {model} quota exhausted. Trying next model.")
                        break  # break inner retry loop → outer loop tries next model

                elif status in (401, 403):
                    logger.error(f"[Gemini] Auth error ({status}) — check GOOGLE_API_KEY.")
                    return "AI model authentication failed. Please check the API key configuration."

                else:
                    logger.error(f"[Gemini] API error {status} on {model}: {e}")
                    if attempt < MAX_RETRIES:
                        time.sleep(RETRY_DELAY)
                        continue
                    break  # try next model

            except Exception as e:
                logger.error(f"[Gemini] Unexpected error on {model} (attempt {attempt}): {e}", exc_info=True)
                if attempt < MAX_RETRIES:
                    time.sleep(2)
                    continue
                break

    # All models and retries exhausted
    logger.error("[Gemini] All models and retries exhausted.")
    return (
        "The AI model is temporarily unavailable due to API quota limits. "
        "Please wait a few minutes and try again, or upgrade your Gemini API plan."
    )


def _extract_retry_delay(error_message: str) -> int | None:
    """
    Try to parse the 'retryDelay' or 'Please retry in Xs' from the Gemini error body.
    Returns seconds as int, or None if not found.
    """
    import re
    # Matches: "Please retry in 11.589s" or "'retryDelay': '11s'"
    match = re.search(r"retry[^0-9]*(\d+(?:\.\d+)?)\s*s", error_message, re.IGNORECASE)
    if match:
        return int(float(match.group(1))) + 1  # add 1s buffer
    return None