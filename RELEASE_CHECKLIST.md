# Terminal Chess Release Checklist

## Pre-Release Validation

- [ ] Confirm clean working tree for release branch
- [ ] Run full tests: `python -m pytest`
- [ ] Verify CLI help output: `terminal-chess --help`
- [ ] Verify HvH flow manually
- [ ] Verify HvE flow manually with Stockfish
- [ ] Verify EvE flow manually with Stockfish
- [ ] Verify display fallbacks:
  - [ ] `--ascii`
  - [ ] `--no-color`
  - [ ] auto-detected fallback behavior in non-TTY or `NO_COLOR` environment

## Packaging Validation

- [ ] Build artifacts: `python -m pip install build && python -m build`
- [ ] Install wheel in clean venv and run `terminal-chess --help`
- [ ] Validate `pipx install .` from repo root
- [ ] Ensure README installation and usage examples still match current CLI

## Versioning and Tagging Plan

1. Update `pyproject.toml` version and `src/terminal_chess/__init__.py` version together.
2. Add a changelog entry (or release notes draft) with major changes and known limitations.
3. Commit release prep changes.
4. Create an annotated tag:

```bash
git tag -a vX.Y.Z -m "terminal-chess vX.Y.Z"
```

5. Push branch and tag:

```bash
git push origin <release-branch>
git push origin vX.Y.Z
```

6. Publish release notes in Git hosting UI, linking to key test evidence.
