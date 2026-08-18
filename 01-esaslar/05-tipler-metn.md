> **Ön şərt:** [Data Tipləri: Numerik](04-tipler-numerik.md)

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

```sql
SELECT length('ab'::char(10)) as len_char, length('ab'::varchar(10)) as len_varchar, 'ab'::char(10) = 'ab        ' AS is_equal;
```

**Nəticə:**
```text
len_char | len_varchar | is_equal 
----------+-------------+----------
        2 |           2 | t
(1 row)
```


## 5. Real case (shopdb)
**Tapşırıq:** `shopdb.customers` cədvəlində tam adlarda "va" (məs: İvan, Sevda, Vahid) keçən müştəriləri tapaq. (`ILIKE` həm böyük, həm kiçik hərflərə qarşı həssas deyil - case-insensitive). Həmçinin ad və e-maili birəşdirib göstərək (`||` konkatenasiyası ilə).

```sql
SELECT full_name, full_name || ' <' || email || '>' AS formated_contact FROM customers WHERE full_name ILIKE '%va%' LIMIT 3;
```

**Nəticə:**
```text
full_name    |          formated_contact           
----------------+-------------------------------------
 Elvin Eliyeva  | Elvin Eliyeva <user10@example.com>
 Nermin Eliyeva | Nermin Eliyeva <user11@example.com>
 Vusal Eliyeva  | Vusal Eliyeva <user12@example.com>
(3 rows)
```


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

```sql
-- audit:skip
SELECT 'Çox uzun mətn'::varchar(5);
```

**Nəticə:**
```text
varchar 
---------
 Çox u
(1 row)
```


Səhv 2: Quraşdırma (Collation) problemini unudaraq `ORDER BY` vermək.
**Collation problemi:** Əgər sistem standart `C.UTF-8` idisə, Azərbaycan əlifbası pozulur. Nəticəyə baxın ("Şamil" S-dən yox, Z-dən belə sonra, ən axırda gəlir):

```sql
SELECT full_name FROM customers WHERE full_name LIKE 'S%' OR full_name LIKE 'Ş%' ORDER BY full_name LIMIT 3;
```

**Nəticə:**
```text
full_name     
------------------
 Sevinj Eliyeva
 Sevinj Hesenov
 Sevinj Huseynova
(3 rows)
```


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
