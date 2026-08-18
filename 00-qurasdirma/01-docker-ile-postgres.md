# Docker ilə PostgreSQL Qurulması

Bu sənəd sizə tam təcrid olunmuş və təkrarlana bilən PostgreSQL mühitini Docker vasitəsilə necə quracağınızı göstərir.

## 1. Docker Desktop-un Windows-da Qurulması
1. [Docker Desktop rəsmi saytından](https://www.docker.com/products/docker-desktop/) Windows üçün versiyanı yükləyin.
2. Quraşdırma (Install) prosesini tamamlayın və kompüteri yenidən başladın.
3. WSL 2 (Windows Subsystem for Linux) backend-inin aktiv olmasına əmin olun (Docker ayarlarında).

## 2. PostgreSQL Konteynerini Qaldırmaq
Layihənin `docker` qovluğunda lazımi mühit faylını (`.env`) yaratdıqdan sonra aşağıdakı əmri çalışdırın:
```bash
docker compose up -d
```
`-d` bayrağı prosesin arxa planda (detached mode) çalışmasını təmin edir.

Gözlənilən çıxış:
```text
[+] Running 3/3
 ✔ Network docker_default            Created
 ✔ Volume "docker_sqledu-pgdata"     Created
 ✔ Container sqledu-pg16             Started
```

## 3. Konteynerin Sağlamlığını Yoxlamaq
```bash
docker compose ps
```
Əgər `STATUS` sütununda `Up X seconds (healthy)` yazısını görürsünüzsə, hər şey mükəmməldir.

## 4. Tez-tez Rast Gəlinən 5 Xəta və HƏLLİ

1. **Port 5433 məşğuldur**
   *Xəta:* `Bind for 0.0.0.0:5433 failed: port is already allocated`
   *Həll:* `.env` faylında `PG_PORT` dəyərini `5434` və ya başqa boş porta dəyişin.

2. **Init skriptləri işləmir**
   *Səbəb:* PostgreSQL yalnız ilk dəfə məlumat qovluğu BOŞ olduqda init skriptlərini (schema və seed) çalışdırır.
   *Həll:* Köhnə volume-u silib sıfırdan qaldırın (bax 5-ci bənd).

3. **CRLF səbəbindən skript sınır**
   *Xəta:* `\r: command not found` və ya qəribə xətalar.
   *Həll:* Windows-da git pull edərkən fayllar CRLF sonluğu ilə alına bilər. Linux konteynerləri yalnız LF anlayır. `.gitattributes` faylı bunu avtomatik həll etməlidir. Notepad++ və ya VS Code vasitəsilə `01-schema.sql` faylının LF olduğuna əmin olun.

4. **Password authentication failed**
   *Xəta:* Qoşulma zamanı şifrə xətası verir.
   *Həll:* Köhnə volume qalıb və o, əvvəlki başqa şifrə ilə yaranıb. Volume-u silin.

5. **Köhnə volume köhnə sxem saxlayır**
   Siz yeni cədvəl əlavə etdiniz, amma görünmür. Səbəb yenə yuxarıdakıdır.

## 5. Sıfırdan Qurmaq (Tam Təmizləmə)
Hər hansı ciddi struktur xətası və ya xarab data halında bazanı "zavod ayarlarına" qaytarmaq üçün:
```bash
docker compose down -v && docker compose up -d
```
> [!WARNING]
> `-v` bayrağı verilənlər bazasındakı **bütün datanı SİLİR**. Yalnız test və Faza 0 məqsədli mühitlərdə istifadə edin!
