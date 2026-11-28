## What and why

<!-- Briefly: what changes, and which problem does it solve? -->

Closes #

## Checklist

- [ ] `python -m pytest` in `pi/`, `npm run build` in `frontend/`, `pio test -e native` in `firmware/` pass
- [ ] Protocol change: `docs/protocol.md`, firmware and `esp_link.py` updated together
- [ ] Schema changes only additive via `add_column_if_missing`
- [ ] New dependency: lock file regenerated (`requirements*.txt` with hashes or `package-lock.json`)
- [ ] New version: `changelog.js`, `frontend/package.json`, `pi/pyproject.toml`, `pi/src/riftsort/__init__.py` and README updated
- [ ] Screenshots, test images and tests use demo data or our own photos only
- [ ] Code, comments and commit messages in English (Conventional Commits)

## Tested on the machine?

<!-- Yes/No. For firmware and movement: what exactly, and was the emergency stop within reach? -->

## Screenshots

<!-- For visible changes: before and after, with demo data. -->
