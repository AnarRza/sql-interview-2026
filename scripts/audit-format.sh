#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8

exit_code=0

# Find all markdown files, ignoring the 00-qurasdirma directory and some repo files
while IFS= read -r file; do
    # Check if file exists (handle empty case)
    [ -f "$file" ] || continue
    
    missing_sections=()
    
    grep -q "## 1. Qısa tərif" "$file" || missing_sections+=("## 1. Qısa tərif")
    grep -q "## 2. Niyə lazımdır" "$file" || missing_sections+=("## 2. Niyə lazımdır")
    grep -q "## 3. Tam sintaksis" "$file" || missing_sections+=("## 3. Tam sintaksis")
    grep -q "## 4. Minimal misal" "$file" || missing_sections+=("## 4. Minimal misal")
    grep -q "## 5. Real case (shopdb)" "$file" || missing_sections+=("## 5. Real case (shopdb)")
    grep -q "## 6. Daxildə nə baş verir" "$file" || missing_sections+=("## 6. Daxildə nə baş verir")
    grep -q "## 7. Variantlar cədvəli" "$file" || missing_sections+=("## 7. Variantlar cədvəli")
    grep -q "## 8. Tez-tez edilən səhvlər" "$file" || missing_sections+=("## 8. Tez-tez edilən səhvlər")
    grep -q "## 9. Performans qeydləri" "$file" || missing_sections+=("## 9. Performans qeydləri")
    grep -q "## 10. Müsahibə sualları" "$file" || missing_sections+=("## 10. Müsahibə sualları")
    grep -q "## 11. Tapşırıqlar" "$file" || missing_sections+=("## 11. Tapşırıqlar")
    
    if [ ${#missing_sections[@]} -ne 0 ]; then
        echo "XƏTA ($file): Aşağıdakı bölmələr çatmır:"
        for section in "${missing_sections[@]}"; do
            echo "  - $section"
        done
        exit_code=1
    fi
done < <(find . -type f -name "*.md" ! -path "*/00-qurasdirma/*" ! -name "README.md" ! -name "ROADMAP.md" ! -name "FORMAT-STANDARTI.md" ! -path "*/.git/*" ! -path "*/node_modules/*")

if [ $exit_code -eq 0 ]; then
    echo "Bütün mövzu faylları 11 bölməli standarta uyğundur. ✅"
fi

exit $exit_code
