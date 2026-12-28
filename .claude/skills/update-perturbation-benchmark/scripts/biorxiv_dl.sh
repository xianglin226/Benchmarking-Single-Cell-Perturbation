#!/bin/bash
cd "$1"; shift
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
while [ $# -ge 2 ]; do
  n=$1; d=$2; shift 2
  for try in 1 2 3 4 5 6; do
    sleep 110
    code=$(curl -sL -A "$UA" --max-time 400 -o "$n.pdf" -w "%{http_code}" "https://www.biorxiv.org/content/$d.full.pdf")
    if [ "$code" = 200 ] && file -b "$n.pdf" | grep -q PDF; then echo "$n ok $(wc -c < $n.pdf)"; break; fi
    echo "$n try$try http=$code"
  done
done
echo DONE
