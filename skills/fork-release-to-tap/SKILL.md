---
name: fork-release-to-tap
description: Cut a release of one of Zeb's macOS forks and publish it to his Homebrew tap. Use when he says cut/release vX.Y.Z, bump the version, publish to the tap, or install the new build via brew — for borders, sketchybar, kbpulse, spacemap, spacesrenamer, air-battery, tfm, menutitle or any other wiggly-sheets product.
---

# Release a fork to the tap

Ordered. Stop and report if a step fails.

## 1. Confirm the record

- `git status` clean, on the default branch, `git log --oneline -5`.
- The version lives in a different file per repo: `src/main.c` (borders, sketchybar), `package.json` (gluetun-webui), `VERSION` (spacemap). Find it with `grep -rn` before editing; every other product differs.
- Read `scripts/changelog` or `CHANGELOG.md` shape before editing.

## 2. Build and verify locally first

- borders: `make check && make test` (add `make asan` for renderer or memory work).
- sketchybar: `make arm64` then `make -C tests test`; `make release VERSION=x.y.z` does the changelog check, both arches, artifact verify and tests.
- kbpulse: `make test`, `make verify` after `make app`.
- spacemap: `make test` (includes the 500-line `SourceSizeTests` guard).

Never release on a red suite.

## 3. Tag and push

```sh
git tag -a vX.Y.Z -m "vX.Y.Z"
git push origin HEAD && git push origin vX.Y.Z
```

The tag is the publish trigger: `release.yml` builds arm64 + x86_64, packs with `gzip -n -c`, writes `checksums.txt`, and attaches release notes (borders and sketchybar also attach `CHANGELOG.md`).

## 4. If CI gets no macOS runner

`macos-26` sometimes never assigns a runner; the job is cancelled with zero steps.

1. Build both arches locally and verify the artifacts.
2. `gh release create vX.Y.Z <assets> --notes-file ...` by hand.
3. Cancel any queued rerun. A late run rebuilds the binaries and overwrites `checksums.txt`, which breaks the digests the tap formula already points at.

## 5. Sync the tap

```sh
cd ~/Developer/homebrew-tap
automation/sync-tap.sh --dry-run --product <name>
automation/sync-tap.sh --apply --product <name>
brew info wiggly-sheets/tap/<name>
```

Rules the tap enforces:

- Formula templates are `automation/templates/<product>.rb.tmpl`, casks are `<product>.rb`. Both classes in `.rb` files trip `brew style`; a tap `.rubocop.yml` is ignored.
- No explicit `version "x.y.z"` line; Homebrew flags it as redundant with the URL.
- `automation/sync-tap.sh` must stay `shfmt`-clean or `brew test-bot` goes red.
- `service do` needs `environment_variables PATH: std_service_path_env`.
- A product with no upstream release makes `releases/latest` 404 and kills the whole sync job. Cut the release first.

## 6. Keep the README true

Every product README follows the `create-readme` shape: centred hero with icon and tagline, badges, quick links, then `### Install with Homebrew` and `## Updating`. Check the version string in the README and the fork-provenance split before tagging, not after.

## 7. Install and report

```sh
brew reinstall wiggly-sheets/tap/<name>
<binary> --version
```

Use the fully qualified name while `felixkratz/formulae` is still tapped. Report the release URL, the tap commit, the installed version, and whether the daemon was restarted.

## Gotchas worth stating in the summary

- Homebrew upgrades change the Cellar path, so macOS drops Accessibility/Screen Recording trust. borders and sketchybar need the grant re-added after every reinstall.
- A homebrew-managed app should run through `brew services`, not a hand-written LaunchAgent. Never both.
- Per-arch assets only; no universal binary.
