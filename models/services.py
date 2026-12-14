"""Service layer: mengoordinasikan Product, Customer, Order, dan penyimpanan."""

from typing import Any

from exceptions.custom_exceptions import ECommerceError, EntityNotFoundError, ValidationError
from models.domain import CreditCardPayment, Customer, EWalletPayment, Order, Product
from storage.persistence import JsonStorage


class OrderService:
    def __init__(self, storage: JsonStorage) -> None:
        self.__storage: JsonStorage = storage
        self.__products: dict[str, Product] = {}
        self.__customers: dict[str, Customer] = {}
        self.__orders: list[dict[str, Any]] = []
        self.__order_counter: int = 0
        self.activity_log: list[str] = []

    # --- akses data ---
    @property
    def products(self) -> list[Product]:
        return list(self.__products.values())

    @property
    def customers(self) -> list[Customer]:
        return list(self.__customers.values())

    @property
    def order_history(self) -> list[dict[str, Any]]:
        return list(self.__orders)

    def get_product(self, product_id: str) -> Product:
        try:
            return self.__products[product_id]
        except KeyError:
            raise EntityNotFoundError(f"Produk '{product_id}' tidak ditemukan.") from None

    def get_customer(self, customer_id: str) -> Customer:
        try:
            return self.__customers[customer_id]
        except KeyError:
            raise EntityNotFoundError(f"Pelanggan '{customer_id}' tidak ditemukan.") from None

    def add_product(self, product: Product) -> None:
        if product.product_id in self.__products:
            raise ValidationError(f"ID produk '{product.product_id}' sudah dipakai.")
        self.__products[product.product_id] = product

    def add_customer(self, customer: Customer) -> None:
        self.__customers[customer.customer_id] = customer

    # --- alur bisnis utama ---
    def checkout(self, customer_id: str, cart: list[tuple[str, int]]) -> Order:
        """Proses pesanan. Dibungkus try-except-else-finally."""
        order: Order | None = None
        try:
            customer = self.get_customer(customer_id)
            self.__order_counter += 1
            order = Order(f"ORD-{self.__order_counter:04d}", customer)
            for product_id, quantity in cart:
                order.add_item(self.get_product(product_id), quantity)
            order.checkout()
        except ECommerceError as exc:
            if order is not None:
                order.status = "FAILED"
                self.__orders.append(order.to_dict())
            self.activity_log.append(f"GAGAL  : {exc.message}")
            raise
        else:
            self.__orders.append(order.to_dict())
            self.activity_log.append(
                f"SUKSES : {order.order_id} total Rp{order.grand_total:,.0f}"
            )
            self.save()
            return order
        finally:
            self.activity_log.append("Selesai memproses permintaan checkout.")

    # --- persistensi ---
    def save(self) -> None:
        self.__storage.save({
            "order_counter": self.__order_counter,
            "products": [p.to_dict() for p in self.__products.values()],
            "customers": [c.to_dict() for c in self.__customers.values()],
            "orders": self.__orders,
        })

    def load(self) -> None:
        data = self.__storage.load()
        self.__order_counter = data.get("order_counter", 0)
        self.__products = {
            d["product_id"]: Product.from_dict(d) for d in data.get("products", [])
        }
        self.__customers = {
            d["customer_id"]: Customer.from_dict(d) for d in data.get("customers", [])
        }
        self.__orders = data.get("orders", [])

    def seed_default_data(self) -> None:
        """Data awal jika berkas JSON belum ada."""
        self.add_product(Product("P001", "Laptop Gaming X1", 15_000_000, 5))
        self.add_product(Product("P002", "Mouse Wireless", 150_000, 50))
        self.add_product(Product("P003", "Keyboard Mekanik", 750_000, 20))
        self.add_product(Product.create_discounted_product(
            "P004", "Headset Pro", 600_000, 10, 25))
        self.add_customer(Customer("C001", "Budi Santoso", "budi@mail.com",
                                   CreditCardPayment("4111111111111111", 20_000_000)))
        self.add_customer(Customer("C002", "Sari Lumintang", "sari@mail.com",
                                   EWalletPayment("081234567890", 500_000)))
        self.save()
