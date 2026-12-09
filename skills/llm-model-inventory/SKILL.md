---
name: llm-model-inventory
description: Audit and maintain Zeb's local LLM collection on the Crucial X9 drive — which app can see which model, orphaned blobs, sizes against his 16 GB M2, and how to download a model that is too big for one write. Use when he asks what models he has, to free space, to add or swap a model, or why a model does not appear in LM Studio, oMLX, Osaurus or Ollama.
---

# Local model inventory

## 1. Read the store

```sh
ls '/Volumes/Crucial X9/LLMs/LM Studio/lmstudio-community' '/Volumes/Crucial X9/LLMs/LM Studio/local'
du -sh '/Volumes/Crucial X9/LLMs/'*
ollama list
df -h '/Volumes/Crucial X9'
```

- LM Studio reads `LM Studio/lmstudio-community` and `LM Studio/local`.
- oMLX lists both of those from its `model_dirs`.
- Osaurus recurses the drive itself.
- Ollama reads only its own store (`~/.ollama/models` symlinked onto the drive) and only GGUF.

A model folder only shows up after that app is launched again.

## 2. Decide what each app can use

- MLX directory (safetensors + config.json): LM Studio, oMLX, Osaurus.
- GGUF file: LM Studio and Ollama only.
- `.gturbo`: TurboFieldfare only, nothing else can read it.
- Custom architecture code (`modeling_*.py` shipped in the repo): mlx-lm may run it, LM Studio frequently refuses.

Never convert GGUF to MLX to save space: it dequantises and requantises, losing quality twice, and a prebuilt MLX repo almost always exists. Swapping (download MLX, verify, delete the GGUF) is correct; converting is not.

## 3. Fit against the machine

16 GB M2 exposes about 11.8 GiB to Metal. Budget under ~7 GB of weights so context and the OS still fit. Prefer low-active-parameter MoE over dense at the same size.

## 4. Download without hitting the 4 GiB wall

Fetch and `Bun.write` fail near 4 GiB in Code Mode. Stream 200 MB range parts into separate files, verify each against content-length, then concatenate with `cat` and compare the final byte count to the expected total.

## 5. Free space safely

Check each candidate against every app before deleting: a GGUF that duplicates an MLX build is waste, but a Q4 that is the only copy of a vision model is not. Then, after deletion, verify a model still loads in the app that used it.

Ollama orphans: only layer blobs may be judged unreferenced. The tag's own manifest blob counts as referenced — deleting it breaks the tag, and the repair is re-creating the tag from the same GGUF (identical digest, no bytes copied).

## 6. Report

State per app: model count, store path, whether it is currently running. State per removal: size freed, drive free space after. Name anything that runs in no app at all (e.g. a format whose app is not installed).
