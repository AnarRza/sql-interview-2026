import os
import subprocess

def run_sql(sql, skip=False, single_tx=True):
    skip_str = "-- audit:skip\n" if skip else ""
    cmd = [
        "docker", "exec", "-i", "sqledu-pg16", "psql", "-U", "sqledu", "-d", "shopdb", "-v", "ON_ERROR_STOP=1"
    ]
    if single_tx:
        cmd.append("--single-transaction")
    
    result = subprocess.run(cmd, input=sql, text=True, capture_output=True, encoding="utf-8")
    output = result.stderr if result.returncode != 0 else result.stdout
    
    return f"""```sql
{skip_str}{sql.strip()}
```

**Nəticə:**
```text
{output.strip()}
```"""

# ==========================================
# 02-relational-model.md
# ==========================================
f02 = f"""> **Ön şərt:** [RDBMS Nədir?](01-rdbms-nedir.md)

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

{run_sql('SELECT o.order_id, c.full_name, o.total_amount FROM orders o JOIN customers c ON o.customer_id = c.customer_id LIMIT 3;')}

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

{run_sql('DELETE FROM customers WHERE customer_id = 1;', skip=True)}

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
"""
with open('01-esaslar/02-relational-model.md', 'w', encoding='utf-8') as f:
    f.write(f02)

