"""One tiny call to a provider, to prove the key in your local .env works. Prints the reply, never the key.

python scripts\\check_provider.py openrouter/google/gemma-4-31b-it:free
python scripts\\check_provider.py groq/openai/gpt-oss-120b
"""

from __future__ import annotations

import sys

from incident_agent.llm.client import LLMConfigError, LLMUnavailable, _load_dotenv
from incident_agent.measure import spec


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python scripts/check_provider.py <provider>/<model>")
        return 2
    _load_dotenv()  # reads .env from the project root; values stay in this process only
    try:
        client = spec.build_one(spec.parse(argv[1]))
    except (ValueError, LLMConfigError) as exc:
        print(f"NOT READY: {exc}")
        return 1
    try:
        reply = client.chat([{"role": "user", "content": "Reply with exactly: pong"}], temperature=0.0)
    except LLMUnavailable as exc:
        print(f"PROVIDER UNAVAILABLE (rate limit, wrong model id or no network): {exc}")
        return 1
    print(f"OK {argv[1]} -> {(reply.content or '').strip()[:80]!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
