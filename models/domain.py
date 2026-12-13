models/domain.py
"""Kelas konkret: Inheritance, Composition, Aggregation, Enkapsulasi."""

from typing import Any

from exceptions.custom_exceptions import (
    InsufficientStockError,
    InvalidPriceError,
    InvalidStockError,
    ValidationError,
)
from models.base import PaymentGateway


# =============================================================================
# INHERITANCE: implementasi konkret PaymentGateway
# =============================================================================
class CreditCardPayment(PaymentGateway):
    """Pembayaran kartu kredit dengan batas limit."""

    def __init__(self, card_number: str, credit_limit: float) -> None:
        super().__init__("Kartu Kredit")
        if not (card_number.isdigit() and len(card_number) == 16):
            raise ValidationError("Nomor kartu harus 16 digit angka.")
        self.__card_number: str = card_number
        self.__credit_limit: float = float(credit_limit)

    @property
    def credit_limit(self) -> float:
        return self.__credit_limit

    def process_payment(self, amount: float) -> bool:
        if amount <= 0 or amount > self.__credit_limit:
            return False
        self.__credit_limit -= amount
        return True

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": "credit_card",
            "card_number": self.__card_number,
            "credit_limit": self.__credit_limit,
        }


class EWalletPayment(PaymentGateway):
    """Pembayaran dompet digital dengan saldo."""

    def __init__(self, phone_number: str, balance: float) -> None:
        super().__init__("E-Wallet")
        self.__phone_number: str = phone_number
        self.__balance: float = float(balance)

    @property
    def balance(self) -> float:
        return self.__balance

    def process_payment(self, amount: float) -> bool:
        if amount <= 0 or amount > self.__balance:
            return False
        self.__balance -= amount
        return True

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": "ewallet",
            "phone_number": self.__phone_number,
            "balance": self.__balance,
        }


def build_gateway(data: dict[str, Any]) -> PaymentGateway:
    """Factory: bangun gateway dari dict hasil pembacaan JSON."""
    if data.get("type") == "credit_card":
        return CreditCardPayment(data["card_number"], data["credit_limit"])
    if data.get("type") == "ewallet":
        return EWalletPayment(data["phone_number"], data["balance"])
    raise ValidationError(f"Tipe pembayaran tidak dikenal: {data.get('type')}")


# =============================================================================
# ENKAPSULASI + CLASS METHOD + STATIC METHOD
# =============================================================================
class Product:
    """Produk dengan harga & stok yang dilindungi (private + setter ter-validasi)."""

    TAX_RATE: float = 0.11  # PPN 11%

    def __init__(self, product_id: str, name: str, price: float, stock: int) -> None:
        self.__product_id: str = product_id
        self.__name: str = name
        self.__price: float = 0.0
        self.__stock: int = 0
        self.price = price   # lewat setter -> tervalidasi
        self.stock = stock   # lewat setter -> tervalidasi

    # --- Getter & Setter ---
    @property
    def product_id(self) -> str:
        return self.__product_id

    @property
    def name(self) -> str:
        return self.__name

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        if not isinstance(value, (int, float)) or value < 0:
            raise InvalidPriceError(f"Harga tidak valid: {value!r} (tidak boleh negatif).")
        self.__price = float(value)

    @property
    def stock(self) -> int:
        return self.__stock

    @stock.setter
    def stock(self, value: int) -> None:
        if not isinstance(value, int) or value < 0:
            raise InvalidStockError(f"Stok tidak valid: {value!r} (tidak boleh negatif).")
        self.__stock = value

    # --- Instance method ---
    def reduce_stock(self, quantity: int) -> None:
        if quantity > self.__stock:
            raise InsufficientStockError(self.__name, quantity, self.__stock)
        self.__stock -= quantity

    def to_dict(self) -> dict[str, Any]:
        return {
            "product_id": self.__product_id,
            "name": self.__name,
            "price": self.__price,
            "stock": self.__stock,
        }

    # --- Class method (factory / alternative constructor) ---
    @classmethod
    def create_discounted_product(
        cls, product_id: str, name: str, original_price: float,
        stock: int, discount_percent: float,
    ) -> "Product":
        if not 0 <= discount_percent <= 100:
            raise InvalidPriceError("Diskon harus di antara 0 dan 100 persen.")
        final_price = original_price * (1 - discount_percent / 100)
        return cls(product_id, f"{name} (Diskon {discount_percent:g}%)", final_price, stock)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Product":
        return cls(data["product_id"], data["name"], data["price"], data["stock"])

    # --- Static method (utilitas mandiri) ---
    @staticmethod
    def calculate_tax(amount: float, rate: float = TAX_RATE) -> float:
        return round(amount * rate, 2)

    def __str__(self) -> str:
        return (f"[{self.__product_id}] {self.__name:<32} "
                f"Rp{self.__price:>12,.0f}  stok: {self.__stock}")


class Customer:
    """Pelanggan. AGGREGATION: payment_gateway dibuat di luar lalu dilewatkan."""

    def __init__(self, customer_id: str, name: str, email: str,
                 payment_gateway: PaymentGateway) -> None:
        self.customer_id: str = customer_id
        self.name: str = name
        self.email: str = email
        self.payment_gateway: PaymentGateway = payment_gateway

    def to_dict(self) -> dict[str, Any]:
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "email": self.email,
            "payment": self.payment_gateway.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Customer":
        return cls(data["customer_id"], data["name"], data["email"],
                   build_gateway(data["payment"]))


