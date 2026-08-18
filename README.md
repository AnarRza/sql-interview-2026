# SQL Interview 2026 - PostgreSQL Bilik Bazası

Bu repozitoriya, 2026-cı ilin reallıqlarına uyğun olaraq, PostgreSQL üzrə həm fundamental, həm də irəli səviyyə bilikləri özündə cəmləşdirən, müsahibələrə hazırlıq məqsədli tam təcrübi və strukturlaşdırılmış bilik bazasıdır. Bütün dərslər və sorğular həqiqi verilənlər bazası üzərində, sübuta yetirilmiş və təsdiqlənmiş şəkildə yazılır.

## Repozitoriyanı Necə Çalışdırmalı?

1. **Repozitoriyanı klonlayın və docker qovluğuna daxil olun:**
   ```bash
   git clone <repo-url> sql-interview-2026
   cd sql-interview-2026/docker
   ```

2. **Mühit dəyişənlərini ayarlayın:**
   - **Git Bash istifadəçiləri üçün:**
     ```bash
     cp .env.example .env
     ```
   - **PowerShell istifadəçiləri üçün:**
     ```powershell
     Copy-Item .env.example .env
     ```

3. **Konteyneri qaldırın:**
   ```bash
   docker compose up -d
   ```

> **VACİB QEYD (Dil Dəstəyi barədə):**
> Docker konteyneri məqsədli şəkildə `C.UTF-8` locale ilə quraşdırılır. Bu, hər mühitdə (Windows, Mac, Linux) skriptlərin qırılmadan, deterministik formada çalışmasını təmin edir. Lakin bunun nəticəsi olaraq `ORDER BY` istifadə edərkən azərbaycan hərfləri (ə, ö, ü və s.) əlifba sırasının sonunda gələcəkdir. Düzgün ardıcıllıq üçün ICU collation istifadə edə bilərsiniz:
> ```sql
> SELECT full_name FROM customers ORDER BY full_name COLLATE "az-AZ-x-icu";
> ```

## Standart Bağlantı Əmri
Sistem hazır olduqdan sonra, bütün dərslər üçün verilənlər bazasına daxil olmaq üçün YALNIZ aşağıdakı komandadan istifadə edəcəyik:

```bash
docker exec -it sqledu-pg16 psql -U sqledu -d shopdb
```

## Verilənlər Bazasının Yoxlanılması
Sistem ilk dəfə qalxdıqda, verilənlər bazasının sağlamlığını və uzlaşmasını yoxlayan xüsusi skript (`03-verify.sql`) arxa planda avtomatik çalışır. Bu testlərin nəticəsinə baxmaq üçün 2 yolunuz var:

1. **Docker loglarından baxmaq:**
   ```bash
   docker compose logs postgres | grep -A 20 yoxlama
   ```

2. **Yenidən manual yoxlamaq:**
   ```bash
   docker exec -i sqledu-pg16 psql -U sqledu -d shopdb < init/03-verify.sql
   ```

## Fazaların Status Cədvəli

| № | Mövzu | Status |
|---|---|---|
| Faza 0 | Repo skeleti, Docker + shopdb seed | ✅ Hazır |
| Faza 1 | RDBMS nəzəriyyəsi, data tipləri, DDL | 🚧 Hazırlanır |
| Faza 2 | DML + SELECT dərinliyi | 🚧 Hazırlanır |
| Faza 3 | JOIN növləri + set əməliyyatları | 🚧 Hazırlanır |
| Faza 4 | Aggregate, GROUP BY, HAVING, window functions | 🚧 Hazırlanır |
| Faza 5 | Subquery, CTE, recursive CTE | 🚧 Hazırlanır |
| Faza 6 | Constraint, index növləri, normalizasiya, ER dizayn | 🚧 Hazırlanır |
| Faza 7 | Transaction, ACID, isolation levels, lock, deadlock | 🚧 Hazırlanır |
| Faza 8 | View, materialized view, function, procedure, trigger | 🚧 Hazırlanır |
| Faza 9 | Postgres-spesifik | 🚧 Hazırlanır |
| Faza 10 | İdarəetmə və Təhlükəsizlik | 🚧 Hazırlanır |
| Faza 11 | Müsahibə və Audit | 🚧 Hazırlanır |

## Audit Skriptlərinin İşlədilməsi

Repozitoriyanın daxili strukturunun bütövlüyünü yoxlamaq üçün repo-nun kök qovluğundan aşağıdakı audit skriptlərini çalışdıra bilərsiniz (Git Bash tələb olunur):

```bash
bash scripts/audit-format.sh
bash scripts/audit-sql.sh
bash scripts/audit-links.sh
bash scripts/audit-toc.sh
```
