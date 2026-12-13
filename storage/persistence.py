"""Penyimpanan status aplikasi ke berkas JSON memakai pathlib & json."""

import json
from pathlib import Path
from typing import Any

from exceptions.custom_exceptions import StorageError


class JsonStorage:
    def __init__(self, file_path: Path) -> None:
        self.__file_path: Path = Path(file_path)

    @property
    def file_path(self) -> Path:
        return self.__file_path

    def exists(self) -> bool:
        return self.__file_path.exists()

    def save(self, data: dict[str, Any]) -> None:
        try:
            self.__file_path.parent.mkdir(parents=True, exist_ok=True)
            self.__file_path.write_text(
                json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
            )
        except OSError as exc:
            raise StorageError(f"Gagal menyimpan data: {exc}") from exc

    def load(self) -> dict[str, Any]:
        try:
            return json.loads(self.__file_path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise StorageError(f"Berkas {self.__file_path.name} tidak ditemukan.") from exc
        except json.JSONDecodeError as exc:
            raise StorageError(f"Isi berkas JSON rusak: {exc}") from exc
        except OSError as exc:
            raise StorageError(f"Gagal membaca data: {exc}") from exc

