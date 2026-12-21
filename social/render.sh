#!/bin/bash
# Pictures for social media posts: each page here -> a JPG of the same name, with Chrome (macOS).
#   social/render.sh                          all pages
#   social/render.sh reservation-fees-fi      one page
# The picture is 1080 px wide (2160 px at 2x). Its height is set below per page: if the bottom is cut off,
# or there is empty space under the card after an edit, change the number and run again.
set -euo pipefail
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

height() {
  case "$1" in
    reservation-fees-en) echo 1642 ;;
    reservation-fees-fi) echo 1664 ;;
    reservation-fees-sv) echo 1664 ;;
    ticket-prices-en) echo 1340 ;;
    ticket-prices-fi) echo 1366 ;;
    *) echo 2000 ;;
  esac
}

pages=("$@")
[ ${#pages[@]} -eq 0 ] && pages=($(ls *.html | sed 's/\.html$//'))
for p in "${pages[@]}"; do
  tmp="$(mktemp -t "$p").png"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --window-size=1080,"$(height "$p")" --screenshot="$tmp" "file://$PWD/$p.html" >/dev/null 2>&1
  sips -s format jpeg -s formatOptions 90 "$tmp" --out "$p.jpg" >/dev/null
  rm -f "$tmp"
  echo "$p.jpg"
done
