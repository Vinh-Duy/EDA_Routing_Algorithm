# Phase E — Process Control Report

The runner uses `start_new_session=True`, external monotonic timeout, SIGTERM escalation, 0.5-second grace, SIGKILL escalation, and bounded process waiting. On macOS this creates a subprocess session/process group suitable for descendant cleanup when descendants remain in that group.

Cooperative router runtime limits and external watchdog timeout are separate fields. A timeout can preserve the last validated output only if independently finalizable; otherwise it is classified TIMEOUT.

No strict hard-real-time guarantee is claimed.
