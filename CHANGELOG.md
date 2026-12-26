# Changelog

## 1.1.0

- Add the stylesheet of the plugin page sites (`site/plugin-docs.css`) and `tools/sync_site.py`, which copies it into the plugin repositories with a lock file of its own.

## 1.0.1

- Allow 15 minutes for each Zenodo file upload instead of 60 seconds; a 45 MB source archive timed out.
- Remove the archive of another version left in an unpublished draft (`app_1.1.0.zip` when uploading `app_1.2.0.zip`), so it is not published with this one. Unrelated files stay.

## 1.0.0

- Establish versioned canonical Zenodo, plugin release and materialization tools with pinned consumer provenance.
- Move common engine tests into one lightweight CI job instead of repeating them in consumers.
- Preserve Zenodo native metadata, DOI, checksums, existing record IDs and same-family unassigned-draft recovery.
- Separate repository configuration from common code; keep native/platform-specific release build steps local.
