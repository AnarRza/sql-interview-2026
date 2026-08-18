> **Ön şərt:** [CREATE TABLE](09-create-table.md)

## 1. Qısa tərif
**ALTER TABLE** — DDL (Data Definition Language) qrupuna aid olan və artıq mövcud olan cədvəlin strukturunu (sütunları əlavə etmək, silmək, tipini dəyişmək, məhdudiyyətləri artırmaq) dəyişmək üçün istifadə edilən SQL əmridir.

## 2. Niyə lazımdır
Tətbiq böyüdükcə (məsələn, yeni "müştəri bonusları" funksiyası gəldikdə) verilənlər bazasının sxemi də inkişaf etməlidir. İçindəki milyonlarla məlumatı silib yenidən cədvəl yaratmaq mümkün deyil. Buna görə də `ALTER TABLE` istifadə edərək mövcud cədvəllər üzərində "cərrahi" əməliyyatlar (SXEM MİQRASİYASI) aparılır.

## 3. Tam sintaksis
`ALTER TABLE cədvəl_adı` ardınca bir və ya bir neçə `ACTION` (hərəkət) yazılır:
- Sütun əlavə etmək: `ADD COLUMN sutun_adi tip`
- Sütun silmək: `DROP COLUMN sutun_adi`
- Tipini dəyişmək: `ALTER COLUMN sutun_adi TYPE yeni_tip`
- DEFAULT vermək/almaq: `ALTER COLUMN sutun_adi SET DEFAULT deyer`
- Constraint əlavə etmək: `ADD CONSTRAINT ad CHECK(şərt)`

## 4. Minimal misal
Cədvəl yaradıb strukturunu sonradan dəyişmək:

```sql
-- audit:skip
BEGIN;
CREATE TABLE sandbox.demo (id INT);
ALTER TABLE sandbox.demo ADD COLUMN full_name TEXT;
ALTER TABLE sandbox.demo ALTER COLUMN id TYPE BIGINT;
-- Cədvəlin yeni strukturunu (sütunlarını) görmək:
SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'demo' AND table_schema = 'sandbox';
ROLLBACK;
```

**Nəticə:**
```text
BEGIN
CREATE TABLE
ALTER TABLE
ALTER TABLE
 column_name | data_type 
-------------+-----------
 id          | bigint
 full_name   | text
(2 rows)

ROLLBACK
```


## 5. Real case (shopdb)
**Tapşırıq:** `shopdb.orders` cədvəlinə müştərinin endirim faizini göstərən `discount_percent` sütunu əlavə edək. Lakin bu rəqəm 0 ilə 100 arasında olmalıdır. Birdən çox əməliyyatı tək bir `ALTER TABLE` içində aparaq.

```sql
-- audit:skip
BEGIN;
ALTER TABLE orders 
    ADD COLUMN discount_percent NUMERIC(5,2) DEFAULT 0,
    ADD CONSTRAINT chk_discount_range CHECK (discount_percent >= 0 AND discount_percent <= 100);

-- Dəyişikliyi yoxlayaq (səhv rəqəm yazmağa cəhd edək):
SELECT 'Aşağıdakı INSERT constraint-ə görə xəta verəcək' as info;
INSERT INTO orders (customer_id, order_date, discount_percent) VALUES (1, current_timestamp, 150);
ROLLBACK;
```

**Nəticə:**
```text
ERROR:  null value in column "status" of relation "orders" violates not-null constraint
DETAIL:  Failing row contains (202, 1, 2026-08-18, null, null, null, 150.00).
```


*(İzah: 150 yazmağa cəhd etdiyimiz üçün CHECK constraint bizi dayandırdı).*