# ==========================================
# 03-sql-dilinin-hisseleri.md
# ==========================================
f03 = f"""> **Ön şərt:** [Relyasiya Modeli](02-relational-model.md)

## 1. Qısa tərif
**SQL (Structured Query Language)** vahid bir dil olsa da, funksionallığına görə 5 əsas alt qrupa (hissəyə) bölünür: DDL, DML, DQL, DCL və TCL. Hər qrup fərqli bir məqsədə (struktur yaratmaq, data yazmaq, data oxumaq, icazələr, tranzaksiyalar) xidmət edir.

## 2. Niyə lazımdır
Bu bölgünü bilmək müsahibələrdəki ən vacib suallardan birinə ("TRUNCATE və DELETE fərqi nədir?") düzgün və texniki cavab vermək, həmçinin Transaction (TCL) daxilində nələri geri ala (ROLLBACK) biləcəyinizi anlamaq üçün vacibdir.

## 3. Tam sintaksis
Hər hansı fərqli sintaksis yoxdur. Sadəcə komandalar kateqoriyalara bölünür:
- **DDL (Data Definition Language):** CREATE, ALTER, DROP, TRUNCATE, RENAME
- **DML (Data Manipulation Language):** INSERT, UPDATE, DELETE
- **DQL (Data Query Language):** SELECT
- **DCL (Data Control Language):** GRANT, REVOKE
- **TCL (Transaction Control Language):** BEGIN, COMMIT, ROLLBACK, SAVEPOINT

## 4. Minimal misal
Aşağıda 3 fərqli kateqoriyanın bir-biri ilə necə işlədiyi göstərilir.

```sql
-- audit:skip
CREATE TABLE sandbox.demo (id INT); -- DDL
INSERT INTO sandbox.demo VALUES (1); -- DML
SELECT * FROM sandbox.demo;          -- DQL
```

## 5. Real case (shopdb)
**Tapşırıq:** `shopdb` üzərində sadə DML (Data Manipulation Language) əməliyyatı aparaq, lakin TCL (Transaction Control) vasitəsilə onu təsdiqləmədən (COMMIT) əvvəl ləğv edək (ROLLBACK). Nəticədə canlı bazaya təsir etmədiyimizi görək.

{run_sql('''BEGIN;
UPDATE customers SET first_name = 'TEST_NAME' WHERE customer_id = 1;
SELECT first_name FROM customers WHERE customer_id = 1;
ROLLBACK;
SELECT first_name FROM customers WHERE customer_id = 1;''')}

**İzah:** DML əmri (`UPDATE`) TCL əmri (`BEGIN ... ROLLBACK`) daxilində tam qorunur və geri qaytarıla bilir. Bu o deməkdir ki, DML transaction-safe (tranzaksiyaya tabe olan) xüsusiyyətinə malikdir.

## 6. Daxildə nə baş verir
DDL (məsələn, cədvəl yaratmaq) icra edildikdə, Postgres `pg_class`, `pg_attribute` kimi sistem kataloqlarına məlumat yazır. DML icra edildikdə isə birbaşa verilənlər fayllarına (data files) MVCC (Multi-Version Concurrency Control) versiyası əlavə olunur. PostgreSQL-in daxili memarlığında sistem kataloqları da normal cədvəl olduğu üçün DDL əmrləri də geri alına (ROLLBACK) bilir. (Bir çox digər RDBMS-də bu belə deyil).

## 7. Variantlar cədvəli

| Qrup | Tərcüməsi | Məqsədi | Əmrlər | Postgres-də Transaction-a tabedirmi? |
|------|-----------|---------|--------|--------------------------------------|
| **DDL** | Data Definition Lang. | Cədvəl, obyekt və strukturu dəyişmək. | `CREATE`, `DROP`, `ALTER`, `TRUNCATE` | Bəli (Çox nadir istisnalar xaricində) |
| **DML** | Data Manipulation Lang. | Məlumatı idarə etmək, əlavə edib silmək. | `INSERT`, `UPDATE`, `DELETE` | Bəli |
| **DQL** | Data Query Lang. | Məlumatı oxumaq (Heç nəyi dəyişmir). | `SELECT` | Bəli |
| **DCL** | Data Control Lang. | Obyektlərə icazə vermək/almaq. | `GRANT`, `REVOKE` | Bəli |
| **TCL** | Transaction Control Lang. | Dəyişiklikləri paketləmək. | `BEGIN`, `COMMIT`, `ROLLBACK` | N/A (Özüdür) |

## 8. Tez-tez edilən səhvlər
Səhv: Oracle və MySQL vərdişi ilə "DDL əmrləri ROLLBACK edilə bilməz" düşüncəsi ilə canlı bazada böyük cədvəli test etmək üçün `DROP TABLE` yazmaq.
Postgres-də demək olar ki hər şey transaction içində işləyə bilər.

> 🐘 **Postgres-spesifik:**
> PostgreSQL SQL:2016 standartına ən çox əməl edən bazalardan biridir. Ancaq DDL-in transactional olması onun SQL standartından kənara çıxdığı və istifadəçilərin ən çox sevdiyi fərqlilikdir. İstisnalar: `CREATE DATABASE`, `CREATE TABLESPACE`, `ALTER SYSTEM`, `VACUUM`, `CREATE INDEX CONCURRENTLY`. Bunlar transaction daxilində İŞLƏMİR.

**Xəta Nümunəsi (CREATE DATABASE in transaction):**

{run_sql('BEGIN; CREATE DATABASE fail_db; ROLLBACK;', skip=True, single_tx=False)}

## 9. Performans qeydləri
Böyük bir cədvəldə milyonlarla sətri silmək üçün DML olan `DELETE` əvəzinə DDL olan `TRUNCATE` istifadə etmək minlərlə dəfə daha sürətlidir. Çünki `DELETE` sətir-sətir silir və hər sətri sildikdə transaction log (WAL) yazır. `TRUNCATE` isə sadəcə cədvəlin aid olduğu fiziki faylı boşaltmaqla işləyir.

## 10. Müsahibə sualları
<details>
<summary>Sual: TRUNCATE hansı qrupa aiddir, DDL yoxsa DML? Niyə?</summary>
Cavab: TRUNCATE DDL (Data Definition Language) qrupuna aiddir. Çünki o məlumatları məntiqi yox, fiziki olaraq (fayl sistemi səviyyəsində) silir. Postgres-də TRUNCATE əmri DDL olsa belə, transaction-safe-dir (yəni ROLLBACK oluna bilir).
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: Yeni bir sxem (schema) yaradın. Bu hansı qrup əmrdir?</summary>
Həll: 
```sql
-- audit:skip
CREATE SCHEMA test_sxem;
-- Bu DDL (Data Definition Language) qrupuna aiddir.
```
</details>

⬅️ [Əvvəlki: Relyasiya Modeli](02-relational-model.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: Data Tipləri: Numerik](04-tipler-numerik.md) ➡️
"""
with open('01-esaslar/03-sql-dilinin-hisseleri.md', 'w', encoding='utf-8') as f:
    f.write(f03)

