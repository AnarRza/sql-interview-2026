#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8

exit_code=0

# Sınıq linkləri tapmaq
while IFS= read -r file; do
    [ -f "$file" ] || continue
    
    dir=$(dirname "$file")
    
    # Extract markdown links [text](url)
    while read -r link_match; do
        [ -z "$link_match" ] && continue
        url=$(echo "$link_match" | sed -n 's/.*(\(.*\)).*/\1/p')
        
        # Xarici linkləri atla
        if [[ "$url" == http* ]] || [[ "$url" == \#* ]] || [[ "$url" == mailto* ]]; then
            continue
        fi
        
        # Faylın yerini tap
        target_path="$dir/$url"
        
        # Qovluq ola bilər, .md əlavə edilməmiş ola bilər (lakin adətən tam verilir)
        if [ ! -e "$target_path" ]; then
            echo "XƏTA: Sınıq link tapıldı!"
            echo "Fayl: $file"
            echo "Link: $url"
            echo "Axtarılan yer: $target_path"
            echo "-----------------------------------"
            exit_code=1
        fi
    done < <(grep -oP '\[[^\]]+\]\([^)]+\)' "$file" || true)
done < <(find . -type f -name "*.md" ! -path "*/.git/*" ! -path "*/node_modules/*")

if [ $exit_code -eq 0 ]; then
    echo "Bütün daxili linklər işləkdir. ✅"
fi

exit $exit_code
