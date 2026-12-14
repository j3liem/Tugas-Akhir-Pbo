"""Entry point: demonstrasi interaktif sistem E-Commerce."""

from pathlib import Path

from exceptions.custom_exceptions import ECommerceError, StorageError
from models.domain import Product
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


def place_order(service: OrderService, customer_id: str,
                cart: list[tuple[str, int]]) -> None:
    """Jalankan checkout dan tampilkan hasilnya tanpa membuat program crash."""
    try:
        order = service.checkout(customer_id, cart)
    except ECommerceError as exc:
        print(f"[DITOLAK] {type(exc).__name__}: {exc.message}")
    else:
        print(f"[BERHASIL] {order.order_id} | subtotal Rp{order.subtotal:,.0f} | "
              f"pajak Rp{order.tax:,.0f} | total Rp{order.grand_total:,.0f}")


def interactive_order(service: OrderService) -> None:
    show_customers(service)
    customer_id = input("ID pelanggan: ").strip().upper()
    cart: list[tuple[str, int]] = []
    show_products(service)
    while True:
        pid = input("ID produk (kosong = selesai): ").strip().upper()
        if not pid:
            break
        try:
            qty = int(input("Jumlah: "))
        except ValueError:
            print("[ERROR] Jumlah harus berupa angka bulat.")
            continue
        cart.append((pid, qty))
    place_order(service, customer_id, cart)


def add_discount_product(service: OrderService) -> None:
    try:
        product = Product.create_discounted_product(
            input("ID produk baru: ").strip().upper(),
            input("Nama: ").strip(),
            float(input("Harga asli: ")),
            int(input("Stok: ")),
            float(input("Diskon (%): ")),
        )
        service.add_product(product)
        service.save()
    except ValueError:
        print("[ERROR] Angka tidak valid.")
    except ECommerceError as exc:
        print(f"[DITOLAK] {type(exc).__name__}: {exc.message}")
    else:
        print(f"[BERHASIL] Produk ditambahkan: {product}")


def run_exception_demo(service: OrderService) -> None:
    """Simulasi otomatis berbagai eksepsi untuk sesi presentasi."""
    scenarios = [
        ("1. Pesanan valid (C001, 1 laptop + 2 mouse)", "C001", [("P001", 1), ("P002", 2)]),
        ("2. Stok tidak cukup (50 laptop)", "C001", [("P001", 50)]),
        ("3. Saldo e-wallet kurang (C002 beli laptop)", "C002", [("P001", 1)]),
        ("4. Produk tidak ada (P999)", "C001", [("P999", 1)]),
        ("5. Jumlah tidak valid (0)", "C001", [("P002", 0)]),
        ("6. Pelanggan tidak ada (C999)", "C999", [("P002", 1)]),
    ]
    for title, customer_id, cart in scenarios:
        print(f"\n--- {title}")
        place_order(service, customer_id, cart)
    print("\n--- 7. Setter menolak harga negatif")
    try:
        service.get_product("P002").price = -5000
    except ECommerceError as exc:
        print(f"[DITOLAK] {type(exc).__name__}: {exc.message}")
    print("\n--- Log aktivitas")
    for line in service.activity_log:
        print("  ", line)


def main() -> None:
    service = build_service()
    menu = {
        "1": ("Lihat produk", show_products),
        "2": ("Lihat pelanggan", show_customers),
        "3": ("Buat pesanan", interactive_order),
        "4": ("Tambah produk diskon", add_discount_product),
        "5": ("Riwayat pesanan", show_history),
        "6": ("Demo simulasi eksepsi otomatis", run_exception_demo),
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
