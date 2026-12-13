"""Kelas konkret: Inheritance, Composition, Aggregation, Enkapsulasi."""

from typing import Any

from exceptions.custom_exceptions import (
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


