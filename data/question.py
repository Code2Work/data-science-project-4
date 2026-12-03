import psycopg2

## Bu değeri localinde çalışırken kendi passwordün yap. Ama kodu pushlarken 'postgres' olarak bırak.
password = 'postgres'

## Tabloları ayrı bir schema'ya kurduysan (README → "İpucu: Ayrı Schema Kullanmak") burayı o schema'nın adı yap.
## Pushlarken değiştirmene gerek yok.
schema = 'public'

def connect_db():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="postgres",
        user="postgres",
        password=password,
        options=f"-c search_path={schema},public"
    )

# 1. Tamamlanmış siparişler VIEW'i
def create_view_completed_orders():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""""")
            conn.commit()

# 2. Electronics ürünleri VIEW'i
def create_view_electronics_products():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""""")
            conn.commit()

# 3. Müşteri başına toplam harcama (WITH)
def total_spending_per_customer():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""""")
            return cur.fetchall()

# 4. Sipariş detayları ve toplam tutar (WITH)
def order_details_with_total():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""""")
            return cur.fetchall()

# 5. En pahalı ürünü alan kişiler
def get_customer_who_bought_most_expensive_product():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""""")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result

# 6. Sipariş durumlarına göre açıklama
def get_order_status_descriptions():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""""")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result

# 7. Ortalama fiyatın üstündeki ürünler
def get_products_above_average_price():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""""")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result

# 8. Müşteri kategorileri
def get_customer_categories():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""""")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result

# 9. Son 30 gün içinde sipariş veren müşteriler
def get_recent_customers():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""""")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result

# 10. En çok sipariş verilen ürün
def get_most_ordered_product():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""""")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result

# 11. Ürün fiyatlarına göre etiketleme
def get_product_price_categories():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""""")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result