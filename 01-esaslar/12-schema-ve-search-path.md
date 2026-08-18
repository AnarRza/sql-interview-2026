> **Ön şərt:** [DROP, TRUNCATE, DELETE](11-drop-truncate-delete.md)

## 1. Qısa tərif
**Schema (Sxem)** — verilənlər bazası daxilində məntiqi bir qovluqdur (namespace). Eyni bazada fərqli sxemlər yaradaraq cədvəlləri, funksiyaları qruplaşdırmaq olar (məs: `sales.orders` və `hr.employees`).
**search_path** — SQL sorğusunda cədvəlin adının qabağına sxemin adını yazmadıqda (məs: sadəcə `SELECT * FROM orders` yazdıqda), Postgres-in həmin cədvəli hansı "qovluqlarda" və hansı ardıcıllıqla axtaracağını təyin edən qlobal dəyişəndir.

## 2. Niyə lazımdır
Hər şeyi default olan `public` sxeminə yığmaq (xüsusən mikroxidmət arxitekturalarında) xaosa səbəb olur. Fərqli komandaların və ya tətbiq modullarının eyni adlı cədvəli (məs: həm "Satış", həm "Kadrlar" bölməsində `documents` cədvəli) ola bilər. Sxemlər ad toqquşmasının (name collision) qarşısını alır.

## 3. Tam sintaksis
- Sxem yaratmaq: `CREATE SCHEMA sxem_adi;`
- Cədvəli sxemdə yaratmaq: `CREATE TABLE sxem_adi.cedvel_adi (...);`
- `search_path`-ı baxmaq: `SHOW search_path;`
- `search_path`-ı dəyişmək: `SET search_path TO sxem1, sxem2, public;`

## 4. Minimal misal
Eyni adlı iki cədvəl fərqli sxemlərdə tamamilə dinc yanaşı yaşaya bilər:

```sql
-- audit:skip
BEGIN;
CREATE SCHEMA hr;
CREATE SCHEMA sales;
CREATE TABLE hr.documents (id INT, type TEXT);
CREATE TABLE sales.documents (id INT, total NUMERIC);
-- Nəticə uğurludur, heç bir xəta yoxdur.
ROLLBACK;
```

**Nəticə:**
```text
BEGIN
CREATE SCHEMA
CREATE SCHEMA
CREATE TABLE
CREATE TABLE
ROLLBACK
```


## 5. Real case (shopdb)
**Tapşırıq:** İndiyə qədər biz həmişə `sandbox.` sözünü (məsələn `CREATE TABLE sandbox.demo`) əllə yazırdıq. Çünki Postgres standart olaraq obyekti `public` sxemində axtarır. İndi `search_path`-ı elə dəyişək ki, birbaşa "demo2" yazanda `sandbox` sxeminə getsin.

```sql
-- audit:skip
BEGIN;
-- Əvvəlcə mövcud axtarış yolunu görək:
SHOW search_path;

-- İndi yolu dəyişirik. Birinci "sandbox", sonra "public" axtarsın.
SET search_path TO sandbox, public;

-- HANSI sxemdə yaratdığımızı yazmırıq!
CREATE TABLE demo_table (id INT);

-- Yoxlayaq: "demo_table" həqiqətən "sandbox" içinəmi düşdü?
SELECT table_schema, table_name 
FROM information_schema.tables 
WHERE table_name = 'demo_table';

ROLLBACK;
```

**Nəticə:**
```text
BEGIN
   search_path   
-----------------
 "$user", public
(1 row)

SET
CREATE TABLE
 table_schema | table_name 
--------------+------------
 sandbox      | demo_table
(1 row)

ROLLBACK
```

**İzah:** Postgres əvvəlcə `sandbox` qovluğuna baxdı, orada olmadığı üçün ora yaratdı. Eynilə `SELECT` yazanda da əvvəlcə `sandbox`-da axtaracaq.

## 6. Daxildə nə baş verir
Sxemlər fiziki qovluq (directory) DEYİL! Bütün sxemlərdəki bütün cədvəllərin faylları (relfilenodes) diskdə eyni `base/db_id/` qovluğunda qarışıq şəkildə saxlanılır. Sxem sadəcə `pg_namespace` adlı sistem cədvəlində saxlanılan **məntiqi (logical)** bir qrupdur.

## 7. Variantlar cədvəli
Sistemdə standart olaraq mövcud olan sxemlər:

| Sxem Adı | Məqsədi | Cədvəl yaratmaq olar? |
|----------|---------|-----------------------|
| `public` | Standart olaraq (Postgres 14-ə qədər) hər kəsin oxuyub-yazma icazəsi olan default sxem. | Bəli |
| `pg_catalog` | PostgreSQL-in öz daxili sistem cədvəllərini (`pg_class`, `pg_user`) saxlayır. | Xeyr (Qəti qadağandır) |
| `information_schema` | SQL standartına uyğun olan (bütün bazalarda ortaq) meta-məlumat cədvəlləri (views). | Xeyr |

> 🐘 **Postgres-spesifik:** 
> `pg_catalog` sxemi HƏMİŞƏ `search_path`-ın ən başında gizli olaraq mövcuddur. Yəni `SELECT * FROM pg_class;` yazdığınızda o onu mütləq tapacaq.

## 8. Tez-tez edilən səhvlər
Səhv 1: Yeni tətbiq (backend) qoşulur və `SELECT * FROM custom_schema.users` yerinə `SELECT * FROM users` yazıb xəta (relation does not exist) alır.
**Həlli:** Verilənlər bazasına qoşulan istifadəçi üçün defolt `search_path` təyin edilməlidir:
```sql
-- audit:skip
ALTER ROLE backend_user SET search_path TO custom_schema, public;
```

Səhv 2: `DROP SCHEMA schema_name;` yazdığınızda içində cədvəllər olduğu üçün xəta verir. İçindəki hər şeylə silmək üçün `CASCADE` yazılmalıdır: `DROP SCHEMA schema_name CASCADE;`.

## 9. Performans qeydləri
`search_path` çox uzun olmamalıdır (5-dən çox sxem). Çünki Postgres hər sorğuda cədvəli tapmaq üçün path-dəki sxemləri sırayla bir-bir yoxlayır. Bu həm query planlama (Query Planning) vaxtını cüzi artırır, həm də yanlış sxemdən (eyni adlı digər cədvəldən) məlumat oxuma riskini yaradır.

## 10. Müsahibə sualları
<details>
<summary>Sual: MySQL-də Schema nədir, PostgreSQL-də Schema nədir? Fərqi nələrdir?</summary>
Cavab: MySQL-də Schema elə Database deməkdir (ikisi eyni anlayışdır, sinonimdir). Lakin PostgreSQL-də Database və Schema fərqli iyerarxiyadır. Bir PostgreSQL serverində çoxlu Database ola bilər, hər Database-in içində də çoxlu Schema-lar (qovluqlar) ola bilər. Cədvəllər sxemlərin daxilində yerləşir.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: `reporting` adlı sxem yaradın və `orders` cədvəlini `public` sxemindən `reporting` sxeminə KÖÇÜRÜN.</summary>
Həll: 
```sql
-- audit:skip
CREATE SCHEMA reporting;
ALTER TABLE public.orders SET SCHEMA reporting;
```
</details>

⬅️ [Əvvəlki: DROP, TRUNCATE, DELETE](11-drop-truncate-delete.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: Identity və Sequence](13-identity-ve-sequence.md) ➡️
