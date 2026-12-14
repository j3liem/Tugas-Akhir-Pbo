"""Hirarki Custom Exception untuk sistem E-Commerce."""


class ECommerceError(Exception):
    """Induk semua kesalahan aplikasi E-Commerce."""

    def __init__(self, message: str = "Terjadi kesalahan pada sistem.") -> None:
        super().__init__(message)
        self.message = message


# --- Kesalahan validasi data -------------------------------------------------
class ValidationError(ECommerceError):
    """Masukan data tidak valid."""


class InvalidPriceError(ValidationError):
    """Harga produk negatif atau bukan angka."""


class InvalidStockError(ValidationError):
    """Stok produk negatif atau bukan bilangan bulat."""


class InvalidQuantityError(ValidationError):
    """Jumlah pembelian kurang dari 1."""


# --- Kesalahan alur bisnis ---------------------------------------------------
class InsufficientStockError(ECommerceError):
    """Stok tidak mencukupi untuk jumlah yang dipesan."""

    def __init__(self, product_name: str, requested: int, available: int) -> None:
        super().__init__(
            f"Stok '{product_name}' tidak cukup: diminta {requested}, "
            f"tersedia {available}."
        )
        self.requested = requested
        self.available = available


class PaymentFailedError(ECommerceError):
    """Pembayaran ditolak oleh payment gateway."""


class EntityNotFoundError(ECommerceError):
    """Data (produk/pelanggan) tidak ditemukan."""


# --- Kesalahan penyimpanan ---------------------------------------------------
class StorageError(ECommerceError):
    """Gagal membaca atau menulis berkas data."""
