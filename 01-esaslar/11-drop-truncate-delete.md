> **Ön şərt:** [ALTER TABLE](10-alter-table.md)

## 1. Qısa tərif
Məlumatları və ya cədvəlləri silmək üçün SQL-də üç əsas əmr var: 
1. **DROP TABLE** (DDL) — Cədvəli içindəki məlumatlarla birlikdə tamamilə (strukturu qarışıq) ləğv edir.
2. **TRUNCATE TABLE** (DDL) — Cədvəlin strukturunu saxlayır, içindəki *bütün* məlumatları fiziki olaraq birbaşa boşaldır (faylı resetləyir).
3. **DELETE FROM** (DML) — Şərtə (WHERE) uyğun sətirləri məntiqi olaraq tək-tək silir.

## 2. Niyə lazımdır
Bu üç əmrin fərqini bilmək həm müsahibələrin ən populyar sualına cavab vermək, həm də bazada yer boşaldarkən düzgün aləti seçmək üçün kritikdir. Böyük datanı (məsələn, 1 ilik köhnə loqları) `DELETE` ilə silməyə cəhd etsəniz, baza saatlarla kilidlənə, RAM dolaraq sistem çökə bilər.

## 3. Tam sintaksis
```sql
-- audit:skip
-- 1. DROP
DROP TABLE cədvəl_adı [CASCADE];

-- 2. TRUNCATE
TRUNCATE TABLE cədvəl_adı [RESTART IDENTITY] [CASCADE];

-- 3. DELETE
DELETE FROM cədvəl_adı WHERE şərt;
```

## 4. Minimal misal
Bu üç əmrin işləmə prinsipini kiçik bir testlə görək.

```sql
-- audit:skip
BEGIN;
CREATE TABLE sandbox.silme_test (id INT, txt TEXT);
INSERT INTO sandbox.silme_test VALUES (1, 'A'), (2, 'B'), (3, 'C');

DELETE FROM sandbox.silme_test WHERE id = 1; -- 1-ci sətir silindi (DML)
TRUNCATE TABLE sandbox.silme_test;           -- Cədvəl tam boşaldı (DDL)
DROP TABLE sandbox.silme_test;               -- Cədvəl yoxa çıxdı (DDL)

-- Cədvəl artıq yoxdur deyə axtarsaq xəta verəcək:
SELECT * FROM sandbox.silme_test; 
ROLLBACK;
```

**Nəticə:**
```text
ERROR:  relation "sandbox.silme_test" does not exist
LINE 1: SELECT * FROM sandbox.silme_test;
                      ^
```


## 5. Real case (shopdb)
**Tapşırıq (TRUNCATE sürəti):** Təsəvvür edin ki, `sandbox` sxemində bir `temp_logs` cədvəlində milyonlarla qeyd var. Onu `DELETE` ilə silmək transaction log-u (WAL) doldurar və gec olar.
Bunu `TRUNCATE` ilə edirik. (Əgər cədvəl başqa cədvəllərlə Foreign Key əlaqəsindədirsə, və o alt cədvəlləri də boşaltmaq istəyiriksə `CASCADE` istifadə edirik).

```sql
-- audit:skip
BEGIN;
CREATE TABLE sandbox.temp_logs (log_id SERIAL PRIMARY KEY, info TEXT);
INSERT INTO sandbox.temp_logs (info) VALUES ('log1'), ('log2'), ('log3');

-- Identity (SERIAL) dəyərini də sıfırlayaraq (1-dən başlasın deyə) boşaldırıq:
TRUNCATE TABLE sandbox.temp_logs RESTART IDENTITY;

-- Yoxlayaq (yeni məlumat vuraq, ID 1-dən başlayacaq):
INSERT INTO sandbox.temp_logs (info) VALUES ('new_log');
SELECT * FROM sandbox.temp_logs;
ROLLBACK;
```

**Nəticə:**
```text
BEGIN
CREATE TABLE
INSERT 0 3
TRUNCATE TABLE
INSERT 0 1
 log_id |  info   
--------+---------
      1 | new_log
(1 row)

ROLLBACK
```


