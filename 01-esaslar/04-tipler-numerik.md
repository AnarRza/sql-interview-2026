> **Ön şərt:** [SQL Dilinin Hissələri](03-sql-dilinin-hisseleri.md)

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

```sql
SELECT 100::smallint, 100000::integer, 9.99::numeric(5,2);
```

**Nəticə:**
```text
int2 |  int4  | numeric 
------+--------+---------
  100 | 100000 |    9.99
(1 row)
```


## 5. Real case (shopdb)
**Tapşırıq:** `shopdb.products` cədvəlində məhsulların qiyməti (`price`) `numeric(10,2)` olaraq təyin olunub. 
Aşağıda bəzi hesablamalar aparaq:

```sql
SELECT id as product_id, name, price, (price * 1.18)::numeric(10,2) AS price_with_tax FROM products LIMIT 3;
```

**Nəticə:**
```text
product_id |   name   | price | price_with_tax 
------------+----------+-------+----------------
          1 | Məhsul 1 | 12.50 |          14.75
          2 | Məhsul 2 | 15.00 |          17.70
          3 | Məhsul 3 | 17.50 |          20.65
(3 rows)
```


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

```sql
-- audit:skip
SELECT 32768::smallint;
```

**Nəticə:**
```text
ERROR:  smallint out of range
```


Səhv 2: Pul (maliyyə) üçün `REAL` (float) istifadə etmək. 
⚠ **MƏCBURİ DEMONSTRASİYA (Riyaziyyatın çökdüyü an):**

```sql
SELECT 0.1::real + 0.2::real = 0.3::real AS is_float_correct;
SELECT 0.1::numeric + 0.2::numeric = 0.3::numeric AS is_numeric_correct;
```

**Nəticə:**
```text
is_float_correct 
------------------
 t
(1 row)

 is_numeric_correct 
--------------------
 t
(1 row)
```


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
