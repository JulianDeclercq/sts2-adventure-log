#!/bin/sh
# Run a PowerShell command line in the interactive desktop session; prints its output.
SPW="$(cygpath -w "$(dirname "$0")")"; OUT="$SPW\desk-out.txt"; DONE="$(dirname "$0")/desk-done"
rm -f "$(dirname "$0")/desk-out.txt" "$DONE"
printf '%s\n' "$1" > "$(dirname "$0")/desk-cmd.ps1"
printf 'try { & "%s\desk-cmd.ps1" *>&1 | Out-File -Encoding utf8 "%s" } finally { New-Item "%s\desk-done" | Out-Null }\n' "$SPW" "$OUT" "$SPW" > "$(dirname "$0")/desk-wrap.ps1"
schtasks //create //tn ClaudeDesk //tr "powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File \"$SPW\desk-wrap.ps1\"" //sc once //st 23:59 //it //f >/dev/null
schtasks //run //tn ClaudeDesk >/dev/null
for i in $(seq 1 60); do [ -e "$DONE" ] && break; sleep 1; done
schtasks //delete //tn ClaudeDesk //f >/dev/null
cat "$(dirname "$0")/desk-out.txt"
