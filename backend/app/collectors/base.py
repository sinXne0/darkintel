from abc import ABC, abstractmethod
from typing import Any


class BaseCollector(ABC):
    name: str
    mode: str

    @abstractmethod
    def fetch(self) -> Any:
        raise NotImplementedError

    @abstractmethod
    def parse(self, payload: Any) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def normalize(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def dedup(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        raise NotImplementedError

