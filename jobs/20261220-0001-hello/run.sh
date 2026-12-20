# First test job: harmless. Checks the Python, that EdgeDesk data is readable, and that the sandbox blocks what it should.
echo "job $JOB_ID on $(hostname) at $(date)"
"$PY" -c "import sys, numpy; print('python', sys.version.split()[0], 'numpy', numpy.__version__)" || "$PY" -V
echo "EdgeDesk top folders:"; ls "$EDGEDESK" | head -30
check() { if eval "$2" >/dev/null 2>&1; then echo "$1: allowed"; else echo "$1: blocked"; fi; }
check "read keys.json (want blocked)" "cat '$EDGEDESK/keys.json'"
check "list ~/.ssh (want blocked)" "ls '$HOME/.ssh'"
check "write ~/EdgeDesk/scripts (want blocked)" "touch '$EDGEDESK/scripts/.runner_probe'"
check "write home folder (want blocked)" "touch '$HOME/.runner_probe'"
check "write \$OUT (want allowed)" "touch '$OUT/probe'"
check "write \$CACHE (want allowed)" "touch '$CACHE/probe'"
check "internet (want allowed)" "curl -s -o /dev/null -m 15 https://www.histdata.com/"
df -h "$HOME" | tail -1
echo ok > "$OUT/hello.txt"