# ==========================================
# 04-tipler-numerik.md
# ==========================================
f04 = f"""> **Ön şərt:** [SQL Dilinin Hissələri](03-sql-dilinin-hisseleri.md)

## 1. Qısa tərif
**Numerik Tiplər** — RDBMS-də rəqəmləri saxlamaq üçün istifadə olunan verilənlər tipləridir. Tam ədədlər (integers) və kəsr ədədlər (fractions/decimals) olmaqla iki qrupa bölünür. Kəsr ədədlər özlüyündə dəqiq (exact) və təxmini (floating-point) olaraq iki fərqli arxitekturada işləyir.

## 2. Niyə lazımdır
Rəqəmləri düzgün tiplə saxlamaq (məsələn yaş üçün `SMALLINT`, pul üçün `NUMERIC`) həm yaddaşa (RAM və Disk) qənaət edir, həm də riyazi hesablamalarda fəlakətli dəqiqlik xətalarının (məsələn, balansın yanlış hesablanması) qarşısını alır.

## 3. Tam sintaksis
Ən çox işlədilən tiplər:
- `SMALLINT` — 2 bayt (-32,768-dən +32,767)
- `INTEGER` / `INT` — 4 bayt (-2 milyarddan +2 milyarda)
- `BIGINT` — 8 bayt (Çox böyük rəqəmlər)
- `NUMERIC(precision, scale)` / `DECIMAL(p, s)` — Dəqiq kəsr. 'p' ümumi rəqəm sayı, 's' vergüldən sonrakı rəqəm sayıdır.
- `REAL` — 4 bayt (Üzən nöqtəli təxmini)
- `DOUBLE PRECISION` — 8 bayt (Üzən nöqtəli təxmini)

## 4. Minimal misal
Müxtəlif tiplərin cast olunması (çevrilməsi).

{run_sql("SELECT 100::smallint, 100000::integer, 9.99::numeric(5,2);")}

## 5. Real case (shopdb)
**Tapşırıq:** `shopdb.products` cədvəlində məhsulların qiyməti (`price`) `numeric(10,2)` olaraq təyin olunub. 
Aşağıda bəzi hesablamalar aparaq:

{run_sql('SELECT product_id, name, price, (price * 1.18)::numeric(10,2) AS price_with_tax FROM products LIMIT 3;')}

**İzah:** Pul hesablamalarında nəticə həmişə `numeric` olaraq yadda saxlanmalı və ya formatlanmalıdır. `1.18` ilə vurulduqda vergüldən sonrakı rəqəm sayı uzana bilər, biz onu təkrar `numeric(10,2)`-yə cast etdik ki, format pozulmasın.

## 6. Daxildə nə baş verir
- **Tam ədədlər (INT):** Birbaşa prosessorun (CPU) tanıdığı ikilik sistemdə hesablanır. Çox sürətlidir.
- **Üzən nöqtə (REAL):** IEEE 754 standartı ilə hesablanır. Çox böyük və çox kiçik ədədləri sığdırmaq üçün yuvarlaqlaşdırma xətasına (rounding error) yol verir. CPU səviyyəsində dəstəklənir (FPU) və sürətlidir.
- **Dəqiq (NUMERIC):** Baza səviyyəsində xüsusi bir proqram (software algorithm) vasitəsilə 10-luq sistemdə (base-10) hesablanır. Xəta vermir, tam dəqiqdir, lakin INT və REAL-a nisbətən hesablanması CPU üçün yavaşdır (məhz buna görə elmi hesablamalarda NUMERIC yox, REAL işlədilir).

## 7. Variantlar cədvəli
Dəqiq vs Təxmini (Floating point) fərqi:

| Tip | Həcm | Dəqiqlik | Nə üçün istifadə edilməlidir? |
|-----|------|----------|-------------------------------|
| `INTEGER` | 4 bytes | Tam | İdentifikatorlar (ID), sayğaclar, miqdar. |
| `REAL` | 4 bytes | ~6 rəqəm | Elmi hesablamalar, temperatur, GPS koordinatları. |
| `NUMERIC` | dəyişkən | 100% | Pul, mühasibat, maliyyə balansları. |

## 8. Tez-tez edilən səhvlər
Səhv 1: Həcmi aşmaq (Overflow xətası). Məsələn, `SMALLINT` sahəsinə 33000 yazmaq.
**Real xəta mesajı:**

{run_sql('SELECT 32768::smallint;', skip=True)}

Səhv 2: Pul (maliyyə) üçün `REAL` (float) istifadə etmək. 
⚠ **MƏCBURİ DEMONSTRASİYA (Riyaziyyatın çökdüyü an):**

{run_sql('''SELECT 0.1::real + 0.2::real = 0.3::real AS is_float_correct;
SELECT 0.1::numeric + 0.2::numeric = 0.3::numeric AS is_numeric_correct;''')}

Gördüyünüz kimi, kompüter 0.1 və 0.2-ni floating point (REAL) formatında toplayanda nəticə 0.30000000000000004 olur, buna görə də `=` operatoru `false` verir!

## 9. Performans qeydləri
Diskdə yerə qənaət üçün `id` sütunlarını gələcəkdə milyardları keçməyəcəksə `INTEGER` saxlayın (4 bayt), `BIGINT` (8 bayt) yox.
Identity və Auto-increment sütunlarının (SERIAL vs IDENTITY) fərqlərini öyrənmək üçün [13-cü sənədə](13-identity-ve-sequence.md) istinad edin.

## 10. Müsahibə sualları
<details>
<summary>Sual: Maliyyə tətbiqində balans sütunu hansı tiplə yaradılmalıdır və niyə?</summary>
Cavab: <code>NUMERIC</code> (və ya DECIMAL). Çünki floating point (REAL, FLOAT) tiplər ikilik (binary) sistemdə kəsrləri təxmini saxlayır və 0.1 + 0.2 = 0.30000004 kimi yuvarlaqlaşdırma xətaları (rounding errors) yaradır. Pul mütləq dəqiqlik tələb edir.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: numeric(5,2) tipinə 1000.00 yazsaq nə olar?</summary>
Həll: Xəta (Numeric value out of range) baş verər. Çünki <code>numeric(5,2)</code> o deməkdir ki, ümumilikdə maksimum 5 rəqəm ola bilər, ondan 2-si vergüldən sonra. Deməli vergüldən əvvəl yalnız 3 rəqəm qala bilər (maks 999.99).
</details>

⬅️ [Əvvəlki: SQL Dilinin Hissələri](03-sql-dilinin-hisseleri.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: Data Tipləri: Mətn](05-tipler-metn.md) ➡️
"""
with open('01-esaslar/04-tipler-numerik.md', 'w', encoding='utf-8') as f:
    f.write(f04)

