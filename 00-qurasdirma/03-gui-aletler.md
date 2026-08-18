# GUI Alətlər

PostgreSQL verilənlər bazası ilə həm komanda sətri (`psql`), həm də qrafik interfeys (GUI) vasitəsilə işləmək mümkündür. Müxtəlif vəziyyətlərdə hər birinin öz üstünlüyü var.

## 1. DBeaver
DBeaver ən məşhur, pulsuz və universal SQL müştərilərindən biridir.

**Qoşulma qaydası:**
1. DBeaver-i açın və yeni bağlantı (New Connection) yaradın.
2. Siyahıdan **PostgreSQL** seçin.
3. Parametrləri doldurun:
   - **Host:** `localhost`
   - **Port:** `5433` (və ya `.env`-də nə qoymusunuzsa)
   - **Database:** `shopdb`
   - **Username:** `sqledu`
   - **Password:** `sqledu_pass_2026`
4. "Test Connection" basaraq uğurlu olduğuna əmin olun.

## 2. pgAdmin 4
pgAdmin PostgreSQL üçün rəsmi və çox əhatəli veb/desktop interfeysidir. Xüsusilə server monitorinqi, istifadəçi idarəetməsi və vizual query planning üçün mükəmməldir. Qoşulma parametrləri DBeaver ilə eynidir.

## 3. VS Code / Antigravity üçün SQLTools
Əgər redaktordan çıxmadan bazaya bağlanmaq istəyirsinizsə:
1. VS Code-da **SQLTools** extension-unu quraşdırın.
2. **SQLTools PostgreSQL/Cockroach Driver** əlavəsini də quraşdırın.
3. Sol paneldəki SQLTools ikonuna tıklayıb yeni bağlantı yaradın və eyni parametrləri (`localhost:5433`, `shopdb`) daxil edin.

## Nə vaxt GUI, nə vaxt `psql` işlətməli?

| Alət | Üstünlüyü | Nə vaxt istifadə etməli? |
|---|---|---|
| **psql (CLI)** | Çox sürətlidir, server resursu yemir, skriptləri kütləvi icra etmək üçün idealdır. Serverlərdə həmişə mövcuddur. | Müsahibədə canlı sual veriləndə, sürətli cədvəl yoxlamalarında, SSH üzərindən uzaq serverə qoşulduqda, bash skriptləri ilə avtomatlaşdırmada. |
| **GUI (DBeaver/pgAdmin)** | Çoxlu sütunu olan nəticələri vizual oxumaq, data export/import, ER diaqramlarına baxmaq asandır. | Mürəkkəb analitik sorğular yazarkən, geniş hesabatlar hazırlayarkən, vizual təhlil lazım olduqda. |
