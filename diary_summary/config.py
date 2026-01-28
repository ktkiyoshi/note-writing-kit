import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Config:
    notion_token: str
    notion_database_id: str
    summary_api_key: str | None


def _load_dotenv(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    data: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        data[key.strip()] = value.strip().strip('"')
    return data


def load_config() -> Config:
    env = os.environ.copy()
    env.update(_load_dotenv(Path(".env")))
    notion_token = env.get("NOTION_TOKEN", "").strip()
    notion_database_id = env.get("NOTION_DATABASE_ID", "").strip()
    summary_api_key = env.get("SUMMARY_API_KEY")
    if not notion_token or not notion_database_id:
        raise RuntimeError("NOTION_TOKEN and NOTION_DATABASE_ID are required")
    return Config(
        notion_token=notion_token,
        notion_database_id=notion_database_id,
        summary_api_key=summary_api_key,
    )
