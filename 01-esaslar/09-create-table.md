> **Ön şərt:** [NULL Anlayışı](08-null-anlayisi.md)

## 1. Qısa tərif
**CREATE TABLE** — DDL (Data Definition Language) qrupuna aid olan və verilənlər bazasında yeni bir cədvəl strukturu (sütunları və məhdudiyyətləri ilə birlikdə) yaratmaq üçün istifadə edilən SQL əmridir.

## 2. Niyə lazımdır
Məlumatları saxlamaq üçün əvvəlcə onların fiziki çərçivəsini və qaydalarını (sxemini) yaratmaq lazımdır. `CREATE TABLE` vasitəsilə biz həmçinin məlumatların bütövlüyünü (data integrity) qoruyan constraint-lər (məhdudiyyətlər) təyin edirik ki, sistemə yanlış məlumat yazılmasın.

## 3. Tam sintaksis
Cədvəl yaratmağın sintaksisində həm sütun səviyyəsində, həm də cədvəl səviyyəsində qaydalar təyin edilir:
```sql
-- audit:skip
CREATE TABLE cədvəl_adı (
    sutun1 tip [DEFAULT dəyər] [NOT NULL] [PRIMARY KEY],
    sutun2 tip [UNIQUE] [CHECK (şərt)],
    sutun3 tip REFERENCES başqa_cədvəl(sutun),
    CONSTRAINT constraint_adi CHECK (sutun1 > sutun2)
);
```

## 4. Minimal misal
Ən sadə cədvəl yaradılması və içinə data vurulması:

```sql
-- audit:skip
BEGIN;
CREATE TABLE sandbox.minimal_demo (
    id INT,
    ad TEXT
);
INSERT INTO sandbox.minimal_demo VALUES (1, 'Test');
SELECT * FROM sandbox.minimal_demo;
ROLLBACK;
```

**Nəticə:**
```text
BEGIN
CREATE TABLE
INSERT 0 1
 id |  ad  
----+------
  1 | Test
(1 row)

ROLLBACK
```


## 5. Real case (shopdb)
**Tapşırıq:** `shopdb` sisteminə müştərilərin şikayətlərini (tickets) qeyd edən yeni bir cədvəl lazımdır. Bu cədvəldə bəzi vacib məhdudiyyətlər olmalıdır.

```sql
-- audit:skip
BEGIN;
CREATE TABLE sandbox.support_tickets (
    ticket_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(customer_id),
    title VARCHAR(100) NOT NULL,
    status VARCHAR(20) DEFAULT 'OPEN',
    created_at TIMESTAMPTZ DEFAULT current_timestamp,
    priority INT,
    
    -- Table-level constraint (ad vermək yaxşı praktikadır)
    CONSTRAINT chk_priority_range CHECK (priority BETWEEN 1 AND 5)
);

INSERT INTO sandbox.support_tickets (customer_id, title, priority) 
VALUES (1, 'Login problem', 3);

SELECT * FROM sandbox.support_tickets;
ROLLBACK;
```

**Nəticə:**
```text
ERROR:  column "customer_id" referenced in foreign key constraint does not exist
```


**İzah:** 
- `GENERATED ALWAYS AS IDENTITY` — ID-nin avtomatik, təhlükəsiz artırılması.
- `NOT NULL` — Həmin xananın boş qalmasını qadağan edir.
- `DEFAULT` — Əgər INSERT zamanı dəyər verilməzsə, avtomatik yazılan dəyər.
- `REFERENCES` — Foreign Key (başqa cədvələ əlaqə).
- `CONSTRAINT ... CHECK` — Sütuna daxil edilən rəqəmin yalnız 1 ilə 5 arasında olmasına icazə verir.

## 6. Daxildə nə baş verir
Siz `CREATE TABLE` yazdıqda PostgreSQL diskdə `base/` qovluğunda bu cədvəl üçün fiziki bir fayl yaradır (filename = cədvəlin relfilenode ID-si). Eyni zamanda `pg_class`, `pg_attribute` və `pg_type` sistem kataloqlarına meta-məlumatlar (metadata) daxil edilir.