## 6. Daxildə nə baş verir
Bəzi `ALTER TABLE` əməliyyatları **ani** (metadata səviyyəsində), bəziləri isə **çox ağır** (table rewrite - cədvəlin yenidən yazılması) olur:
- `ADD COLUMN (default olmayan və ya sabit default)`: Postgres 11-dən bəri tamamilə **ani (O(1))** baş verir. Diskə heç nə yazılmır, yalnız katalog dəyişir.
- `ALTER COLUMN TYPE (int-dən text-ə)`: Cədvəldəki BÜTÜN milyonlarla sətir yenidən oxunub yeni fayla yazılır. Bu cədvəli tam kilidləyir (Access Exclusive Lock). 

## 7. Variantlar cədvəli
Sütunlarla bağlı ən çox edilən dəyişikliklər:

| Hərəkət | Mənası | Kilid Tipi (Table Lock) |
|---------|--------|--------------------------|
| `ADD COLUMN` | Yeni sütun artır. | Çox qısa (saniyədən az) kilidləyir. |
| `DROP COLUMN` | Sütunu sil. | Çox qısa. (Data fiziki olaraq dərhal silinmir, sonrakı VACUUM ilə təmizlənir). |
| `RENAME TO` | Cədvəlin və ya sütunun adını dəyiş. | Ani. (Sistem kataloqunda bir söz dəyişir). |
| `SET NOT NULL` | Sütunun boş (NULL) olmasını qadağan et. | Cədvəli tam oxuyur (Seq Scan) ki, görsün içində NULL var ya yox. |

## 8. Tez-tez edilən səhvlər
Səhv 1: Yeni Constraint əlavə edəndə (xüsusən də böyük cədvəldə `ADD CONSTRAINT`) birbaşa işlətmək. Cədvəldə 50 milyon sətir varsa, `CHECK` əlavə ediləndə Postgres 50 milyon sətri tək-tək yoxlayacaq və bazanı saatlarla kilidləyəcək (Access Exclusive Lock).
**Düzgün (Production-safe) yanaşma:** `NOT VALID` istifadə etmək.
```sql
-- audit:skip
-- 1. Saniyədən az vaxt aparır (kilid yoxdur). Köhnə məlumatları yoxlamır, amma YENİ məlumatları icazə vermir.
ALTER TABLE orders ADD CONSTRAINT chk_date CHECK (order_date >= '2000-01-01') NOT VALID;

-- 2. Arxaplanda yavaş-yavaş köhnə məlumatları yoxlayır (cədvəli kilidləmədən!)
ALTER TABLE orders VALIDATE CONSTRAINT chk_date;
```

## 9. Performans qeydləri
`ALTER TABLE` həmişə `AccessExclusiveLock` alır. Yəni əmr icra edilən saniyələrdə/saatlarda HANSI CƏDVƏLİ DƏYİŞİRSİNİZSƏ, heç kim o cədvəldən `SELECT` edə bilməz! Ona görə də struktur dəyişiklikləri (migrations) tətbiqin az istifadə olunduğu gecə saatlarında və ya yuxarıda qeyd edilən (NOT VALID) "zero-downtime" metodları ilə edilməlidir.

## 10. Müsahibə sualları
<details>
<summary>Sual: Postgres 11-dən etibarən 100 milyon sətirli cədvələ yeni bir DEFAULT qiymətli sütun əlavə etmək neçə saat çəkər?</summary>
Cavab: Saniyədən də az çəkər (Ani - O(1)). Postgres 11-ə qədər cədvəl yenidən yazılırdı, lakin artıq default dəyər pg_attribute kataloqunda saxlanılır və sətirlər oxunarkən fiziki olmasa da məntiqi olaraq default dəyər kimi qaytarılır. Cədvəli kilidləməz.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: `products` cədvəlində `description` sütununu ləğv edin (silin).</summary>
Həll: 
```sql
-- audit:skip
ALTER TABLE products DROP COLUMN description;
```
</details>

⬅️ [Əvvəlki: CREATE TABLE](09-create-table.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: DROP, TRUNCATE, DELETE](11-drop-truncate-delete.md) ➡️
