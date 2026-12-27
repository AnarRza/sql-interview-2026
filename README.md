# SQL Interview 2026

PostgreSQL üzrə müsahibəyə hazırlıq qeydlərim. Hər mövzuda qısa izah, nümunə sorğular və tapşırıqlar var. Sorğuların hamısı Docker-də qalxan `shopdb` bazası üzərində yoxlanılıb.

## Qurulum

Docker lazımdır.

```bash
git clone https://github.com/AnarRza/sql-interview-2026.git
cd sql-interview-2026/docker
cp .env.example .env
docker compose up -d
```

PowerShell-də `cp` əvəzinə `Copy-Item .env.example .env` yazın.

Bazaya qoşulmaq:

```bash
docker exec -it sqledu-pg16 psql -U sqledu -d shopdb
```

Konteyner ilk dəfə qalxanda `init/` qovluğundakı skriptlər sxemi yaradır, test datasını yükləyir və `03-verify.sql` yoxlamasını işə salır. Nəticəyə baxmaq üçün:

```bash
docker compose logs postgres | grep -A 20 yoxlama
```

Yoxlamanı əl ilə təkrar etmək üçün:

```bash
docker exec -i sqledu-pg16 psql -U sqledu -d shopdb < init/03-verify.sql
```

Konteyner `C.UTF-8` locale ilə qurulur ki, nəticələr hər sistemdə eyni olsun. Bunun bir yan təsiri var: `ORDER BY`-da ə, ö, ü kimi hərflər sona düşür. Azərbaycan əlifbası ilə sıralamaq lazımdırsa:

```sql
SELECT full_name FROM customers ORDER BY full_name COLLATE "az-AZ-x-icu";
```

## Mövzular

| Faza | Mövzu | Vəziyyət |
|---|---|---|
| 0 | [Qurulum: Docker, psql, GUI alətləri](00-qurasdirma/) | hazırdır |
| 1 | [RDBMS əsasları, data tipləri, DDL](01-esaslar/) | hazırdır |
| 2 | DML və SELECT | yazılır |
| 3 | JOIN növləri və set əməliyyatları | yazılır |
| 4 | Aggregate, GROUP BY, HAVING, window functions | yazılır |
| 5 | Subquery, CTE, recursive CTE | yazılır |
| 6 | Constraint, index növləri, normalizasiya, ER dizayn | yazılır |
| 7 | Transaction, ACID, isolation level, lock, deadlock | yazılır |
| 8 | View, materialized view, function, procedure, trigger | yazılır |
| 9 | PostgreSQL-ə xas imkanlar | yazılır |
| 10 | İdarəetmə və təhlükəsizlik | yazılır |
| 11 | Müsahibə və audit | yazılır |

Ətraflı plan [ROADMAP.md](ROADMAP.md) faylındadır.

## Yoxlama skriptləri

Repo-nun formatını, SQL bloklarını, linkləri və mündəricatı yoxlayır. Kök qovluqdan, Git Bash və ya Linux shell-də işə salın:

```bash
bash scripts/audit-format.sh
bash scripts/audit-sql.sh
bash scripts/audit-links.sh
bash scripts/audit-toc.sh
```
