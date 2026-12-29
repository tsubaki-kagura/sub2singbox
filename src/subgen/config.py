from pydantic import BaseModel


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
