import datetime
from collections import Counter
from decimal import Decimal
import sys
import os
import requests
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import pytest
from data.question import (
    create_view_completed_orders,
    create_view_electronics_products,
    total_spending_per_customer,
    order_details_with_total,
    get_customer_who_bought_most_expensive_product,
    get_order_status_descriptions,
    get_products_above_average_price,
    get_customer_categories,
    get_recent_customers,
    get_most_ordered_product,
    get_product_price_categories,
)
from data.question import connect_db  # VIEW testleri için


# ─────────────────────────────────────────────
# Kaizu ID'n — Profile → Settings → User ID
# Skorunun Kaizu'ya gitmesi için 0 yerine kendi ID'ni yaz.
# ─────────────────────────────────────────────
USER_ID = 0  # ← BURAYI DEĞİŞTİR


# ─────────────────────────────────────────────
# Kurulum kontrolü (skoru etkilemez, sadece uyarır):
# setup.sql yarım ya da birden fazla kez çalıştırılırsa tablolardaki satır
# sayısı değişir ve testler anlamsız hatalar verir.
# ─────────────────────────────────────────────
BEKLENEN_SATIR = {"customers": 5, "products": 7, "orders": 12}


def veri_kontrolu():
    from data.question import connect_db
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute(
            """SELECT table_schema FROM information_schema.tables
               WHERE table_type = 'BASE TABLE' AND table_name = ANY(%s)
               GROUP BY table_schema HAVING COUNT(DISTINCT table_name) = %s""",
            (list(BEKLENEN_SATIR), len(BEKLENEN_SATIR)),
        )
        semalar = [r[0] for r in cur.fetchall()]
        durum = {}
        for sema in semalar:
            sayilar = {}
            for tablo in BEKLENEN_SATIR:
                cur.execute(f'SELECT COUNT(*) FROM "{sema}"."{tablo}"')
                sayilar[tablo] = cur.fetchone()[0]
            if sayilar == BEKLENEN_SATIR:
                conn.close()
                return None
            durum[sema] = sayilar
        conn.close()
    except Exception as e:
        return f"\n⚠️  Veritabanına bağlanılamadı: {e}\n   data/question.py içindeki connect_db() bilgilerini (şifreni) kontrol et."
    if not durum:
        return "\n⚠️  Proje tabloları veritabanında bulunamadı. Önce scripts/setup.sql dosyasının tamamını çalıştır."
    satirlar = ["", "⚠️  Tablolardaki satır sayısı beklenenden farklı:"]
    for sema, sayilar in durum.items():
        farklar = [f"{t} {s} (olması gereken {BEKLENEN_SATIR[t]})" for t, s in sayilar.items() if s != BEKLENEN_SATIR[t]]
        satirlar.append(f"   [{sema}] " + ", ".join(farklar))
    satirlar.append("   Kurulum birden fazla kez ya da yarım çalıştırılmış olabilir.")
    satirlar.append("   scripts/setup.sql dosyasının TAMAMINI yeniden çalıştır (tabloları silip baştan kurar), sonra testleri tekrar çalıştır.")
    return "\n".join(satirlar)


def same_rows(result, expected, msg=None):
    # Soru sıralama istemediği için satırları sırasız (ama tekrar sayısına duyarlı) karşılaştırır
    assert isinstance(result, list)
    rows = [tuple(r) for r in result]
    assert len(rows) == len(expected), msg
    assert Counter(rows) == Counter(expected), msg


def read_view(view_name):
    # VIEW'i öğrencinin connect_db() bağlantısıyla okur: (kolon adları, satırlar)
    conn = connect_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM information_schema.views WHERE table_name = %s", (view_name,))
            assert cur.fetchone()[0] >= 1, f"'{view_name}' adında bir VIEW bulunamadı"
            cur.execute(f"SELECT * FROM {view_name}")
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
    finally:
        conn.close()
    return cols, rows


