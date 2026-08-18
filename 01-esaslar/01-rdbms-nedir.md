> **Ön şərt:** [Quraşdırma README](../00-qurasdirma/README.md)

## 1. Qısa tərif
**RDBMS (Relational Database Management System)** — məlumatları bir-biri ilə əlaqəli cədvəllər şəklində saxlayan və idarə edən sistemdir. Əsasən SQL (Structured Query Language) istifadə edərək məlumatlar üzərində əməliyyatlar (CRUD) aparmağa imkan verir.

## 2. Niyə lazımdır
Adi mətn faylları (TXT, CSV) və ya sadə fayl sistemləri ilə müqayisədə RDBMS məlumatların bütövlüyünü (data integrity), eyni anda çoxlu istifadəçinin problemsiz işləməsini (concurrency) və məlumatın qorunmasını (ACID xüsusiyyətləri ilə) təmin edir. Əgər RDBMS olmasaydı, hər bir proqramçı faylı oxumaq, yazmaq, kilidləmək (lock) və məlumat axtarışını sıfırdan özü yazmalı olacaqdı.

## 3. Tam sintaksis
RDBMS-ə qoşulmaq və ümumi versiyanı/bağlantı vəziyyətini öyrənmək üçün PostgreSQL-in psql alətindən xüsusi meta-əmrlər və SQL funksiyaları istifadə olunur:
- `\conninfo` — Mövcud əlaqə (bağlantı) barədə məlumat verir.
- `SELECT version();` — İşlədilən PostgreSQL versiyasını və serverin əməliyyat sistemini göstərir.

## 4. Minimal misal
Aşağıda PostgreSQL serverinə bağlantının və versiyasının minimal formada yoxlanılması göstərilir.

```sql
-- audit:skip
\conninfo
SELECT version();
```

**Nəticə:**
```text
You are connected to database "shopdb" as user "sqledu" via socket in "/var/run/postgresql" at port "5432".
                                                       version                                                        
----------------------------------------------------------------------------------------------------------------------
 PostgreSQL 16.15 (Debian 16.15-1.pgdg13+2) on x86_64-pc-linux-gnu, compiled by gcc (Debian 14.2.0-19) 14.2.0, 64-bit
(1 row)
```


## 5. Real case (shopdb)
**Tapşırıq:** Müsahibədə sizdən hazırkı sistemin və verilənlər bazasının sağlamlığını sübut edən kiçik bir məlumat istəyə bilərlər. Bizim `shopdb`-yə aid ən sadə real bağlantı nümunəsi:

```sql
\conninfo
SELECT current_database(), current_user;
```

**Nəticə:**
```text
You are connected to database "shopdb" as user "sqledu" via socket in "/var/run/postgresql" at port "5432".
 current_database | current_user 
------------------+--------------
 shopdb           | sqledu
(1 row)
```


**İzah:** Bu çıxış sübut edir ki, biz həqiqətən Docker üzərində IPv4 (127.0.0.1 və ya Docker IP) üzərindən 5432 portu ilə `shopdb` bazasına `sqledu` istifadəçisi olaraq qoşulmuşuq.

## 6. Daxildə nə baş verir
**Client-server modeli:**
- Siz `psql` və ya hər hansı bir proqram (DBeaver, Node.js) vasitəsilə qoşulduqda, Postgres serverində mərkəzi **postmaster** prosesi sizin üçün xüsusi bir **backend process** (işçi proses) yaradır.
- Bu backend prosesi yalnız sizin connection-unuza xidmət edir. O, sorğularınızı alır, parser-dən keçirir, **query planner/optimizer** vasitəsilə ən uyğun icra planını qurur və nəticəni geri qaytarır.

## 7. Variantlar cədvəli
RDBMS dünyasında alternativlər mövcuddur. Həmçinin NoSQL ilə qısa müqayisəsi:

| Opsiya | Nə edir | Nə vaxt işlədilir |
|--------|---------|-------------------|
| **PostgreSQL** | Açıq qaynaqlı, ən inkişaf etmiş RDBMS. | Mürəkkəb sorğular, JSONB dəstəyi, güclü constraint-lər tələb olunduqda. |
| **MySQL** | Daha sadə, sürətli və məşhur RDBMS. | Sadə web proyektləri, WordPress kimi CMS-lər üçün. |
| **Oracle** | Pullu, enterprise səviyyəli sistem. | Çox böyük korporativ sistemlər (banklar, dövlət layihələri). |
| **SQLite** | Fayl əsaslı kiçik RDBMS. Server tələb etmir. | Mobil tətbiqlər, lokal testlər, kiçik script-lər. |
| **NoSQL (MongoDB)** | Document store. Cədvəl yox, JSON saxlayır. | Sxemsiz data, sürətli yazma tələbi, transaction çox vacib olmadıqda. |

*Qeyd:* NoSQL o vaxt **səhv seçimdir** ki, məlumatlar arasında ciddi əlaqələr (relations) var və ACID (tam etibarlılıq) mütləqdir (məsələn, mühasibat, maliyyə).

## 8. Tez-tez edilən səhvlər
Səhv: NoSQL kimi davranıb hər şeyi bir sütunda (JSON formatında) saxlamağa çalışmaq. Bu, SQL-in gücünü (JOIN-lər, index-lər) yox edir.
RDBMS-də baza adətən normalizasiya olunmuş şəkildə yaradılır.

Aşağıdakı nümunədə olmayan bir cədvələ və ya yanlış bir funksiyaya müraciət edərkən alınan **real xəta mesajı** göstərilir:

```sql
-- audit:skip
SELECT non_existent_function();
```

**Nəticə:**
```text
ERROR:  function non_existent_function() does not exist
LINE 1: SELECT non_existent_function();
               ^
HINT:  No function matches the given name and argument types. You might need to add explicit type casts.
```


## 9. Performans qeydləri
RDBMS-in əsas performans problemi böyük həcmli verilənlər zamanı **I/O (disk oxuma)** əməliyyatlarıdır. Cədvəllər düzgün indekslənmədikdə və ya çoxlu sayda JOIN-lər edildikdə RAM (yaddaş) və CPU (prosessör) ciddi şəkildə istifadə olunur. Belə hallarda scaling (vertikal və horizontal) və query optimizasiyası zəruridir.

## 10. Müsahibə sualları
<details>
<summary>Sual: Fayl sistemi (TXT/Excel) əvəzinə niyə RDBMS işlədirik?</summary>
Cavab: RDBMS ACID prinsiplərini (Atomicity, Consistency, Isolation, Durability) qoruyur. Eyni anda yüzlərlə adamın (concurrency) eyni faylı pozmadan redaktə etməsini, həmçinin sürətli axtarışı (B-Tree index-lər) təmin edir. Excel-də 10 milyon sətri saniyələr içində filterləmək və cəmləmək (aggregate) praktik olaraq mümkün deyil.
</details>

<details>
<summary>Sual: Postmaster prosesi nədir?</summary>
Cavab: PostgreSQL serveri qalxdıqda işə düşən əsas idarəedici prosesdir. Hər yeni müştəri (client) qoşulduqda, postmaster onun üçün yeni bir "backend" (işçi) proses forklayır (yaradır).
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: Öz maşınınızda bazanın versiyasını yoxlayın</summary>
Həll:
```sql
SELECT version();
```
</details>

⬅️ Əvvəlki | 🏠 [Ana səhifə](README.md) | [Növbəti: Relyasiya Modeli](02-relational-model.md) ➡️
