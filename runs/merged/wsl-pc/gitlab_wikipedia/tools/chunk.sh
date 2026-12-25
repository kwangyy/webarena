#!/bin/bash
# chunk.sh start : start one chunk of the driver in the background (no-op if a driver is already running)
# chunk.sh wait  : block up to 9 minutes; print RUNNING, or FINISHED exit=<code> with the chunk's log lines
H=/home/femi/sa_driver_wiki
case "$1" in
  start)
    if pgrep -f "$H/driver.py" >/dev/null; then echo "ALREADY RUNNING"; exit 0; fi
    rm -f $H/chunk_exit
    setsid nohup bash -c "python3 $H/driver.py > $H/chunk_last.log 2>&1; echo \$? > $H/chunk_exit" < /dev/null > /dev/null 2>&1 &
    sleep 5; echo STARTED; head -3 $H/chunk_last.log ;;
  wait)
    for i in $(seq 1 54); do pgrep -f "$H/driver.py" >/dev/null || break; sleep 10; done
    if pgrep -f "$H/driver.py" >/dev/null; then echo "RUNNING"; tail -2 $H/driver.log; exit 0; fi
    sleep 2; echo "FINISHED exit=$(cat $H/chunk_exit 2>/dev/null || echo unknown)"; cat $H/chunk_last.log ;;
  *) echo "usage: chunk.sh start|wait"; exit 2 ;;
esac
