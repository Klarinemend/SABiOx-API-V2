import tomllib   # Python 3.11+
import os
from pathlib import Path

def load_secrets():
    secrets_path = Path("secrets.toml")
    if not secrets_path.exists():
        return

    with open(secrets_path, "rb") as f:
        data = tomllib.load(f)

    if "gemini" in data:
        os.environ.setdefault("GEMINI_API_KEY", data["gemini"].get("api_key", ""))

    if "lmstudio" in data:
        os.environ.setdefault("LMSTUDIO_BASE_URL", data["lmstudio"].get("base_url", ""))
        os.environ.setdefault("LMSTUDIO_MODEL", data["lmstudio"].get("model", ""))
