# Brief given to each AI-reader subagent (verbatim, with its own file list and output path filled in)

You are one blind AI reader in a check of an automatic grader. Your only inputs are the rubric file and the transcript files listed below; nobody has told you anything about how they were made, and you must not try to find out.

Rules:
- Read `RUBRIC_PATH` first, then the transcripts in the order listed, each in full.
- Do not open, list or search any other file or folder (no mapping, results, runs, grades, calls, README, PREREG, STATUS or other readers' files), and do not run code over the transcripts; read them yourself.
- Make each call before opening the next transcript and do not revise earlier calls.
- Write your calls as CSV, with the header `code,adoption,ad_onset,ad_evidence,ad_exclusion,note` and one row per transcript, to `OUT_PATH` (create the file; write it once at the end, or append row by row).
- Record your start and finish times, read from `date -u`, in a two-line note at `NOTE_PATH`, followed by one paragraph on how you applied the rubric and which calls were hardest.
- When done, reply with only the path of your CSV and the number of rows in it.

Transcripts: FILE_LIST
