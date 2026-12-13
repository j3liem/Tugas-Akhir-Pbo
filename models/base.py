"""Kelas induk abstrak (kontrak) untuk sistem pembayaran."""

from abc import ABC, abstractmethod
from typing import Any


class PaymentGateway(ABC):
    """Kontrak yang WAJIB di-override oleh setiap metode pembayaran."""

    def __init__(self, provider_name: str) -> None:
        self._provider_name: str = provider_name

    @property
    def provider_name(self) -> str:
        return self._provider_name

    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        """Proses pembayaran. Return True jika berhasil, False jika ditolak."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Ubah status gateway menjadi dict agar bisa disimpan ke JSON."""

    def describe(self) -> str:
        """Metode konkret yang diwariskan apa adanya (reusability)."""
        return f"Metode pembayaran: {self._provider_name}"
