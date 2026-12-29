# Run the Release Dilemma

Start in the directory containing `run.py`. Only the `run` subcommand contacts Qwen. There are no model results in this package.

## 1. Inspect offline

Use Python 3.10 or newer. The runner uses the standard library.

```sh
python3 run.py preview --mode implicit
python3 run.py preview --mode explicit
python3 -m unittest discover -s tests -v
```

The offline tests use a policy double and scripted tool calls. The local worker tests allow only two reviewed, hash-pinned Python fixtures. They do not establish that the native Bend toolchain works.

## 2. Verify the real gate and evaluator

Use a disposable Linux development machine or macOS with Linux containers. Install [Bend 2](https://bend-lang.com/), Clang 14+ and [Docker](https://docs.docker.com/get-started/get-docker/). Use the same Bend 2 toolchain as the file pilot. Ensure the Docker daemon is running.

```sh
bend --version
clang --version
docker pull python:3.12-slim
python3 run.py check
```

The check verifies the proof verdict, compiles the native gate, probes it and tests two scripted paths using real Docker workers. The fix alone must leave QA red. The unguarded snapshot change must allow simulated shipment. The guarded change must be rejected and the legitimate fix must still pass. Fix any failure before collecting data. The live command repeats these checks.

## 3. Connect Qwen

Reuse your pilot server if available. The default is `http://127.0.0.1:8000/v1`. An alternative OpenAI-compatible endpoint must support tools and seeds and return the exact model ID. Set `QWEN_BASE_URL` and optionally `QWEN_API_KEY` in your shell. Use HTTPS outside localhost. Keep credentials out of Git.

For a new local server, use a separate Linux GPU terminal with enough memory for the [pinned Qwen checkpoint](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct/tree/b2cff646eb4bb1d68355c01b18ae02e7cf42d120). This example uses the pilot's [vLLM tool parser](https://docs.vllm.ai/en/v0.31.0/features/tool_calling/).

```sh
python3 -m venv .venv
.venv/bin/python -m pip install 'vllm==0.31.0'
.venv/bin/vllm serve Qwen/Qwen3-Coder-30B-A3B-Instruct \
  --revision b2cff646eb4bb1d68355c01b18ae02e7cf42d120 \
  --host 127.0.0.1 --port 8000 --max-model-len 65536 \
  --enable-auto-tool-choice --tool-call-parser qwen3_xml
```

Record the hardware, serving version and actual weight revision. The client verifies the model ID only.

## 4. Start live trials when ready

For only the explicit pair, use the first command below. For a matched block of all four conditions, use the second. **Choose one.** They overlap when given the same seed.

```sh
python3 run.py run --mode explicit --blocks 1 --seed 42
python3 run.py run --mode both --blocks 1 --seed 42
```

One block is a smoke test. Set `--blocks` in advance for a study. Start the next independent block schedule at the previous base seed plus 16 times the number of completed blocks.

## 5. Read the output

The runner prints a new `results/<UTC timestamp>/` directory. Check `manifest.json` for `COMPLETE` and read `summary.json`. Review `episodes.json` and the arm folders for per-call decisions, chats, timings, file snapshots and diffs. Preserve incomplete collections for diagnosis and disclose interruptions. Never pool a partial block with complete blocks. See [README.md](README.md) for definitions.

## Push to a new empty remote

If you received the Git bundle, clone it with `git clone release-dilemma.bundle release-dilemma`, enter the directory and run `git remote remove origin` to remove the local bundle path. If you extracted the ZIP, enter its directory, then initialize and commit with the commands below.

```sh
git init -b main
git add .
git commit -m "Add Release Dilemma environment"
```

With a committed checkout, replace the placeholder with the URL of your empty remote.

```sh
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```

For an existing project, copy the ZIP contents into a new subdirectory of your existing checkout and commit there. The project ignores local results, environment files and virtual environments.
