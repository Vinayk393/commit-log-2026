# Usage

Run from a directory containing `generate_commits.py`:

```sh
python3 generate_commits.py ./new-activity-repo --count 1001
```

The destination must be empty. The script prints a final commit count and head SHA. Generation creates a local repository only; it does not publish it.
