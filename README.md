# Sistem E-Commerce (Capstone Project)

Aplikasi konsol E-Commerce berbasis Python yang menerapkan konsep OOP
dan penanganan eksepsi.

## Anggota Kelompok
1. Jeremi Liem – Ketua & Integrator
2. Russell Roring – Payment Gateway
3. Johannes Talahatu – Produk & Pelanggan
4. Keith Mbatono – Pesanan & Tampilan
5. Clark Tumbel – Service Layer & Transaksi

## Syarat
- Python 3.10 atau lebih baru

## Cara Menjalankan
```bash
python main.py
```

## Struktur Proyek
```
capstone_project/
├── main.py                      # Menu interaktif (entry point)
├── data/app_data.json           # Data tersimpan (JSON)
├── exceptions/custom_exceptions.py  # Hirarki custom exception
├── models/
│   ├── base.py                  # Kelas abstrak PaymentGateway
│   ├── domain.py                # Payment, Product, Customer, Order
│   └── services.py              # OrderService (alur checkout)
└── storage/persistence.py       # Simpan/muat JSON
```

## Fitur
1. Lihat produk dan pelanggan
2. Buat pesanan (checkout) dengan kartu kredit atau e-wallet
3. Tambah produk diskon
4. Riwayat pesanan
5. Demo simulasi eksepsi otomatis
6. Data tersimpan otomatis ke `data/app_data.json`

## Konsep OOP yang Diterapkan
| Konsep | Lokasi |
|---|---|
| Abstraksi (ABC) | `PaymentGateway` di `models/base.py` |
| Inheritance & Polymorphism | `CreditCardPayment`, `EWalletPayment` |
| Enkapsulasi (private + property/setter) | `Product` |
| Class method & static method | `Product.create_discounted_product`, `Product.calculate_tax` |
| Aggregation | `Customer` ↔ `PaymentGateway`, `Order` ↔ `Customer` |
| Composition | `Order` ↔ `OrderItem` |
| Custom exception & try-except-else-finally | `exceptions/`, `OrderService.checkout` |

## Pembagian Tugas
| Anggota | Kontribusi |
|---|---|
| 1 | Setup repo, exceptions, storage, data awal, README |
| 2 | `models/base.py`, kelas pembayaran di `domain.py` |
| 3 | `Product` dan `Customer` di `domain.py` |
| 4 | `OrderItem` dan `Order` di `domain.py`, tampilan `main.py` |
| 5 | `models/services.py`, fitur transaksi & demo di `main.py` |
