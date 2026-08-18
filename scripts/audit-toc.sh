#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8

exit_code=0

# Extract .md files mentioned in ROADMAP.md and README.md
mentioned_files=$(mktemp)
grep -oE '[a-zA-Z0-9_-]+\.md' ROADMAP.md README.md | sort | uniq > "$mentioned_files" || true

# Find actual .md files on disk (excluding README.md, ROADMAP.md, FORMAT-STANDARTI.md, .github, node_modules)
actual_files=$(mktemp)
find . -type f -name "*.md" ! -path "*/.git/*" ! -path "*/node_modules/*" ! -name "README.md" ! -name "ROADMAP.md" ! -name "FORMAT-STANDARTI.md" -exec basename {} \; | sort | uniq > "$actual_files"

# Compare: Mentioned but not on disk
echo "Yoxlanılır: Sənəddə var, amma diskdə yoxdur..."
while IFS= read -r file; do
    if ! grep -q "^${file}$" "$actual_files"; then
        echo "XƏTA: '$file' sənəddə qeyd edilib, amma diskdə tapılmadı."
        exit_code=1
    fi
done < "$mentioned_files"

# Compare: On disk but not mentioned
echo "Yoxlanılır: Diskdə var, amma sənəddə (ROADMAP/README) yoxdur..."
while IFS= read -r file; do
    if ! grep -q "^${file}$" "$mentioned_files"; then
        echo "XƏBƏRDARLIQ: '$file' diskdə var, amma sənəddə qeyd edilməyib."
        # Bunu xəta kimi qeyd etmirik ki, yeni fayllar əlavə edərkən problem yaratmasın, 
        # ancaq istifadəçi bilsin. Sərt tələb yoxdur, amma yoxlamaq yaxşıdır.
    fi
done < "$actual_files"

rm -f "$mentioned_files" "$actual_files"

if [ $exit_code -eq 0 ]; then
    echo "Bütün göstərilən fayllar mövcuddur. ✅"
fi

exit $exit_code
