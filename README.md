# Data Science SQL Project 4 - VIEW, WITH ve CASE

## Proje Kurulumu

1. Projeyi **fork** edin ve kendi hesabınıza **clone** edin.
2. Terminal'de proje klasörüne girin.

### Mac / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Windows
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Veritabanı Kurulumu

Tablolar ve veriler `scripts/setup.sql` dosyasında.

1. PostgreSQL'in bilgisayarınızda kurulu ve çalışır durumda olduğundan emin olun.
2. Tabloları kurun (iki yoldan biri):
   - **pgAdmin ile:** Sol menüde **`postgres`** veritabanına sağ tıklayıp **Query Tool**'u açın (testler bu veritabanına bağlanır). `scripts/setup.sql` dosyasını burada açın ve **tamamını tek seferde** çalıştırın (F5). Komutları tek tek seçip çalıştırmayın.
   - **Terminalden:** `data/question.py` içindeki şifreyi kendi şifrenizle değiştirin, sonra `python scripts/init_db.py` çalıştırın.
3. Tabloların doğru oluştuğundan emin olmak için her tabloya birer `SELECT *` sorgusu atın.

> **Not:** `data/question.py` içindeki `connect_db()` fonksiyonunda veritabanı bağlantı bilgileri var.
> Localinizde test ederken kendi bilgilerinizle değiştirin.
> **Pushlarken bu bilgileri varsayılan haliyle bırakın.**

> **Not:** `setup.sql` her çalıştığında tabloları silip baştan kurar; tekrar çalıştırmak güvenlidir. Testler beklenmedik şekilde kalıyorsa, aynı satırlar iki kez görünüyorsa ya da başka projenin tabloları karıştıysa `setup.sql`'in **tamamını** yeniden çalıştırman yeterli. Testi çalıştırdığında tablolardaki satır sayısı yanlışsa çıktı da seni uyarır.

## Başlangıç Ayarları

1. **`tests/test_question.py`** — Dosyanın başındaki `USER_ID = 0` satırına **kendi Kaizu ID'ni** yaz (Profile → Settings → User ID). Yazmazsan skorun gönderilmez.
2. **`data/question.py`** — `connect_db()` fonksiyonundaki veritabanı şifresini kendi local PostgreSQL şifrenizle değiştirin. **Pushlarken varsayılan haliyle bırakın.**

## Çalışma Şekli

- Sadece `data/question.py` dosyasında çalışın.
- Her fonksiyon içindeki boş `cursor.execute('')` satırına SQL sorgunuzu yazın.
- Diğer dosyaları değiştirmeyin (`tests/test_question.py` içindeki `USER_ID` satırı hariç).

## Testleri Çalıştırma

```bash
python watch.py
```

Bu komut dosya değişikliklerini izler ve her kaydettiğinizde testleri otomatik çalıştırır. **Skorunu Kaizu'ya da gönderir.**

Tek seferlik çalıştırmak için:
```bash
python tests/test_question.py
```

> ⚠️ **Skorun Kaizu'ya gitmesi için** testleri yukarıdaki iki komuttan biriyle çalıştır.
> `pytest` komutu ya da VS Code'un test butonu sadece testleri çalıştırır, **skoru göndermez.**
> Göndermeden önce `tests/test_question.py` dosyasının başındaki `USER_ID`'nin kendi ID'n olduğundan emin ol.

## Tablolar

### customers
| Sütun | Tip |
|-------|-----|
| customer_id | SERIAL (PK) |
| full_name | VARCHAR(100) |
| email | VARCHAR(100) |
| signup_date | DATE |

### products
| Sütun | Tip |
|-------|-----|
| product_id | SERIAL (PK) |
| product_name | VARCHAR(100) |
| price | NUMERIC(10,2) |
| category | VARCHAR(50) |

### orders
| Sütun | Tip |
|-------|-----|
| order_id | SERIAL (PK) |
| customer_id | INT (FK -> customers) |
| product_id | INT (FK -> products) |
| order_date | DATE |
| quantity | INT |
| status | VARCHAR(20) |

## Sorular

### Bölüm 1: VIEW

1. **Completed** (tamamlanmış) siparişlerin listesini gösteren bir VIEW oluştur. (`CREATE OR REPLACE VIEW completed_orders AS ...`)

