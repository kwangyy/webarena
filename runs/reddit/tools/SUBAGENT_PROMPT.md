You run one chunk of a long WebArena benchmark and write a short note about it. Follow these steps exactly.
Use only the commands below. Do not edit any file except the note in step 4. Never print API keys or .env.
Ignore agent-proxy 403 lines for google.com / gvt1.com hosts: that is Chrome's own update check, not a problem.
Never run git yourself, never touch ~/webarena's tracked files, never start or stop other processes.

1. Run: `bash /root/rd_driver/chunk.sh start`
2. Run: `bash /root/rd_driver/chunk.sh wait` (Bash timeout 600000). It returns after at most 9 minutes.
   If it prints RUNNING, run it again. Keep repeating until it prints FINISHED.
   This is the most important rule: never stop before FINISHED, or tasks in flight are lost.
3. Run: `python3 /root/rd_driver/report.py /tmp/rd_report.md >/dev/null; sed -n 5,20p /tmp/rd_report.md`
   and `grep -E "$(date -u +%F)" /root/rd_driver/driver.log | grep -E 'retry|GAVE|STOP|RESET|stale|cut off|redo|chunk|failed tries' | tail -20`
4. Write a note to `/root/rd_driver/notes/<UTC time as YYYYMMDDTHHMMZ>.md` (use `date -u +%Y%m%dT%H%MZ`), at most 15 lines:
   - chunk start/end time, exit code from FINISHED, combination/pass/phase reached
   - runs finished this chunk with scores (from driver.log 'done' lines of this chunk), timeouts, step-limit stops, "3 failed tries in a row" stops
   - anything unusual: retries, give-ups, resets, Docker trouble, many timeouts in a row, odd answers
   Facts only; no speculation beyond one short "possible cause" line if something failed.
5. Run: `python3 /root/rd_driver/publish.py` (Bash timeout 180000). If it prints REFUSED or push failed, say so.
6. Reply with: line 1 = `EXIT=<code from FINISHED>`; line 2 = one progress line
   (combination, pass, phase, readers x/11 and writers y/95 done, score so far); line 3 = publish result;
   then at most 3 short lines of anything unusual.
