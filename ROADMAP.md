# sql-interview-2026 Yol Xəritəsi (Roadmap)

Aşağıdakı mövzular hər faza üzrə planlaşdırılmışdır. Fayllar yaradıldıqca linklər əlavə ediləcək.

## Faza 0 — Quraşdırma
- [Quraşdırma README](00-qurasdirma/README.md)
- [Docker ilə Postgres](00-qurasdirma/01-docker-ile-postgres.md)
- [psql Əmrləri](00-qurasdirma/02-psql-emrleri.md)
- [GUI Alətləri](00-qurasdirma/03-gui-aletler.md)

## Faza 1 — RDBMS nəzəriyyəsi, data tipləri, DDL
- [01-esaslar/README](01-esaslar/README.md)
- [RDBMS nədir](01-esaslar/01-rdbms-nedir.md)
- [Relational model](01-esaslar/02-relational-model.md)
- [SQL dilinin hissələri](01-esaslar/03-sql-dilinin-hisseleri.md)
- [Tiplər: Numerik](01-esaslar/04-tipler-numerik.md)
- [Tiplər: Mətn](01-esaslar/05-tipler-metn.md)
- [Tiplər: Tarix və Zaman](01-esaslar/06-tipler-tarix-zaman.md)
- [Tiplər: Digər](01-esaslar/07-tipler-diger.md)
- [NULL anlayışı](01-esaslar/08-null-anlayisi.md)
- [CREATE TABLE](01-esaslar/09-create-table.md)
- [ALTER TABLE](01-esaslar/10-alter-table.md)
- [DROP, TRUNCATE, DELETE](01-esaslar/11-drop-truncate-delete.md)
- [Schema və search path](01-esaslar/12-schema-ve-search-path.md)
- [Identity və Sequence](01-esaslar/13-identity-ve-sequence.md)

## Faza 2 — DML + SELECT dərinliyi
- WHERE, ORDER BY, LIMIT
- DISTINCT
- NULL məntiqi

## Faza 3 — JOIN növləri + set əməliyyatları
- JOIN növləri
- UNION, INTERSECT, EXCEPT

## Faza 4 — Aggregate, GROUP BY, HAVING, window functions
- Aggregate funksiyalar
- GROUP BY və HAVING
- Window functions

## Faza 5 — Subquery, CTE, recursive CTE
- Subquery (Alt sorğular)
- CTE (Common Table Expressions)
- Recursive CTE

## Faza 6 — Constraint, index növləri, normalizasiya, ER dizayn
- Constraintlər
- Index növləri
- Normalizasiya
- ER dizayn

## Faza 7 — Transaction, ACID, isolation levels, lock, deadlock
- Transaction və ACID
- Isolation levels
- Lock və deadlock

## Faza 8 — View, materialized view, function, procedure, trigger
- View və materialized view
- Function və procedure
- Trigger

## Faza 9 — Postgres-spesifik
- JSONB
- Array
- Extension
- EXPLAIN ANALYZE
- VACUUM
- Partitioning

## Faza 10 — İdarəetmə və Təhlükəsizlik
- Backup və restore
- Role və permission
- Security
- Connection pooling
- Replication əsasları

## Faza 11 — Müsahibə və Audit
- Müsahibə sual bankı
- Tam repo audit
