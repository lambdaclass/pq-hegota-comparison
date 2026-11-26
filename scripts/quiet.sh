#!/bin/sh
# Helpers that keep a timing run honest on a machine other jobs may start on.
#
#   . scripts/quiet.sh
#   foreign_list          prints the command line of every process that is not this experiment's
#                         and uses more than half a core right now
#   foreign_busy          prints how many there are
#   wait_quiet            blocks until there has been none for three checks in a row
#   quiet_run <log> cmd…  waits for quiet, runs the command while sampling foreign_list every
#                         five seconds, and returns 0 only if no sample saw a foreign process;
#                         appends one line to <log> either way, naming what it saw
#
# A process counts as this experiment's when its command line matches $PQX_OWN (default: the
# benchmark binaries, cargo and rustc). Kernel threads do not count, and neither does a process
# younger than three seconds: a tool that has just started shows a CPU share of 100%, the
# sampler's own `ps` among them.
PQX_OWN=${PQX_OWN:-'aggbench|pqx|cargo|rustc|lifecycle'}

foreign_list() {
  if ps -eo pcpu,etimes,args > /dev/null 2>&1; then
    ps -eo pcpu,etimes,args | awk -v own="$PQX_OWN" '
      NR > 1 && $1 + 0 > 50 && $2 + 0 >= 3 {
        line = $0; sub(/^ *[0-9.]+ +[0-9]+ +/, "", line)
        if (line !~ own && line !~ /^\[/) print line
      }'
  else
    # No elapsed-seconds column (macOS): leave the sampler's own tools out by name.
    ps -eo pcpu,args | awk -v own="$PQX_OWN" '
      NR > 1 && $1 + 0 > 50 {
        line = $0; sub(/^ *[0-9.]+ +/, "", line)
        if (line !~ own && line !~ /^(ps|awk|sort|sleep|sh|cut|tail) /) print line
      }'
  fi
}

foreign_busy() {
  foreign_list | wc -l | tr -d ' '
}

wait_quiet() {
  quiet=0
  while [ "$quiet" -lt 3 ]; do
    if [ "$(foreign_busy)" -eq 0 ]; then quiet=$((quiet + 1)); else quiet=0; fi
    sleep 10
  done
}

quiet_run() {
  log=$1
  shift
  wait_quiet
  samples=$(mktemp)
  ( while :; do foreign_list >> "$samples"; sleep 5; done ) &
  sampler=$!
  "$@"
  status=$?
  kill "$sampler" 2>/dev/null
  wait "$sampler" 2>/dev/null
  seen=$(cut -c1-60 "$samples" | sort -u | tr '\n' ';')
  rm -f "$samples"
  load=$(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null || uptime | sed 's/.*load averages*: //')
  if [ -z "$seen" ] && [ "$status" -eq 0 ]; then
    echo "$(date -u +%FT%TZ) clean exit=$status load=[$load] $*" >> "$log"
    return 0
  fi
  echo "$(date -u +%FT%TZ) DISCARDED exit=$status foreign=[$seen] load=[$load] $*" >> "$log"
  return 1
}
