> **Ön şərt:** [Data Tipləri: Tarix və Zaman](06-tipler-tarix-zaman.md)

## 1. Qısa tərif
Rəqəm, mətn və tarixdən əlavə, PostgreSQL müasir tətbiqlərin ehtiyaclarını qarşılamaq üçün **Boolean, UUID, ENUM, Array, Range və JSONB** kimi xüsusi tiplər də təqdim edir.

## 2. Niyə lazımdır
Hər şeyi mətn kimi saxlamaq (məs: UUID-ni VARCHAR(36) kimi, JSON-u TEXT kimi) performansı aşağı salır və axtarışı mümkünsüz edir. Postgres-in bu xüsusi tipləri optimallaşdırılmış yaddaş strukturu və xüsusi operatorlar (məs: JSON axtarışı üçün `@>`) təqdim edir.

## 3. Tam sintaksis
- `BOOLEAN` — Məntiqi tip (true, false, NULL).
- `UUID` — 128 bitlik Unikal İdentifikator (Universally Unique Identifier).
- `JSON` / `JSONB` — JSON məlumat strukturu. Həmişə `JSONB` işlədilir (B - binary deməkdir, indekslənə bilir).
- `ARRAY` — Eyni tipdən olan birdən çox dəyəri saxlamaq (məs: `integer[]`).
- `ENUM` — Məhdud seçimlər (CREATE TYPE name AS ENUM ('a','b');).

## 4. Minimal misal
Boolean, UUID və Array nümunəsi:

```sql
SELECT true::boolean, false::boolean, gen_random_uuid(), ARRAY[1, 2, 3]::integer[];
```

**Nəticə:**
```text
bool | bool |           gen_random_uuid            |  array  
------+------+--------------------------------------+---------
 t    | f    | 3687f622-bfa7-4e59-b30c-455d1bd787ba | {1,2,3}
(1 row)
```


## 5. Real case (shopdb)
**Tapşırıq:** `shopdb.products` cədvəlində `attributes` sütunu `JSONB` tipindədir. JSONB-nin içindən `reng` (color) atributu `qara` olan məhsulları axtaraq. Həmçinin `reng` dəyərini mətn kimi çıxaraq.

```sql
SELECT id as product_id, name, attributes->>'reng' AS product_color 
FROM products 
WHERE attributes @> '{"reng": "qara"}' 
LIMIT 3;
```

**Nəticə:**
```text
product_id |   name   | product_color 
------------+----------+---------------
          2 | Məhsul 2 | qara
          4 | Məhsul 4 | qara
          6 | Məhsul 6 | qara
(3 rows)
```


**İzah:** `->>` operatoru JSON-un içindəki key-in dəyərini text kimi çıxarır. `@>` operatoru isə JSON-un sağdakı strukturla örtüşdüyünü (contain) yoxlayır və **GIN (Generalized Inverted Index)** üzərində işləyərək inanılmaz sürət təmin edir.

## 6. Daxildə nə baş verir
- **BOOLEAN:** PostgreSQL-də boolean cəmi 1 bayt yer tutur. O, **üç vəziyyətlidir (Three-valued logic)**: `true`, `false` və `NULL`.
- **JSON vs JSONB:** JSON mətni daxil edildiyi kimi (boşluqlarla birlikdə) saxlayır və hər oxuduqda parse edir. JSONB isə mətni binary formata çevirib, boşluqları silib, unikal key-ləri sıralayıb saxlayır. Bu yazanda bir az vaxt aparır, amma oxuyanda və axtaranda 1000 dəfəyə qədər sürətlidir.
- **UUID:** Əgər siz UUID-ni VARCHAR(36) kimi saxlasanız o 37 bayt yer tutacaq və müqayisəsi çətin olacaq. UUID tiplə saxladıqda isə 16 bayt tutur və rəqəm kimi sürətlə müqayisə edilir.

## 7. Variantlar cədvəli
NoSQL ehtiyacı yarandıqda Postgres-in təklifi:

| Tip | Üstünlüyü | Nə vaxt işlətmək olar? |
|-----|-----------|------------------------|
| `JSONB` | Relational cədvələ NoSQL çevikliyi qatır. | Obyektin xüsusiyyətləri hər an dəyişərsə (məs: e-commerce məhsul atributları). |
| `ARRAY` | Başqa cədvəl açmadan 1:N əlaqə qurmaq. | Məsələn məqalənin tag-ləri (`tags text[]`). |
| `ENUM` | Yalnız icazə verilən text-in daxil edilməsi. | Statuslar ('pending', 'shipped', 'delivered'). |
| `UUID` | İzlənilməsi/təxmin edilməsi qeyri-mümkün ID. | Auto-increment rəqəm ID-lər rəqibə satış sayınızı sızdıra biləndə. |

## 8. Tez-tez edilən səhvlər
Səhv: Boolean sahəsinə string yazmaq və ya səhv müqayisə etmək. Postgres `"t"`, `"true"`, `"y"`, `"yes"`, `"1"` dəyərlərini `true` kimi qəbul edir.
Amma əgər booleanı belə yoxlasanız:

```sql
SELECT true = 'yes'::boolean, false = '0'::boolean;
```

**Nəticə:**
```text
?column? | ?column? 
----------+----------
 t        | t
(1 row)
```


Bu normaldır. Lakin booleanı `=` ilə yoxlamağa ehtiyac yoxdur. Sadəcə `WHERE is_active` yazmaq kifayətdir.

## 9. Performans qeydləri
`JSONB` çox güclüdür, lakin hər şeyi JSONB içində saxlamaq SQL-in relation (əlaqə) gücünü zəiflədir. Yalnız axtarış tələb etməyən və ya dinamik olan sahələri JSONB edin. Həmçinin, JSONB sahələri üzərində normal B-Tree indeksi işləmir, mütləq GIN (və ya GiST) indeksi yaradılmalıdır.

## 10. Müsahibə sualları
<details>
<summary>Sual: Niyə PostgreSQL-də JSON əvəzinə həmişə JSONB işlədirik?</summary>
Cavab: Çünki JSONB məlumatı binary (ikilik) formatda strukturlu şəkildə saxlayır. Bu, yazma əməliyyatını cüzi yavaşlatsa da, məlumat oxumağı, GIN indekslərindən istifadə edərək JSON içində key-value axtarışlarını dəfələrlə sürətləndirir. Eyni zamanda lazımsız boşluqları silir.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: UUID necə yaradılır?</summary>
Həll: PostgreSQL 13-dən etibarən əlavə extension olmadan birbaşa <code>gen_random_uuid()</code> funksiyası ilə yaranır.
</details>

⬅️ [Əvvəlki: Data Tipləri: Tarix və Zaman](06-tipler-tarix-zaman.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: NULL Anlayışı](08-null-anlayisi.md) ➡️
