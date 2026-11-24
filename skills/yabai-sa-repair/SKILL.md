---
name: yabai-sa-repair
description: Diagnose and repair a yabai scripting-addition (SA) failure on macOS. Use when yabai tiling still works but space switching, moving windows or spaces between spaces, window shadows, opacity, sticky or layer commands fail; when the error mentions "scripting-addition"; or right after a Homebrew yabai upgrade broke space switching or SA-dependent commands.
---

# yabai scripting-addition repair

Work through the steps in order. Stop at the first failure; each step explains what it proves.

## 1. Is the SA actually running?

```sh
ls -l /private/tmp/yabai-sa_$(whoami).socket
yabai -m config window_shadow float
```

- Socket present and the shadow command prints nothing: SA is healthy, look elsewhere.
- Socket missing, or shadow prints "could not change shadow of every window due to an error with the scripting-addition": the SA is not loaded. Continue.

Tiling through bsp/stack keeps working without the SA because it uses Accessibility APIs. Space focus, window-to-space moves, shadow, opacity, sticky and layer all go through the SA socket, so those failures alone do not mean a code regression.

## 2. Check whether recent code touched the SA

```sh
git log --oneline <last-good-tag>..HEAD -- src/osax src/sa.m
```

Empty output means the SA was not changed. Stop suspecting the release.

## 3. Read the error log

```sh
tail -40 /tmp/yabai_$(whoami).err.log
```

- `sudo: a password is required` -> the sudoers rule stopped matching. Step 4.
- `failed to inject payload into Dock.app` -> sudo works, payload injection fails. Check the osax payload version against `OSAX_VERSION` in the repo, the Dock process state, and SIP.

## 4. Audit the sudoers rule

```sh
sudo -n -l | grep -i yabai
sudo -n /opt/homebrew/bin/yabai --load-sa; echo "exit=$?"
```

A rule pinned to `sha256:<hex> /opt/homebrew/bin/yabai --load-sa` silently stops matching after any `brew upgrade yabai`: the binary digest changes, sudo treats the entry as a non-match, and `--load-sa` at login fails with no visible error. This is the most common cause of "it worked a couple of versions ago and nothing changed here".

## 5. Install a path-only rule

```sh
echo "$(whoami) ALL=(root) NOPASSWD: /opt/homebrew/bin/yabai --load-sa" | sudo tee /private/etc/sudoers.d/yabai
sudo chmod 440 /private/etc/sudoers.d/yabai
sudo /opt/homebrew/bin/yabai --load-sa
```

Tell the user the tradeoff before writing it: a path-only NOPASSWD rule trusts whoever can write the Homebrew Cellar binary, so any process running as that user could replace it and get root. With SIP disabled that matches the existing posture; otherwise offer to re-run the digest-pinned write with a password after each upgrade instead.

Then remove any `sudo -n tee` / hash-rewrite workaround from `yabairc`: it cannot work without root and re-introduces the stale digest.

## 6. Verify

```sh
ls -l /private/tmp/yabai-sa_$(whoami).socket
yabai -m config window_shadow float
yabai -m space --focus 2
```

Socket exists, shadow silent, focus moves. Also keep an `dock_did_restart` signal that re-runs `--load-sa`, or the SA disappears when the Dock restarts.

## 7. Still broken after a clean load

Check log for payload injection failure. On newer macOS releases the fork may report a reduced SA capability mask; `scripting_addition_expected_attrib_for_version` tolerates it. Space-to-display moves depend on payload hooks and can stay limited there. That is not a scripting-addition load failure.

Report what was verified and what still needs a manual check.
