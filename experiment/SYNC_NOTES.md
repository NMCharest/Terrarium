# OneDrive Sync Notes

This project lives inside a OneDrive-synced folder by investigator choice.
The following folders are heavy and machine-local; exclude them from sync to
avoid multi-GB uploads and file-lock churn:

- `experiment/models/` (~5.4 GB GGUF checkpoint; regenerable from the pinned
  revision + DIGESTS.sha256)
- `experiment/env/enve/` and `experiment/env/envg/` (virtualenvs; regenerable
  from `evaluation.lock` / `generation.lock`)

How: OneDrive tray icon -> Settings -> Sync and backup -> Advanced settings ->
"Choose folders", and untick these folders; or mark them "Free up space" after
initial sync if folder-level exclusion is not available for this account type.

Everything needed to reproduce these folders (lockfiles, model revision,
digests) IS synced.
