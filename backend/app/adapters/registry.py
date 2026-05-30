from app.adapters.base import PlatformAdapter

_adapters: dict[str, PlatformAdapter] = {}


def register(adapter: PlatformAdapter) -> None:
    _adapters[adapter.platform_id] = adapter


def get(platform_id: str) -> PlatformAdapter | None:
    return _adapters.get(platform_id)


def all_ids() -> list[str]:
    return list(_adapters.keys())
