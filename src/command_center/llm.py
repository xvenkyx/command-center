"""Model calls for Command Center. Every call goes through the LiteLLM gateway.

The gateway speaks Anthropic's Messages API, so we use the official Anthropic SDK
pointed at it. The gateway holds the provider keys, enforces the budget and picks
the real model behind each alias (see infra/litellm/config.yaml).

Usage:
    python -m command_center.llm "Say hi"                 # claude-haiku (default)
    python -m command_center.llm "Say hi" --model local   # Ollama, free
"""

from __future__ import annotations

import argparse
import os
from typing import Any

import anthropic

DEFAULT_BASE_URL = "http://localhost:4000"
DEFAULT_GATEWAY_KEY = "sk-cc-local-dev"
DEFAULT_MODEL = "claude-haiku"
MODELS = ("claude-opus", "claude-sonnet", "claude-haiku", "local")


def get_client() -> anthropic.Anthropic:
    """An Anthropic client that talks to the gateway, never to a provider directly."""
    return anthropic.Anthropic(
        base_url=os.environ.get("LITELLM_BASE_URL", DEFAULT_BASE_URL),
        api_key=os.environ.get("LITELLM_MASTER_KEY", DEFAULT_GATEWAY_KEY),
    )


def ask(
    prompt: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 4096,
    client: Any | None = None,
) -> str:
    """Send one user message and return the text of the reply."""
    client = client or get_client()
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError(f"model declined the request (model={model})")
    return "".join(block.text for block in response.content if block.type == "text")


def main() -> None:
    parser = argparse.ArgumentParser(description="Send one prompt through the LiteLLM gateway.")
    parser.add_argument("prompt")
    parser.add_argument("--model", default=DEFAULT_MODEL, choices=MODELS)
    args = parser.parse_args()
    print(ask(args.prompt, model=args.model))


if __name__ == "__main__":
    main()
