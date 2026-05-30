from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AuthResult:
    ok: bool
    message: str
    account_name: str | None = None


@dataclass
class PublishResult:
    success: bool
    post_id: str | None = None
    post_url: str | None = None
    error: str | None = None


class PlatformAdapter(ABC):
    platform_id: str
    platform_name: str

    @abstractmethod
    async def check_auth(self) -> AuthResult: ...

    @abstractmethod
    async def publish(self, article: dict, draft: bool = True) -> PublishResult: ...

    @abstractmethod
    async def upload_image(self, image_path: str) -> str: ...
