> **Ön şərt:** [Data Tipləri: Digər](07-tipler-diger.md)

## 1. Qısa tərif
**NULL** — dəyərin olmadığını, naməlum və ya təyin edilməmiş (unknown / missing) olduğunu bildirən xüsusi bir markerdir. O, "sıfır" və ya "boş mətn" (empty string) demək **DEYİL**.

## 2. Niyə lazımdır
Reallıqda hər məlumat hər an mövcud olmur. Məsələn, müştəri qeydiyyatdan keçəndə ev telefonunu verməyə bilər. Əgər biz oraya "0" yazsaq, bu yalan məlumat olacaq (sanki telefonu 0-dır). Məlumatın hələlik "naməlum" olduğunu bildirmək üçün NULL istifadə edilir.

## 3. Tam sintaksis
- Dəyəri NULL etmək üçün: `NULL` yazılır (dırnaqsız).
- NULL olub-olmadığını yoxlamaq üçün: `IS NULL` və ya `IS NOT NULL`.
- NULL dəyərləri başqa dəyərə çevirmək üçün: `COALESCE(sutun, 'yeni_deyer')`.
- Eyni olarsa NULL qaytarsın deyə: `NULLIF(sutun, 'deyer')`.

## 4. Minimal misal
Bərabərlik operatoru NULL ilə **İŞLƏMİR**. Bunu real yoxlayaq:

```sql
SELECT NULL = NULL AS is_equal, NULL <> NULL AS not_equal, NULL IS NULL AS is_null;
```

**Nəticə:**
```text
is_equal | not_equal | is_null 
----------+-----------+---------
          |           | t
(1 row)
```


*(Fikir verin, `=` və `<>` operatorları true və ya false yox, yenə də NULL qaytardı!)*

## 5. Real case (shopdb)
**Tapşırıq 1 (COALESCE):** `shopdb.orders` cədvəlində `shipping_city` sütununda bəzi sifarişlərdə şəhər adı yoxdur (15 sifarişdə NULL-dur). Bu sifarişləri tapıb, NULL əvəzinə "Təyin edilməyib" çap edək.

```sql
SELECT id as order_id, order_date, COALESCE(shipping_city, 'Təyin edilməyib') AS city 
FROM orders 
WHERE shipping_city IS NULL 
LIMIT 3;
```

**Nəticə:**
```text
order_id | order_date |      city       
----------+------------+-----------------
        1 | 2024-01-04 | Təyin edilməyib
        2 | 2024-01-07 | Təyin edilməyib
        3 | 2024-01-10 | Təyin edilməyib
(3 rows)
```


**Tapşırıq 2 (Aggregate fərqi):** `COUNT(*)` ilə `COUNT(sutun)` fərqi. `employees` cədvəlində 20 işçi var, lakin 2 nəfərin maaşı (`salary`) NULL-dur.

```sql
SELECT COUNT(*) as total_employees, COUNT(salary) as employees_with_salary, AVG(salary) as average_salary FROM employees;
```

**Nəticə:**
```text
total_employees | employees_with_salary |    average_salary     
-----------------+-----------------------+-----------------------
              20 |                    18 | 1925.0000000000000000
(1 row)
```

**İzah:** `COUNT(*)` bütün sətirləri sayır (20). Lakin `COUNT(salary)` içindəki NULL-ları (2 nəfəri) **SAYMIR** (18). Buna görə də `AVG(salary)` cəmi 20-yə yox, 18-ə bölərək ortalama çıxarır!

## 6. Daxildə nə baş verir
**Three-Valued Logic (3VL):**
SQL-in riyazi məntiqi bizim öyrəşdiyimiz True/False-dan ibarət 2-li yox, 3-lüdür: `True`, `False`, `Unknown (NULL)`.
- `True AND Unknown = Unknown`
- `False AND Unknown = False`
- `True OR Unknown = True`
- `False OR Unknown = Unknown`
- `NOT Unknown = Unknown`

