# bash encode.sh FRAMEDIR MIX.wav CAPTIONS.ass OUTPUT_NAME   One full file, no phone copy (owner). Run where the .ass is (the filter dislikes drive letters).
ffmpeg -y -v error -framerate 30 -i "$1/%04d.jpg" -i "$2" -vf "ass=$3" -c:v h264_nvenc -preset p6 -rc vbr -cq 17 -b:v 0 -pix_fmt yuv420p -c:a aac -b:a 320k -shortest -movflags +faststart "$4.mp4"
