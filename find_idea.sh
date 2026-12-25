#!/data/data/com.termux/files/usr/bin/bash
spiska=( ~/storage/shared/Download ~/storage/shared/Documents
         ~/storage/shared/Notes ~/storage/shared/Android/media
         ~/notes ~/ideas ~/vdK-codec )
echo '=== tekstovye faily za poslednie 30 dnej ==='
for d in "${spiska[@]}"; do
    [ -d "$d" ] || continue
    find "$d" -maxdepth 3 -type f \
        \( -name '*.txt' -o -name '*.md' -o -name '*.note' \) \
        -mtime -30 -printf '%TY-%Tm-%Td %p\n' 2>/dev/null
done | sort -r
echo
echo '=== faily s slovami idea/ideya/kodek/idei (po soderzhaniyu) ==='
grep -ril -E 'идея|идеи|идею|kodek|kvqv|идея такова' \
    ~/notes ~/ideas ~/storage/shared/Download \
    ~/storage/shared/Documents 2>/dev/null | head -20