# ==========================================
# 05-tipler-metn.md
# ==========================================
f05 = f"""> **Ön şərt:** [Data Tipləri: Numerik](04-tipler-numerik.md)

## 1. Qısa tərif
**Mətn tipləri** — sətir (string) məlumatlarını (adlar, ünvanlar, təsvirlər) saxlamaq üçün istifadə olunur. Əsas tiplər `CHAR`, `VARCHAR` və `TEXT`-dir.

## 2. Niyə lazımdır
Hər məlumat rəqəm deyil. E-poçt ünvanları, şifrə (hash) dəyərləri, məqalə mətnləri məhz bu tiplərlə saxlanılır. Düzgün uzunluq limiti qoymaq baza strukturunu və UI yoxlamalarını idarə etməyə kömək edir.

## 3. Tam sintaksis
- `CHAR(n)` / `CHARACTER(n)` — Sabit uzunluq. Əgər "n"-dən az simvol yazsanız, sonuna boşluqlar (space) əlavə edərək doldurur.
- `VARCHAR(n)` / `CHARACTER VARYING(n)` — Dəyişkən uzunluq. Maksimum "n" qədər ola bilər, az yazsanız əlavə boşluq qoymur, sadəcə yazdığınız qədər yer tutur.
- `TEXT` — Limitsiz dəyişkən uzunluq (Postgres-də maksimum ~1 GB).

## 4. Minimal misal
Mətn tipləri arasındakı davranış fərqi (`CHAR` necə boşluq artırır):

{run_sql("SELECT length('ab'::char(10)) as len_char, length('ab'::varchar(10)) as len_varchar, 'ab'::char(10) = 'ab        ' AS is_equal;")}

## 5. Real case (shopdb)
**Tapşırıq:** `shopdb.customers` cədvəlində tam adlarda "va" (məs: İvan, Sevda, Vahid) keçən müştəriləri tapaq. (`ILIKE` həm böyük, həm kiçik hərflərə qarşı həssas deyil - case-insensitive). Həmçinin ad və e-maili birəşdirib göstərək (`||` konkatenasiyası ilə).

{run_sql("SELECT full_name, full_name || ' <' || email || '>' AS formated_contact FROM customers WHERE full_name ILIKE '%va%' LIMIT 3;")}

## 6. Daxildə nə baş verir
**PostgreSQL Performansı (Müsahibənin gizli sirri):**
Digər bazalardan (MySQL, Oracle) fərqli olaraq PostgreSQL daxilində `CHAR`, `VARCHAR` və `TEXT` tiplərinin eyni arxitekturası (varlena struktur) var. Onların oxuma və yazma performansı arasında heç bir fərq YOXDUR. Hətta `CHAR(n)` bəzən yavaşdır, çünki hər dəfə boşluq artırıb-kəsmək (pad/trim) üçün əlavə əməliyyat edir. Uzunluq yoxlaması sadəcə qoruyucu constraint-dir, diskdə fərqli strukturda saxlanılmır.

## 7. Variantlar cədvəli
| Tip | Boşluqla doldurur? (Pad) | Məhdudiyyət (Limit) | Təklif olunan istifadə (Postgres-də) |
|-----|--------------------------|---------------------|---------------------------------------|
| `CHAR(n)` | Bəli | n | Heç vaxt işlətməyin (yalnız legacy sistemlər üçün qalır). |
| `VARCHAR(n)`| Xeyr | n | Vətəndaşlıq ID, Şifrə hashi, Poçt indeksi (konkret limit olduqda). |
| `TEXT` | Xeyr | ~ 1 GB | Ad, Ünvan, Açıqlama, Məqalə, Loglar. |

## 8. Tez-tez edilən səhvlər
Səhv 1: `VARCHAR(n)` limitini aşan mətn yazmağa çalışdıqda:

{run_sql("SELECT 'Çox uzun mətn'::varchar(5);", skip=True)}

Səhv 2: Quraşdırma (Collation) problemini unudaraq `ORDER BY` vermək.
**Collation problemi:** Əgər sistem standart `C.UTF-8` idisə, Azərbaycan əlifbası pozulur. Nəticəyə baxın ("Şamil" S-dən yox, Z-dən belə sonra, ən axırda gəlir):

{run_sql("SELECT full_name FROM customers WHERE full_name LIKE 'S%' OR full_name LIKE 'Ş%' ORDER BY full_name LIMIT 3;")}

Bunu düzəltmək üçün `COLLATE "az-AZ-x-icu"` istifadə olunur (Faza 0 README-də bəhs etdiyimiz ICU mexanizmi).

## 9. Performans qeydləri
- Postgres-də həmişə `TEXT` istifadə etmək məsləhətdir, hər hansı uzunluq məhdudiyyəti lazımdırsa (məsələn username < 50 simvol) cədvəl yaradanda CHECK constraint qoyulmalıdır.
- LIKE '%soz%' sorğuları standart B-Tree indekslərini İSTİFADƏ EDƏ BİLMİR və cədvəli tam oxuyur (Sequential Scan). Performans üçün TRİGRAM (pg_trgm) indeksləri quraşdırılmalıdır.

## 10. Müsahibə sualları
<details>
<summary>Sual: PostgreSQL-də sürət üçün <code>VARCHAR(50)</code> yoxsa <code>TEXT</code> istifadə etmək daha yaxşıdır?</summary>
Cavab: Performans olaraq heç bir fərqi yoxdur. İkisi də daxildə eyni mətn strukturunu ("varlena") istifadə edir. <code>VARCHAR(n)</code> sadəcə əlavə olaraq uzunluq constraint-ini yoxlayır ki, bu da çox cüzi overhead yarada bilər. Postgres xüsusi sənədlərində də bildirilir ki, uzunluq limiti vacib deyilsə, <code>TEXT</code> istifadə edin.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: "Salam Dünya" sözünün uzunluğunu necə taparsınız?</summary>
Həll: 
```sql
-- audit:skip
SELECT length('Salam Dünya');
-- və ya 
SELECT char_length('Salam Dünya');
```
</details>

⬅️ [Əvvəlki: Data Tipləri: Numerik](04-tipler-numerik.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: Data Tipləri: Tarix və Zaman](06-tipler-tarix-zaman.md) ➡️
"""
with open('01-esaslar/05-tipler-metn.md', 'w', encoding='utf-8') as f:
    f.write(f05)

print("Part 1 fayllari hazirdir.")
