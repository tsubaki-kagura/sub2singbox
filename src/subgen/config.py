from pydantic import BaseModel
from dotenv import load_dotenv
from pathlib import Path

import os


load_dotenv()


class Config:
    SUBSCRIPTIONS_DIRECTORY: Path = Path(os.getenv('SUBSCRIPTIONS_DIRECTORY', 'subscriptions'))
    SUBSCRIPTION_TEMPLATE_FILE: Path = Path(os.getenv('SUBSCRIPTION_TEMPLATE_FILE', 'templates/config.json'))


class UTLS(BaseModel):
    enabled: bool = True
    fingerprint: str


class Reality(BaseModel):
    enabled: bool = True
    public_key: str
    short_id: str


class TLS(BaseModel):
    enabled: bool = True
    server_name: str
    utls: UTLS
    reality: Reality | None = None


class Transport(BaseModel):
    type: str
    path: str
    headers: dict[str, str]
