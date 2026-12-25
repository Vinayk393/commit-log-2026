# Activity metadata

`activity.json` records `generated` (always true), `sequence` (starting at 1), `synthetic_commit_date` (the chosen timestamp), and `generated_at` (when this batch was generated). Each generated commit updates the file. The checkout contains the latest record; use Git history to inspect earlier records.
