# Mövzu Fayllarının Format Standartı

Bu repozitoriyadakı hər bir texniki mövzu faylı (Faza 1-11 daxilində) eyni strukturda və standartda yazılmalıdır. Məqsəd oxunaqlılığı, auditi və davamlılığı təmin etməkdir.

> **RƏSMİ İSTİSNA:** `00-qurasdirma/` qovluğunun faylları bu standarta tabe deyil. Onlar sərbəst strukturla yazılmış quraşdırma və arayış sənədləridir.

Hər bir mövzu faylı aşağıdakı 11 məcburi bölmədən ibarət olmalıdır. Başlıqlar hərfi-hərfinə azərbaycan hərfləri ilə yazılmalıdır:

## Şablon (Kopyalayıb istifadə etmək üçün)

```markdown
> **Ön şərt:** [mövzu adı](README.md)

## 1. Qısa tərif
2-3 cümlə. Nədir.

## 2. Niyə lazımdır
Hansı real problemi həll edir. Olmasa nə olardı.

## 3. Tam sintaksis
Bütün opsiyalarla. Hər opsiyanın altında bir sətir izah.

## 4. Minimal misal
Ən sadə hal. SQL + real nəticə cədvəli.
```sql
-- audit:skip
SELECT * FROM table;
```

## 5. Real case (shopdb)
2-3 həyati ssenari. Hər biri: "Tapşırıq: ..." → SQL → nəticə → izah.

## 6. Daxildə nə baş verir
İcra sırası, query planner nə edir, EXPLAIN çıxışı (uyğun olduqda).

## 7. Variantlar cədvəli
| Opsiya | Nə edir | Nə vaxt işlədilir |
|--------|---------|-------------------|

## 8. Tez-tez edilən səhvlər
Səhv kod → PostgreSQL-in REAL xəta mesajı → düzgün kod.
```sql
-- audit:skip
SELECT yanlıs_kod;
```

## 9. Performans qeydləri
Index təsiri, nə vaxt yavaşlayır, hansı data həcmində problem çıxır.

## 10. Müsahibə sualları
<details>
<summary>Sual 1?</summary>
Cavab burada.
</details>

## 11. Tapşırıqlar
<details>
<summary>Tapşırıq 1</summary>
Həll burada.
</details>

⬅️ Əvvəlki | 🏠 Ana səhifə | Növbəti ➡️
```
