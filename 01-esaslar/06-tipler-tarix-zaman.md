> **Ön şərt:** [Data Tipləri: Mətn](05-tipler-metn.md)

## 1. Qısa tərif
**Tarix və Zaman Tipləri** — məlumat bazasında gün, ay, il və saat məlumatlarını saxlamaq üçün istifadə olunur. Əsas tiplər `DATE`, `TIME`, `TIMESTAMP` və `TIMESTAMPTZ` (Timestamp with time zone)-dir.

## 2. Niyə lazımdır
Tarixləri VARCHAR (mətn) kimi saxlamaq ən böyük səhvlərdən biridir. Xüsusi tarix tipləri istifadə etməklə biz 2 tarix arasındakı fərqi tapa (məsələn, müştəri neçə gündür bizimlədir), tarixləri düzgün sort edə (sıralaya) və saat qurşaqları (timezone) problemlərindən qaça bilərik.

## 3. Tam sintaksis
- `DATE` — Yalnız tarix (İl, Ay, Gün). Məs: `2026-08-18`.
- `TIME` — Yalnız saat (Saat, Dəqiqə, Saniyə, Mikrosaniyə).
- `TIMESTAMP` (və ya `TIMESTAMP WITHOUT TIME ZONE`) — Tarix və Saat birlikdə. Lakin **saat qurşağı yoxdur**.
- `TIMESTAMPTZ` (və ya `TIMESTAMP WITH TIME ZONE`) — Tarix, Saat və **saat qurşağı**. Dünya miqyaslı tətbiqlər üçün tək düzgün seçim.
- `INTERVAL` — İki tarix arasındakı fərq və ya müddət (məs: "3 days 2 hours").

## 4. Minimal misal
Hazırkı vaxtı fərqli funksiyalarla almaq:

```sql
SELECT current_date, current_time, current_timestamp;
```

**Nəticə:**
```text
current_date |    current_time    |       current_timestamp       
--------------+--------------------+-------------------------------
 2026-08-18   | 07:45:51.003003+00 | 2026-08-18 07:45:51.003003+00
(1 row)
```


## 5. Real case (shopdb)
**Tapşırıq:** `shopdb.orders` cədvəlində `order_date` sütunu `TIMESTAMPTZ` olaraq təyin edilib. 
Müştərinin sifariş verdiyi tarixdən 3 gün sonranı (gözlənilən çatdırılma) hesablayaq və yalnız ili çıxaraq (`EXTRACT` ilə):

```sql
SELECT id as order_id, order_date, order_date + INTERVAL '3 days' AS delivery_date, EXTRACT(year FROM order_date) AS order_year FROM orders LIMIT 3;
```

**Nəticə:**
```text
order_id | order_date |    delivery_date    | order_year 
----------+------------+---------------------+------------
        1 | 2024-01-04 | 2024-01-07 00:00:00 |       2024
        2 | 2024-01-07 | 2024-01-10 00:00:00 |       2024
        3 | 2024-01-10 | 2024-01-13 00:00:00 |       2024
(3 rows)
```


## 6. Daxildə nə baş verir
- **TIMESTAMP** məlumatı diskdə 8 baytlıq integer (tam ədəd) kimi, 2000-ci il 1 Yanvar gecəyarısından keçən mikrosaniyələr olaraq saxlanılır.
- ⚠ **Ən Vacib Məqam:** `TIMESTAMPTZ` daxilində saat qurşağı adını ("Asia/Baku" kimi) SAXLAMIR! O həmişə vaxtı UTC-yə çevirib diskə yazır. Oxuyanda isə müştərinin (client) qoşulduğu saat qurşağına çevirib göstərir.

## 7. Variantlar cədvəli
Tarix alma funksiyaları arasındakı fərq:

| Funksiya | Nə vaxt dəyişir? | Nə vaxt işlədilir? |
|----------|------------------|--------------------|
| `now()` / `current_timestamp` | Tranzaksiyanın (Transaction) başlanğıcında sabitləşir. | `created_at` üçün default dəyər. Eyni tranzaksiyada hamısı eyni vaxtı alsın deyə. |
| `statement_timestamp()` | Hər bir SQL əmrinin başlanğıcında dəyişir. | Tranzaksiya içindəki ayrı-ayrı query-lərin vaxtını ölçmək. |
| `clock_timestamp()` | Funksiya hər çağırılanda real vaxtı alır. | Uzun çəkən query-nin içindəki sətirlərin ardıcıllığını ölçmək üçün (audit log). |

## 8. Tez-tez edilən səhvlər
Səhv: `TIMESTAMP` istifadə edib, sonra serverin yerini dəyişdikdə bütün qeydlərin 4 saat sürüşməsi.
**Real sübut:** `TIMESTAMPTZ` necə işləyir:

```sql
SHOW timezone;
SELECT '2026-08-18 12:00:00+04'::timestamptz AS baku_time;
SET timezone = 'UTC';
SELECT '2026-08-18 12:00:00+04'::timestamptz AS utc_time;
SET timezone = 'Asia/Baku'; -- Geri qaytaraq
```

**Nəticə:**
```text
TimeZone 
----------
 Etc/UTC
(1 row)

       baku_time        
------------------------
 2026-08-18 08:00:00+00
(1 row)

SET
        utc_time        
------------------------
 2026-08-18 08:00:00+00
(1 row)

SET
```


Gördüyünüz kimi, data dəyişmir, sadəcə baxdığınız timezone dəyişəndə göstərim forması dəyişir. Əgər `TIMESTAMP` (timezone-suz) olsaydı, həmişə "12:00" göstərəcəkdi və bu beynəlxalq tətbiqlərdə fəlakətə səbəb olur (biri Bakıdan 12-də alıb, o biri Londondan 12-də, fərq bilnmir).

## 9. Performans qeydləri
`DATE` və `TIMESTAMP` axtarışları bəzən funksiyalarla edildikdə indeksləri işlətmir (Index Scan yerine Seq Scan olur).
Pis: `WHERE EXTRACT(year FROM order_date) = 2026`
Yaxşı: `WHERE order_date >= '2026-01-01' AND order_date < '2027-01-01'` (Bu B-Tree index-ni istifadə edəcək).

## 10. Müsahibə sualları
<details>
<summary>Sual: TIMESTAMP və TIMESTAMPTZ arasında fərq nədir? Hansını seçməliyik?</summary>
Cavab: Həmişə <code>TIMESTAMPTZ</code> seçməliyik. TIMESTAMP vaxtı daxil edildiyi kimi saxlayır və dünyanın harasından baxırsan bax, eyni rəqəmi göstərir (bu səhvdir). TIMESTAMPTZ isə daxil edilən vaxtı UTC-yə çevirib saxlayır. Client bazaya qoşulanda öz timezone-una uyğun olaraq avtomatik konvertasiya edilmiş vaxtı görür.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: order_date sütunundakı vaxtları yalnız ayın və günün əvvəlinə yuvarlaqlaşdıran (truncate edən) funksiya hansıdır?</summary>
Həll: 
```sql
-- audit:skip
SELECT date_trunc('month', order_date), date_trunc('day', order_date) FROM orders;
```
</details>

⬅️ [Əvvəlki: Data Tipləri: Mətn](05-tipler-metn.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: Data Tipləri: Digər](07-tipler-diger.md) ➡️
