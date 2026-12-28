Extract this folder into a temporary location beside the project or inside the project as Mosaic-reconciliation. From the project root, run
python Mosaic-reconciliation/reconcile.py evidence/mosaic

Use Python 3.10+ with no external dependencies. Adjust the script path if it is elsewhere. Compare the original evidence/mosaic folder, not mosaic_v2. No product code is imported or executed. The path is read only. The script prints to the terminal. Exit 0 means the inventoried parsed JSON and JSONL contents match, with any byte-only formatting changes separately counted. Exit 1 means investigate differences. Files are compared to the prior upload, not to a release standard. The tool cannot prove a session occurred or that a security property holds. A changed comparison.json may simply reflect an intentional re-run. Treat all-arm completions as operational counts, not privacy successes.

NEXT-PROMPT.md is the copyable instruction for Antigravity. original-counts.txt records the check on the earlier upload. baseline.json contains file names and digests, not the underlying ticket records.