Fiziki olaraq isə, Postgres sətirdəki (tuple) NULL məlumatları saxlamaq üçün hər sətirin başlığında (header) xüsusi **NULL bitmap** yaradır. Bu o deməkdir ki, NULL dəyərlər diskdə demək olar ki, sıfır (0 bayt) yer tutur!

## 7. Variantlar cədvəli
NULL ilə işləyən funksiyalar:

| Funksiya / Operator | Mənası | Qısa Nümunə |
|---------------------|--------|-------------|
| `IS NULL` | Doğrudanmı naməlumdur? | `WHERE phone IS NULL` |
| `IS DISTINCT FROM` | NULL daxil təhlükəsiz fərqlidirmi? | `a IS DISTINCT FROM b` (əgər hər ikisi NULL-dursa False qaytarır) |
| `COALESCE(a,b,c)` | Siyahıdakı İLK NULL olmayan dəyəri ver. | `COALESCE(phone, email, 'Yoxdur')` |
| `NULLIF(a, b)` | Əgər `a = b` isə NULL, fərqlidirsə `a`-nı ver. | Məxrəci sıfırdan qorumaq: `100 / NULLIF(say, 0)` |

## 8. Tez-tez edilən səhvlər
Səhv 1: NOT IN daxilində NULL işlətmək.
```sql
SELECT 1 WHERE 1 NOT IN (2, 3, NULL);
```

**Nəticə:**
```text
?column? 
----------
(0 rows)
```

**İzah:** Nəticə boş gəldi! Çünki `1 <> 2 AND 1 <> 3 AND 1 <> NULL`. Sonuncu ifadə NULL (Unknown) olduğu üçün bütün `AND` silsiləsi Unknown olur. Həmişə `NOT EXISTS` işlədin.

Səhv 2: Unique constraint və NULL-un səhv başa düşülməsi.
**Sübut edək ki, UNIQUE constraint NULL dəyərlərin (çoxlu sayda) təkrarlanmasına icazə verir:**

```sql
-- audit:skip
BEGIN;
CREATE TABLE sandbox.null_test (id INT UNIQUE);
INSERT INTO sandbox.null_test VALUES (NULL), (NULL), (NULL);
SELECT * FROM sandbox.null_test;
ROLLBACK;
```

**Nəticə:**
```text
BEGIN
CREATE TABLE
INSERT 0 3
 id 
----
   
   
   
(3 rows)

ROLLBACK
```


İki NULL bir-birinə bərabər olmadığı üçün, Postgres onları eyni (duplicate) saymır! (Standart SQL davranışı).

## 9. Performans qeydləri
`ORDER BY` istifadə etdikdə NULL dəyərlər standart olaraq **ən sonda** (NULLS LAST) gəlir. B-Tree indeksləri NULL dəyərləri indeksləyir. Əgər bir sütunun çoxu NULL-dursa, indeksin ölçüsünü kiçiltmək üçün "Partial Index" yarada bilərsiniz: `CREATE INDEX idx_phone ON customers(phone) WHERE phone IS NOT NULL;`

## 10. Müsahibə sualları
<details>
<summary>Sual: NULL və Boş string ('') eyni şeydirmi?</summary>
Cavab: Xeyr. Boş string (və ya 0 rəqəmi) məlum bir dəyərdir, uzunluğu var (0). NULL isə dəyərin tamamən olmamasıdır. Oracle bazasından fərqli olaraq, PostgreSQL-də onlar tam ayrı anlayışlardır.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: Bütün müştəriləri ada görə sıralayın, amma adları NULL olanlar ƏN BAŞDA gəlsin.</summary>
Həll: 
```sql
-- audit:skip
SELECT * FROM customers ORDER BY full_name NULLS FIRST;
```
</details>

⬅️ [Əvvəlki: Data Tipləri: Digər](07-tipler-diger.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: CREATE TABLE](09-create-table.md) ➡️
