# bash render.sh OUTDIR TOTAL_FRAMES ENTRY   (run in the film folder, next to drive.mjs). Ten Chrome processes, each one tenth of the film.
O=$1;N=$2;K=$(((N+9)/10));T=$(mktemp -d);mkdir -p "$O"
for i in 0 1 2 3 4 5 6 7 8 9;do a=$((i*K));b=$((a+K));[ $b -gt $N ]&&b=$N;[ $a -lt $N ]&&node drive.mjs "$O" $a-$b $3 > "$T/$i.txt" 2>&1 & done;wait
echo "$(ls "$O"|wc -l) frames (wanted $N)";grep -hE "EXC|page:|FAILED" "$T"/*.txt|head -5
