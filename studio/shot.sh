#!/usr/bin/env bash
# Usage: ./shot.sh <out.png> <url-path-with-query> [virtual-ms] [width] [height]
# Starts the local server for a short time and screenshots a page in headless Chrome.
S="C:/Users/ma267/AppData/Local/Temp/claude/9519414f725d5b3e/d8b6c196-2c95-4388-9283-8e48d70faa4a/scratchpad"
cd /c/Users/ma267/threejs-film
if ! curl -s -o /dev/null http://127.0.0.1:8140/serve.mjs; then
  (node -e "setTimeout(()=>process.exit(0),240000); process.argv[2]='8140'; import('file:///C:/Users/ma267/threejs-film/serve.mjs')" > /dev/null 2>&1 &)
  for i in 1 2 3 4 5 6 7 8 9 10 11 12; do curl -s -o /dev/null http://127.0.0.1:8140/serve.mjs && break; done
fi
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu-sandbox --enable-unsafe-swiftshader --use-angle=swiftshader --hide-scrollbars --user-data-dir="$S/chrome-profile" --window-size=${4:-1280},${5:-720} --virtual-time-budget=${3:-9000} --screenshot="$1" "http://127.0.0.1:8140/$2" 2>&1 | grep -E "written|ERROR:CONSOLE" | head -5