# Q1: VIEW completed_orders (12 siparişin 10'u completed; 3 cancelled, 12 pending)
def test_create_view_completed_orders():
    result = create_view_completed_orders()
    assert result is None
    cols, rows = read_view('completed_orders')
    assert len(rows) == 10
    if 'order_id' in cols:
        ids = sorted(r[cols.index('order_id')] for r in rows)
        assert ids == [1, 2, 4, 5, 6, 7, 8, 9, 10, 11]
    if 'status' in cols:
        assert all(r[cols.index('status')] == 'completed' for r in rows)


# Q2: VIEW electronics_products (4 Electronics ürünü)
def test_create_view_electronics_products():
    result = create_view_electronics_products()
    assert result is None
    cols, rows = read_view('electronics_products')
    assert len(rows) == 4
    if 'product_name' in cols:
        names = sorted(r[cols.index('product_name')] for r in rows)
        assert names == ['Headphones', 'Laptop', 'Smartphone', 'Tablet']


# Q3: Her müşterinin toplam harcaması (full_name, total_spending)
def test_total_spending_per_customer():
    result = total_spending_per_customer()
    assert isinstance(result, list)
    # Siparişi olmayan Zeynep Arslan listelenmese de, NULL/0 ile listelense de kabul
    rows = [tuple(r) for r in result
            if not (r[0] == 'Zeynep Arslan' and len(r) == 2 and r[1] in (None, 0))]
    same_rows(rows, [
        ('Ahmet Yılmaz', Decimal('15150.00')),
        ('Ayşe Demir', Decimal('31000.00')),
        ('Mehmet Kaya', Decimal('150.00')),
        ('Fatma Şahin', Decimal('4700.00')),
    ])


# Q4: Sipariş detayları (order_id, full_name, product_name, total_price)
def test_order_details_with_total():
    same_rows(order_details_with_total(), [
        (1, 'Ahmet Yılmaz', 'Laptop', Decimal('15000.00')),
        (2, 'Ayşe Demir', 'Smartphone', Decimal('16000.00')),
        (3, 'Mehmet Kaya', 'Book - SQL Basics', Decimal('150.00')),
        (4, 'Fatma Şahin', 'Coffee Machine', Decimal('1200.00')),
        (5, 'Ayşe Demir', 'Laptop', Decimal('15000.00')),
        (6, 'Ahmet Yılmaz', 'Book - SQL Basics', Decimal('150.00')),
        (7, 'Fatma Şahin', 'Desk Lamp', Decimal('500.00')),
        (8, 'Fatma Şahin', 'Desk Lamp', Decimal('500.00')),
        (9, 'Fatma Şahin', 'Desk Lamp', Decimal('500.00')),
        (10, 'Fatma Şahin', 'Desk Lamp', Decimal('500.00')),
        (11, 'Fatma Şahin', 'Desk Lamp', Decimal('500.00')),
        (12, 'Fatma Şahin', 'Headphones', Decimal('1000.00')),
    ])


# Q5: En pahalı ürünü (Laptop) alan kişiler — iki kişi almış
def test_get_customer_who_bought_most_expensive_product():
    same_rows(get_customer_who_bought_most_expensive_product(), [
        ('Ahmet Yılmaz',),
        ('Ayşe Demir',),
    ])


# Q6: Status Türkçe açıklama (order_id, status, status_description)
def test_get_order_status_descriptions():
    same_rows(get_order_status_descriptions(), [
        (1, 'completed', 'Tamamlandı'),
        (2, 'completed', 'Tamamlandı'),
        (3, 'cancelled', 'İptal Edildi'),
        (4, 'completed', 'Tamamlandı'),
        (5, 'completed', 'Tamamlandı'),
        (6, 'completed', 'Tamamlandı'),
        (7, 'completed', 'Tamamlandı'),
        (8, 'completed', 'Tamamlandı'),
        (9, 'completed', 'Tamamlandı'),
        (10, 'completed', 'Tamamlandı'),
        (11, 'completed', 'Tamamlandı'),
        (12, 'pending', 'Diğer'),
    ])