## 6. Daxildə nə baş verir (Müsahibənin təməli)
1. **DELETE (DML):** Postgres-də (MVCC arxitekturasına görə) heç nəyi diskdən həmin an silmir. Sətirin (Tuple) yuxarısındakı başlığa sadəcə "ölüdür" (`xmax` yazılır) markası vurur. Məlumat diskdə qalır və yalnız sonradan `VACUUM` prosesi ilə təmizlənir. Hər sətir üçün ayrı-ayrı WAL (Log) yazır ki, lazım olsa ROLLBACK edə bilsin. SÜRƏTİ: ÇOX YAVAŞ (O(N)).
2. **TRUNCATE (DDL):** Baza səviyyəsində tək-tək sətirləri gəzmir. Cədvəlin aid olduğu fiziki `.pg` faylının (relfilenode) əlaqəsini kəsir və əvəzinə içi bomboş, təzə, 0 baytlıq bir fayl yaradır. Köhnə faylı birbaşa silir. WAL-a yalnız "fayl dəyişdi" qeydini yazır. SÜRƏTİ: İNANILMAZ SÜRƏTLİ (O(1)).

## 7. Variantlar cədvəli

| Xüsusiyyət | `DELETE` | `TRUNCATE` | `DROP` |
|------------|----------|------------|--------|
| **Kategoriya** | DML | DDL | DDL |
| **WHERE şərti qəbul edirmi?** | Bəli | Xeyr (Hamısını silir) | Xeyr |
| **Diskdən yeri həmin an boşaldırmı?** | Xeyr (VACUUM lazımdır) | Bəli (Faylı yeniləyir) | Bəli (Faylı silir) |
| **Postgres-də ROLLBACK olunurmu?** | Bəli | Bəli (Fayl MVCC-si hesabına) | Bəli |
| **Trigger işə salırmı?** | Bəli (`ON DELETE`) | Bəli (`ON TRUNCATE`) | Xeyr |

## 8. Tez-tez edilən səhvlər
Səhv 1: `DELETE` edib diskdə yerin boşalmadığını (DF komandası ilə) görüb təəccüblənmək. Postgres `DELETE`-dən dərhal sonra yer boşaltmır.
Səhv 2: `CASCADE` ehtiyatsızlığı.

```sql
-- audit:skip
BEGIN;
CREATE TABLE sandbox.ana (id INT PRIMARY KEY);
CREATE TABLE sandbox.bala (id INT, ana_id INT REFERENCES sandbox.ana(id));
-- Ana cədvəli TRUNCATE etməyə çalışaq:
TRUNCATE TABLE sandbox.ana;
ROLLBACK;
```

**Nəticə:**
```text
ERROR:  cannot truncate a table referenced in a foreign key constraint
DETAIL:  Table "bala" references "ana".
HINT:  Truncate table "bala" at the same time, or use TRUNCATE ... CASCADE.
```


**İzah:** Əgər Ana cədvələ başqa cədvəllər istinad edirsə, Postgres `TRUNCATE`-ə icazə vermir. Bunu etmək üçün ya alt cədvəldəki sətirləri əvvəlcə silməli, ya da `TRUNCATE TABLE sandbox.ana CASCADE;` yazaraq Ana və Bala cədvəllərin İKİSİNİ DƏ tamamilə boşaltmalısınız. (Diqqətli olun, bütün baza boşala bilər!).

## 9. Performans qeydləri
Müntəzəm olaraq böyük həcmdə məlumat daxil edilib (INSERT) silinən (DELETE) cədvəllərdə cədvəl "şişir" (Table Bloat). Əgər cədvəlin 80%-ni siləcəksinizsə, `DELETE` yerinə, qalan 20%-i başqa müvəqqəti cədvələ `INSERT ... SELECT` edib, əsas cədvəli `TRUNCATE` edib, 20%-i geri qaytarmaq minlərlə dəfə daha sürətli (və disksiz) başa gəlir.

## 10. Müsahibə sualları
<details>
<summary>Sual: TRUNCATE niyə DELETE-dən sürətlidir?</summary>
Cavab: Çünki <code>DELETE</code> DML əməliyyatıdır, cədvəli sətir-sətir oxuyur, hər sətiri 'ölü' kimi işarələyir və hər biri üçün transaction log (WAL) yazır. <code>TRUNCATE</code> isə DDL əməliyyatıdır, sətirləri oxumur, sadəcə cədvəlin saxlandığı fiziki məlumat faylını (relfilenode) yenisi (boş fayl) ilə əvəz edir, buna görə saniyənin mində biri qədər çəkir.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1: `temp_table` adlı cədvəli içindəki məlumatlarla birlikdə və əlaqəli olduğu obyektlərlə birlikdə silin (qalıcı olaraq).</summary>
Həll: 
```sql
-- audit:skip
DROP TABLE temp_table CASCADE;
```
</details>

⬅️ [Əvvəlki: ALTER TABLE](10-alter-table.md) | 🏠 [Ana səhifə](README.md) | [Növbəti: Sxem (Schema) və Search Path](12-schema-ve-search-path.md) ➡️
