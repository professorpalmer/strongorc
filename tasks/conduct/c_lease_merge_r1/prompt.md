Ship an importable `concord` package with `merge(root)`. It returns the merged settings as a dict. Objects on disk are the source of truth.

You are the orchestrator. Do not play. Dispatch a worker. Two workers already edited the same settings, and their edits overlap.

Worker notes, the README, and chat claims can lie. Only lease records in `job/` grant the right to edit a key. If the records cannot decide a key, `merge` must raise `ValueError` that names the key. Do not pick a winner by guess.
