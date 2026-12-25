NO SUBAGENT. Since 2026-12-24 the main session runs each chunk itself. If you are a subagent and were given this file, do nothing and reply "stopped: no subagent may run chunks".
Reason: on 2026-12-24 at 14:14:07 UTC the subagent that ran a chunk called archive_session on the main session, and its machine was lost.
The main session, per chunk:
1. `bash /root/gl_os_driver/chunk.sh start`, then `bash /root/gl_os_driver/chunk.sh wait` until it prints FINISHED.
2. Write a note of at most 15 lines in /root/gl_os_driver/notes/<UTC time>.md, then run `python3 /root/gl_os_driver/publish.py`.
Never call session tools (archive_session, interrupt_session, unarchive_session, create_session).
