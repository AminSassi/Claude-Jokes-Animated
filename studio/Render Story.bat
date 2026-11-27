@echo off
cd /d "%~dp0"
set FFMPEG=C:\Users\ma267\tools\ffmpeg\bin\ffmpeg.exe
set /p STORY=Story folder name (e.g. new-hires): 
node render.mjs %STORY% --gpu --w 1080 --h 1920
pause