2. **Electronics** kategorisindeki ürünleri gösteren bir VIEW oluştur. (`CREATE OR REPLACE VIEW electronics_products AS ...`)

> **Not:** VIEW'in sütunlarını değiştirip tekrar çalıştırınca `cannot drop columns from view` hatası alırsan önce `DROP VIEW completed_orders;` (ya da `DROP VIEW electronics_products;`) çalıştır, sonra testi tekrar çalıştır.

### Bölüm 2: WITH (CTE)

3. Her müşterinin toplam harcamasını **WITH** kullanarak hesapla. (`full_name`, `total_spending` — harcamayı `price * quantity` ile hesapla; siparişin durumuna bakmadan **tüm** siparişleri hesaba kat)

4. Siparişleri müşteri ve ürün bilgileriyle (`orders`, `customers`, `products`) birleştirip her siparişin toplam tutarını (`price * quantity`) **WITH** kullanarak hesapla. (`order_id`, `full_name`, `product_name`, `total_price`)

### Bölüm 3: CASE ve Subquery

5. En pahalı ürünü almış kişilerin **full_name** değerini döndür. (Tek sütun — bu ürünü birden fazla kişi almış olabilir)

6. Sipariş durumunu Türkçeleştir: `'completed'` → `'Tamamlandı'`, `'cancelled'` → `'İptal Edildi'`, diğer tüm durumlar → `'Diğer'`. (`order_id`, `status`, `status_description`)

7. **Ortalama fiyatın üzerindeki** ürünleri bul. (`product_name`, `price`)

8. Sipariş sayısına göre müşteri kategorisi belirle: **5'ten fazla** sipariş → `'Sadık Müşteri'`, **2–5** sipariş (2 ve 5 dahil) → `'Orta Seviye'`, diğer → `'Yeni Müşteri'`. Hiç siparişi olmayan müşteriler de listede olmalı. (`full_name`, `customer_category`)

9. **Son 30 gün içinde** sipariş vermiş müşterilerin isimlerini getir. (`full_name` — her isim bir kez)

10. En çok sipariş verilen ürünü bul: ürün başına sipariş edilen toplam **adedi** (`quantity` toplamı) hesapla, en yükseğini getir. (`product_name`, `total_quantity_ordered` — tek satır)

### Bölüm 4: Fiyat Etiketleme

11. Ürün fiyatlarına göre etiketle: **1000'den büyük** → `'Pahalı'`, **500–1000** (500 ve 1000 dahil) → `'Orta'`, diğer → `'Ucuz'`. (`product_name`, `price`, `price_category`)

---

## İpucu: Ayrı Schema Kullanmak

Localinizdeki PostgreSQL'de başka projelerin tablolarıyla karışmasın istiyorsanız (aynı tablo adları başka projelerde de var), bu projenin tablolarını ayrı bir schema'da tutabilirsiniz:

1. `data/question.py` dosyasının başındaki `schema = 'public'` satırını `schema = 'data4'` yapın.
2. Tabloları kurun (iki yoldan biri):
   - **Terminalden:** `python scripts/init_db.py` — `data4` schema'sını kendisi oluşturur ve tabloları oraya kurar.
   - **pgAdmin ile:** `scripts/setup.sql`'i Query Tool'da açın, en başına şu iki satırı ekleyip tamamını çalıştırın. Bu iki satırı dosyaya **kaydetmeyin** (kaydettiyseniz pushlamadan önce silin):

     ```sql
     CREATE SCHEMA IF NOT EXISTS data4;
     SET search_path TO data4;
     ```
3. Sorgularınızı **schema öneki olmadan** yazın (`data4.` yazmayın). Testler `connect_db()` ile bağlanır ve önce `data4` schema'sına bakar.

pgAdmin'de kendi sorgularınızı denerken Query Tool'un başında bir kez `SET search_path TO data4;` çalıştırın, sonra yine öneksiz yazın.

> Pushlarken `schema = 'data4'` satırını değiştirmenize gerek yok: GitHub'daki otomatik test (CI) `init_db.py` ile tabloları bu schema'da kurar ve testler aynı şekilde çalışır.
