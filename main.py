"""Entry point: demonstrasi interaktif sistem E-Commerce."""

from pathlib import Path

from exceptions.custom_exceptions import StorageError
from models.services import OrderService
from storage.persistence import JsonStorage

DATA_FILE = Path(__file__).parent / "data" / "app_data.json"


def build_service() -> OrderService:
    service = OrderService(JsonStorage(DATA_FILE))
    try:
        service.load()
        print(f"[INFO] Data dimuat dari {DATA_FILE.name}")
    except StorageError as exc:
        print(f"[INFO] {exc.message} -> memakai data awal.")
        service.seed_default_data()
    return service


def show_products(service: OrderService) -> None:
    print("\n=== DAFTAR PRODUK ===")
    for product in service.products:
        print(product)


def show_customers(service: OrderService) -> None:
    print("\n=== DAFTAR PELANGGAN ===")
    for c in service.customers:
        print(f"[{c.customer_id}] {c.name:<16} - {c.payment_gateway.describe()}")


def show_history(service: OrderService) -> None:
    print("\n=== RIWAYAT PESANAN ===")
    if not service.order_history:
        print("(belum ada pesanan)")
    for o in service.order_history:
        print(f"{o['order_id']} | {o['customer_id']} | {o['status']:<6} | "
              f"Rp{o['grand_total']:,.0f}")



def main() -> None:
    service = build_service()
    menu = {
        "1": ("Lihat produk", show_products),
        "2": ("Lihat pelanggan", show_customers),
        "5": ("Riwayat pesanan", show_history),
    }
    while True:
        print("\n===== SISTEM E-COMMERCE =====")
        for key, (label, _) in menu.items():
            print(f"{key}. {label}")
        print("0. Simpan & keluar")
        choice = input("Pilih menu: ").strip()
        if choice == "0":
            try:
                service.save()
                print("Data tersimpan. Sampai jumpa!")
            except StorageError as exc:
                print(f"[ERROR] {exc.message}")
            break
        if choice in menu:
            menu[choice][1](service)
        else:
            print("[ERROR] Menu tidak dikenal.")


if __name__ == "__main__":
    main()
