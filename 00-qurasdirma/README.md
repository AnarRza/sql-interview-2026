# Quraşdırma və Alətlər

Bu qovluqda PostgreSQL mühitinin təmiz şəkildə quraşdırılması və istifadə olunacaq alətlər haqqında baza sənədlər toplanmışdır.

## Mövzular:
- [Docker ilə PostgreSQL Qurulması](01-docker-ile-postgres.md)
- [Psql Əmrləri və Komanda Sətri](02-psql-emrleri.md)
- [GUI Alətlər (DBeaver, pgAdmin 4, VS Code)](03-gui-aletler.md)

> **C.UTF-8 Locale və Collation Haqqında**  
> Verilənlər bazamız, uyğunsuzluqların qarşısını almaq üçün OS-dən asılı olmayan `C.UTF-8` formatında yaradılır. Azərbaycan dilindəki xüsusi hərfləri (ə, ö, ğ, ç, ş, ü, ı) düzgün sıralamaq üçün adi `ORDER BY` yetərli olmaya bilər.  
> Belə olan halda `ICU` (International Components for Unicode) collation istifadə olunmalıdır. Məsələn:
> ```sql
> SELECT full_name FROM customers ORDER BY full_name COLLATE "az-AZ-x-icu";
> ```
