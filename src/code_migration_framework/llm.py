from __future__ import annotations

import os
from pathlib import Path
from typing import Any


def load_dotenv_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("'\"")
    return values


def load_azure_openai_settings(env_path: Path | None = None) -> dict[str, str]:
    merged: dict[str, str] = {}
    if env_path is not None:
        merged.update(load_dotenv_file(env_path))

    for key in [
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_VERSION",
        "AZURE_OPENAI_DEPLOYMENT_NAME",
    ]:
        if key in os.environ:
            merged[key] = os.environ[key]
    return merged


def build_azure_openai_client(settings: dict[str, str]) -> Any | None:
    if not settings:
        return None

    api_key = settings.get("AZURE_OPENAI_API_KEY")
    endpoint = settings.get("AZURE_OPENAI_ENDPOINT")
    api_version = settings.get("AZURE_OPENAI_API_VERSION")
    deployment_name = settings.get("AZURE_OPENAI_DEPLOYMENT_NAME")
    if not all([api_key, endpoint, api_version, deployment_name]):
        return None

    try:
        from openai import AzureOpenAI
    except ImportError as exc:  # pragma: no cover - depends on installed packages
        raise RuntimeError(
            "The openai package is required for Azure OpenAI support. Install project dependencies first."
        ) from exc

    client = AzureOpenAI(
        api_key=api_key,
        azure_endpoint=endpoint,
        api_version=api_version,
    )

    def invoke(prompt: str) -> str:
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content or ""

    return type("AzureOpenAIClient", (), {"invoke": staticmethod(invoke)})()