# Q7: Ortalama fiyatın (4407.14) üzerindeki ürünler (product_name, price)
def test_get_products_above_average_price():
    same_rows(get_products_above_average_price(), [
        ('Laptop', Decimal('15000.00')),
        ('Smartphone', Decimal('8000.00')),
        ('Tablet', Decimal('5000.00')),
    ])


# Q8: Müşteri kategorileri (full_name, customer_category)
# Ahmet 2, Ayşe 2, Mehmet 1, Fatma 7, Zeynep 0 sipariş
def test_get_customer_categories():
    same_rows(get_customer_categories(), [
        ('Ahmet Yılmaz', 'Orta Seviye'),
        ('Ayşe Demir', 'Orta Seviye'),
        ('Mehmet Kaya', 'Yeni Müşteri'),
        ('Fatma Şahin', 'Sadık Müşteri'),
        ('Zeynep Arslan', 'Yeni Müşteri'),
    ])


# Q9: Son 30 gün içinde sipariş veren müşteriler (her isim bir kez)
def test_get_recent_customers():
    same_rows(get_recent_customers(), [
        ('Ayşe Demir',),
        ('Fatma Şahin',),
    ], "Sipariş tarihleri kurulumun (setup.sql) çalıştığı güne göre hesaplanır; "
       "kurulumu uzun süre önce yaptıysan setup.sql'i yeniden çalıştırıp tekrar dene.")


# Q10: En çok sipariş verilen ürün (product_name, total_quantity_ordered) — Desk Lamp, 5 sipariş / 5 adet
def test_get_most_ordered_product():
    same_rows(get_most_ordered_product(), [
        ('Desk Lamp', 5),
    ])


# Q11: Fiyat etiketleme (product_name, price, price_category)
def test_get_product_price_categories():
    same_rows(get_product_price_categories(), [
        ('Laptop', Decimal('15000.00'), 'Pahalı'),
        ('Smartphone', Decimal('8000.00'), 'Pahalı'),
        ('Tablet', Decimal('5000.00'), 'Pahalı'),
        ('Coffee Machine', Decimal('1200.00'), 'Pahalı'),
        ('Headphones', Decimal('1000.00'), 'Orta'),
        ('Desk Lamp', Decimal('500.00'), 'Orta'),
        ('Book - SQL Basics', Decimal('150.00'), 'Ucuz'),
    ])


def send_post_request(url: str, data: dict, headers: dict = None):
    try:
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err} - Status Code: {response.status_code}")
    except Exception as err:
        print(f"Other error occurred: {err}")


class ResultCollector:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            if report.passed:
                self.passed += 1
            elif report.failed:
                self.failed += 1


def run_tests():
    collector = ResultCollector()
    pytest.main(["tests"], plugins=[collector])
    uyari = veri_kontrolu()
    if uyari:
        print(uyari)
    total = collector.passed + collector.failed
    print(f"\nToplam Başarılı: {collector.passed}")
    print(f"Toplam Başarısız: {collector.failed}")

    if total == 0:
        print("Hiç test çalıştırılmadı.")
        return

    user_score = round((collector.passed / total) * 100, 2)
    print(f"Skor: {user_score}")

    if USER_ID == 0:
        print("\n⚠️  USER_ID=0 — tests/test_question.py dosyasının başına kendi Kaizu ID'ni yazmadın, skor gönderilmeyecek.")
        return

    url = "https://kaizu-api-8cd10af40cb3.herokuapp.com/projectLog"
    payload = {
        "user_id": USER_ID,
        "project_id": 37,
        "user_score": user_score,
        "is_auto": False
    }
    headers = {"Content-Type": "application/json"}
    send_post_request(url, payload, headers)


if __name__ == "__main__":
    run_tests()
