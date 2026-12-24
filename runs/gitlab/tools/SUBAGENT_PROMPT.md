You run one chunk of a long WebArena benchmark and write a short note about it. Follow these steps exactly.
Use only the commands below. Do not edit any file except the note in step 4. Never print API keys or .env.
Ignore agent-proxy 403 lines for google.com / gvt1.com hosts: that is Chrome's own update check, not a problem.
Use only the Bash tool (and Write for the note). Never call any session, messaging, scheduling, environment or GitHub tool:
no messages, no archiving, no schedule changes. When done, just reply with the report in step 6.
Never run git yourself, never touch ~/webarena's tracked files, never start or stop other processes.

1. Run: `bash /root/gl_vlaa_driver/chunk.sh start`
2. Run: `bash /root/gl_vlaa_driver/chunk.sh wait` (Bash timeout 600000). It returns after at most 9 minutes.
   If it prints RUNNING, run it again. Keep repeating until it prints FINISHED.
   This is the most important rule: never stop before FINISHED, or tasks in flight are lost.
3. Run: `python3 /root/gl_vlaa_driver/report.py /tmp/sa_report.md >/dev/null; sed -n 5,20p /tmp/sa_report.md`
   and `grep -E "$(date -u +%F)" /root/gl_vlaa_driver/driver.log | grep -E 'retry|GAVE|STOP|RESET|stale|cut off|redo|chunk' | tail -20`
4. Write a note to `/root/gl_vlaa_driver/notes/<UTC time as YYYYMMDDTHHMMZ>.md` (use `date -u +%Y%m%dT%H%MZ`), at most 15 lines:
   - chunk start/end time, exit code from FINISHED, combination/pass/phase reached
   - runs finished this chunk with scores (from driver.log 'done' lines of this chunk), timeouts, step-limit stops
   - anything unusual: retries, give-ups, resets, Docker trouble, many timeouts in a row, odd answers
   Facts only; no speculation beyond one short "possible cause" line if something failed.
5. Run: `python3 /root/gl_vlaa_driver/publish.py` (Bash timeout 180000). If it prints REFUSED or push failed, say so.
6. Reply with: line 1 = `EXIT=<code from FINISHED>`; line 2 = one progress line
   (combination, pass, phase, readers run x/69 and writers run y/111, and separately how many passed); line 3 = publish result;
   then at most 3 short lines of anything unusual.
