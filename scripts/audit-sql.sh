#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8

# Konteynerin isleyib-islememesini yoxla
if ! docker inspect -f '{{.State.Running}}' sqledu-pg16 &>/dev/null || [ "$(docker inspect -f '{{.State.Running}}' sqledu-pg16)" != "true" ]; then
    echo "XƏTA: sqledu-pg16 konteyneri işləmir! Əvvəlcə 'docker compose up -d' icra edin."
    exit 1
fi

exit_code=0
temp_file=$(mktemp)

total_blocks=0
exec_blocks=0
skip_blocks=0
err_blocks=0

while IFS= read -r file; do
    [ -f "$file" ] || continue
    
    in_block=0
    block_content=""
    skip_block=0
    line_num=0
    start_line=0
    
    while IFS= read -r line || [ -n "$line" ]; do
        line_num=$((line_num + 1))
        
        if [[ "$line" == '```sql'* ]]; then
            if [ $in_block -eq 0 ]; then
                in_block=1
                start_line=$line_num
                block_content=""
                skip_block=0
                total_blocks=$((total_blocks + 1))
            else
                in_block=0
            fi
            continue
        fi
        
        if [[ "$line" == '```'* ]] && [ $in_block -eq 1 ]; then
            in_block=0
            
            if [ $skip_block -eq 0 ] && [ -n "$block_content" ]; then
                exec_blocks=$((exec_blocks + 1))
                if echo "$block_content" | grep -iq "BEGIN;"; then
                    printf '%s\n' "$block_content" > "$temp_file"
                else
                    printf 'BEGIN;\n%s\nROLLBACK;\n' "$block_content" > "$temp_file"
                fi
                
                # Capture stderr for errors
                error_msg=$(docker exec -i sqledu-pg16 psql -U sqledu -d shopdb -v ON_ERROR_STOP=1 -q -f - < "$temp_file" 2>&1 >/dev/null || true)
                
                if [ -n "$error_msg" ]; then
                    echo "XƏTA: $file (sətir $start_line)"
                    echo "Mesaj: $error_msg"
                    echo "-----------------------------------"
                    exit_code=1
                    err_blocks=$((err_blocks + 1))
                fi
            elif [ $skip_block -eq 1 ]; then
                skip_blocks=$((skip_blocks + 1))
            fi
            continue
        fi
        
        if [ $in_block -eq 1 ]; then
            if [[ "$line" == *'-- audit:skip'* ]]; then
                skip_block=1
            fi
            block_content="$block_content$line"$'\n'
        fi
    done < "$file"

done < <(find . -type f -name "*.md" ! -path "*/.git/*" ! -path "*/node_modules/*")

rm -f "$temp_file"

echo "Tapılan SQL blok: $total_blocks | icra edilən: $exec_blocks | atlanan (audit:skip): $skip_blocks | xəta: $err_blocks"

if [ $exit_code -eq 0 ]; then
    echo "Bütün SQL blokları uğurla icra edildi. ✅"
fi

exit $exit_code
