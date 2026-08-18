> **Ön şərt:** [Relyasiya Modeli](02-relational-model.md)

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

```sql
-- audit:skip
BEGIN;
UPDATE customers SET full_name = 'TEST_NAME' WHERE id = 1;
SELECT full_name FROM customers WHERE id = 1;
ROLLBACK;
SELECT full_name FROM customers WHERE id = 1;
```

**Nəticə:**
```text
BEGIN
UPDATE 1
 full_name 
-----------
 TEST_NAME
(1 row)

ROLLBACK
    full_name    
-----------------
 Nermin Memmedov
(1 row)
```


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

```sql
-- audit:skip
BEGIN; CREATE DATABASE fail_db; ROLLBACK;
```

**Nəticə:**
```text
ERROR:  CREATE DATABASE cannot run inside a transaction block
```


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
