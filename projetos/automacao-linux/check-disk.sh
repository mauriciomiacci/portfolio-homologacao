#!/usr/bin/env bash
set -u
threshold=85
usage=$(df -P / | awk 'NR==2 {gsub(/%/,"",$5); print $5}')
if [[ ! $usage =~ ^[0-9]+$ ]]; then
  echo 'UNKNOWN: disk usage'; exit 3
fi
if (( usage >= threshold )); then
  echo "WARNING: disk ${usage}%"; exit 1
fi
echo "OK: disk ${usage}%"
