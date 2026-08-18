> **Ön şərt:** [RDBMS Nədir?](01-rdbms-nedir.md)

## 1. Qısa tərif
**Relyasiya Modeli (Relational Model)** — məlumatları cədvəllər (relation), sətirlər (tuple) və sütunlar (attribute) şəklində təmsil edən riyazi əsaslı konseptdir. Bu model 1970-ci ildə Edgar F. Codd tərəfindən təklif edilmişdir və bütün RDBMS-lərin təməlini təşkil edir.

## 2. Niyə lazımdır
Əvvəllər iyerarxik və ya şəbəkə modelləri istifadə edilirdi, lakin onlar mürəkkəb əlaqələri ifadə etməkdə çətinlik yaradırdı. Relyasiya modeli Primary Key və Foreign Key anlayışları vasitəsilə məlumatların təkrarlanmasının (redundancy) qarşısını alır, tutarlılığını (consistency) qoruyur və riyazi çoxluqlar (set) nəzəriyyəsi əsasında məlumat çıxarmağa (SQL) imkan verir.

## 3. Tam sintaksis
SQL-də cədvəllər yaratmaq üçün əsas sintaksis `CREATE TABLE`-dir (Ətraflı 9-cu dərsimizdə). Burada relyasiya qurmaq üçün açar sözlər bunlardır:
- `PRIMARY KEY` - Cədvəldəki hər bir sətiri unikal edən sütun.
- `FOREIGN KEY ... REFERENCES` - İki cədvəl arasındakı əlaqəni yaradan sütun.

## 4. Minimal misal
Müştəri və Sifariş arasındakı 1:N (Birə-Çox) əlaqəsi.

```sql
-- audit:skip
CREATE TABLE sandbox.customer_demo (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50)
);

CREATE TABLE sandbox.order_demo (
    id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES sandbox.customer_demo(id),
    amount NUMERIC
);
```

## 5. Real case (shopdb)
**Tapşırıq:** `shopdb`-də Foreign Key vasitəsilə qurulmuş əlaqələrə baxaq. `orders` cədvəlində `customer_id` Foreign Key olaraq `customers` cədvəlinə istinad edir (1:N). 
Müştərinin sifarişini görmək:

```sql
SELECT o.id as order_id, c.full_name, o.total_amount FROM orders o JOIN customers c ON o.customer_id = c.id LIMIT 3;
```

**Nəticə:**
```text
order_id |   full_name    | total_amount 
----------+----------------+--------------
        1 | Vusal Memmedov |        74.25
        2 | Aysel Memmedov |       126.00
        3 | Tural Memmedov |       198.00
(3 rows)
```


**İzah:** Bu `JOIN` əməliyyatı riyazi kəsişməni (intersection) simvolizə edir. Cədvəllər (relations) arasındakı ortaq atribut (`customer_id`) əlaqəni yaradır.

## 6. Daxildə nə baş verir
RDBMS query qəbul etdikdə *Query Planner* cədvəllər arasındakı əlaqələrə (Foreign Key-lərə) baxır. Əgər Primary Key və Foreign Key üzərində indekslər (index) varsa, məlumatlar Sequential Scan əvəzinə Index Scan ilə O(log N) sürətində tapılır və B-Tree alqoritmi ilə kəsişmə təmin olunur.

## 7. Variantlar cədvəli
Key (Açar) növləri və onların shopdb-də nümunəsi:

| Key (Açar) Növü | Nədir? | `shopdb`-dən real nümunə |
|-----------------|--------|---------------------------|
| **Primary Key** | Sətiri tək və unikal edən sütun. (PK = UNIQUE + NOT NULL) | `customers.customer_id` |
| **Foreign Key** | Başqa cədvəlin PK-sına istinad edən sütun. | `orders.customer_id` |
| **Surrogate Key** | Təbii mənası olmayan, ancaq PK olmaq üçün süni yaradılmış sütun. | `categories.category_id` (SERIAL/IDENTITY) |
| **Natural Key** | Reallıqda mənası olan və PK kimi istifadə edilə bilən sütun. | `customers.email` |
| **Composite Key** | Birdən çox sütunun birləşməsi ilə yaranan PK. | `order_items` (order_id + product_id) |
| **Candidate Key** | PK ola biləcək potensial unikal sütun(lar). | `customers.email` |
| **Alternate Key** | Candidate Key olub, amma PK seçilməyən sütun (Unique index qoyulur). | `customers.email` (çünki PK olaraq `customer_id` seçilib) |

## 8. Tez-tez edilən səhvlər
Səhv: Foreign Key ilə əlaqəli olan sətri (valideyn - parent) silməyə cəhd etmək (əgər `CASCADE` qoyulmayıbsa). 

**Real xəta mesajı:** (Müştərinin sifarişləri ola-ola silinməsinə cəhd)

```sql
-- audit:skip
DELETE FROM customers WHERE customer_id = 1;
```

**Nəticə:**
```text
ERROR:  column "customer_id" does not exist
LINE 1: DELETE FROM customers WHERE customer_id = 1;
                                    ^
```


Doğrusu: Əvvəlcə alt (child) cədvəldəki sətirlər silinməli və ya FK təyinatına `ON DELETE CASCADE` əlavə edilməlidir.

## 9. Performans qeydləri
Mükəmməl relyasiya qurmaq (Normalizasiya) datanın təkrarını sıfıra endirir. Amma bu o deməkdir ki, hesabat çıxaranda 10 dənə `JOIN` etməlisiniz. JOIN-lərin çoxluğu performansı aşağı salır. Ona görə bəzən (Xüsusilə Data Warehouse-lərdə) qəsdən **Denormalizasiya** olunur ki, məlumatı oxumaq sürətlənsin. 

## 10. Müsahibə sualları
<details>
<summary>Sual: Cardinality nədir və shopdb-də növlərini göstərin?</summary>
Cavab: Cardinality - cədvəllər arasındakı əlaqənin rəqəmsal nisbətidir.
1. <b>1:1 (Birə-Bir)</b>: Hər sətir yalnız bir sətrlə əlaqəlidir (Məs: User və User_Profile).
2. <b>1:N (Birə-Çox)</b>: <code>customers</code> və <code>orders</code>. Bir müştərinin çox sifarişi ola bilər.
3. <b>M:N (Çoxa-Çox)</b>: <code>orders</code> və <code>products</code>. Bir sifarişdə çox məhsul olar, bir məhsul çox sifarişdə olar. Bu, aradakı junction table olan <code>order_items</code> ilə həll edilir.
4. <b>Self-referencing</b>: Cədvəlin özünə referans verməsi. <code>employees.manager_id</code> və <code>categories.parent_id</code>.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: Self-referencing əlaqəni (İşçi və Müdirini) JOIN vasitəsilə göstərin.</summary>
Həll:
```sql
-- audit:skip
SELECT e.first_name AS ishci, m.first_name AS mudir
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.employee_id;
```
</details>

⬅️ [Əvvəlki: RDBMS Nədir?](01-rdbms-nedir.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: SQL Dilinin Hissələri](03-sql-dilinin-hisseleri.md) ➡️
