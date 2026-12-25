# Verification

From the generated repository:

```sh
git rev-list --count HEAD
git status --short
git log --format="%h %aI %cI" -5
```

Immediately after generation, the count should match `--count` and status should be empty. Later documentation commits and merges increase the total. The timestamps show author and committer dates.
