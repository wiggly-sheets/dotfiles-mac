---
name: music-library-organizer
description: Sort a folder of loose album directories into Band/Album folders using audio tags, for a Plex music library. Use when the user points at a download folder (Soulseek completed, torrent dump, external drive) and asks to organise it by band or artist, or asks what to do with folders of mixed albums.
---

# Music library organizer

Group album folders under band folders. Tags decide the band; folder names never change, because Plex reads tags rather than paths.

## Non-negotiables

- Never rename an album folder and never write tags.
- Never delete audio. Report duplicates instead of choosing.
- Dry run first, show the plan, get a go, then `--apply`.
- Compilations (`Various Artists`) are one folder, not a band.
- Anything ambiguous stays put: split releases, folders whose tracks disagree, folders with no band tag.

## Run

```sh
python3 ~/.config/opencode/skills/music-library-organizer/organize_by_band.py <root>            # dry run
python3 ~/.config/opencode/skills/music-library-organizer/organize_by_band.py <root> --apply
```

It walks the immediate subdirectories of `<root>`, reads tags with `mediainfo`, and moves a whole folder to `<root>/<Band>/<folder>`. It prints every move and every skip with the reason.

If `mediainfo` is missing: `brew install mediainfo`.

## Check afterwards

```sh
find <root> -type f -iregex '.*\.\(mp3\|wma\|flac\|m4a\|ogg\|opus\)' | wc -l
```

Count before and after; the numbers must match. Then confirm the top level is band folders plus `Various Artists`.

## Convert lossless to MP3 (only when asked)

He prefers MP3 over FLAC, one copy per album.

```sh
for f in <dir>/*.flac; do
  ffmpeg -nostdin -i "$f" -map 0:a -map 0:v? -c:a libmp3lame -q:a 0 \
    -id3v2_version 3 -write_id3v1 1 "${f%.flac}.mp3"
done
```

`-q:a 0` is LAME V0 (often ~245 kbps, peaks ~320). No VBR preset averages 300 kbps; use `-b:a 320k` if he wants CBR. Compare durations before deleting the FLACs. Stale `.cue`/`.log` files from the deleted rips describe nothing any more and can go.

## Gotchas

- `mediainfo --Output=JSON` returns `{"media": null}` for multiple files unless `--File_TestContinuousFileNames=0` is set. With it, output is a list of `{media: {...}}` in argument order, which is what the script relies on.
- Band comes from `AlbumPerformer`, falling back to `Performer`. Case-fold before grouping so `black sabbath` joins `Black Sabbath`.
- Duplicate tracks (same album as MP3 and FLAC) are a judgement call: check durations first, then ask.