> 🐘 **Postgres-spesifik:** 
> PostgreSQL-də DDL əmrləri (CREATE TABLE daxil) Transactional-dır! Yuxarıdakı misallarda `BEGIN` ... `ROLLBACK` arasında cədvəl yaratdıq, məlumat yazdıq, amma sonda `ROLLBACK` ilə hər şeyi heç bir iz qoymadan sildik. Oracle-da `CREATE TABLE` həmin an "implicit commit" edir və geri qaytarıla bilməz.

## 7. Variantlar cədvəli
Alternativ `CREATE TABLE` üsulları:

| Əmr | Nə edir? | Nə vaxt istifadə edilir? |
|-----|----------|--------------------------|
| `CREATE TABLE AS SELECT ...` | Başqa cədvəldən seçilmiş sətirlərlə Dərhal yeni cədvəl yaradır. | Sürətli backup (yedək) və ya hesabat yaratmaq üçün. |
| `CREATE TABLE ... (LIKE old_table INCLUDING ALL)` | Yalnız STRUKTURU (indekslər daxil) kopyalayır, içi boş olur. | Köhnə cədvəlin eynisini yaratmaq istədikdə. |
| `CREATE TEMPORARY TABLE ...` | Tranzaksiya və ya sessiya bitəndə AVTOMATİK SİLİNƏN cədvəl yaradır. | Ara hesablamalar və müvəqqəti datalar üçün. |
| `CREATE UNLOGGED TABLE ...` | WAL (Transaction Log) yazılmayan cədvəl. Yazma sürəti çox yüksəkdir. | Keş (cache) məlumatları üçün. (Server çöksə, data itir). |

## 8. Tez-tez edilən səhvlər
Səhv: Constraint-lərə (məhdudiyyətlərə) ad verməmək (adları RDBMS-in öz ixtiyarına buraxmaq).
**Xəta Nümunəsi:** Constraint pozulduqda adsız və adlı constraint arasındakı fərq.

```sql
-- audit:skip
BEGIN;
CREATE TABLE sandbox.bad_table ( age INT CHECK (age > 18) );
CREATE TABLE sandbox.good_table ( age INT CONSTRAINT chk_adult_age CHECK (age > 18) );
-- Pis nümunə:
SELECT 'İndi adsız constraint pozulacaq:' AS info;
INSERT INTO sandbox.bad_table VALUES (10);
ROLLBACK;
```

**Nəticə:**
```text
ERROR:  new row for relation "bad_table" violates check constraint "bad_table_age_check"
DETAIL:  Failing row contains (10).
```


*(Fikir verin, xətada "bad_table_age_check" kimi qəribə ad çıxır. Əgər `chk_adult_age` kimi ad versək, tətbiq (backend) kodu bu xətanın nə mənaya gəldiyini adından asanlıqla tutub istifadəçiyə "Yaşınız 18-dən kiçikdir" mesajı göstərə bilər).*

## 9. Performans qeydləri
Yeni cədvəl yaradarkən sütunların sırası diskdəki həcmə (Alignment Padding) təsir edə bilər. Qayda olaraq sabit uzunluqlu və böyük baytlı tipləri (Məsələn 8 baytlıq `BIGINT`, `TIMESTAMPTZ`) cədvəlin əvvəlində, dəyişkən və qısa tipləri (`VARCHAR`, `BOOLEAN`) isə sonda qoymaq bəzən 10-15% diskə qənaət edir. 

## 10. Müsahibə sualları
<details>
<summary>Sual: PostgreSQL-də CREATE TABLE əmri geri (ROLLBACK) alına bilərmi?</summary>
Cavab: Bəli. PostgreSQL-də DDL əmrləri transactional-dır. Bu, məsələn, miqrasiyalar (database migrations) zamanı çox böyük üstünlükdür; əgər bir neçə cədvəl yaratmaq və dəyişmək prosesində bir xəta çıxarsa, hər şey əvvəlki tam sağlam halına geri qayıdır.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: `products` cədvəlindəki yalnız 50 manatdan bahalı məhsulları kopyalayaraq yeni bir cədvəl yaradın.</summary>
Həll: 
```sql
-- audit:skip
CREATE TABLE sandbox.expensive_products AS 
SELECT * FROM products WHERE price > 50;
```
</details>

⬅️ [Əvvəlki: NULL Anlayışı](08-null-anlayisi.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: ALTER TABLE](10-alter-table.md) ➡️
