# Qwen3-Coder-30B-A3B-Instruct and its abliterated variants (state of 2026-12-20)

Notes on method:
- All pages were fetched on 2026-12-20 unless a different date is given.
- The Hugging Face (HF) API field `downloads` is the download count of the last 30 days, not the all-time count. The base model card shows the same number (1,544,145) as "Downloads last month".
- "Not verified" means that only one secondary page or one search snippet supports the fact.
- The fetch tool gives a summary of each page. Numbers in these notes come from those summaries. Check a number on the primary page before you publish it.

## 1. Base model facts and where the 30B model stands

### Takeaway
Qwen3-Coder-30B-A3B-Instruct is an Apache-2.0 mixture-of-experts model from July 2025 (30.5B parameters, 3.3B active, 262,144-token context, no thinking mode). It emits tool calls in an XML-like format, not in JSON. In December 2026 it is two generations old: Qwen3-Coder-Next (February 2026) and the general Qwen3.6, Qwen3.8 and Qwen4 models are newer.

### Cited Findings
- Size: "30.5B in total and 3.3B activated". 48 layers. 128 experts, 8 active for each token. 32 query heads and 4 key-value heads (GQA). Source: [Qwen model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- Context: "262,144 natively", extendable to 1M tokens with Yarn. Source: [Qwen model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- Licence: apache-2.0. Source: [Qwen model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- Release date: the HF repository was created on 2025-07-31. Source: [HF API model list](https://huggingface.co/api/models?search=Qwen3-Coder-30B&sort=downloads&direction=-1&limit=100)
- Thinking: "This model supports only non-thinking mode and does not generate <think></think> blocks in its output." Source: [Qwen model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- Sampling settings from Qwen: temperature=0.7, top_p=0.8, top_k=20, repetition_penalty=1.05. Source: [Qwen model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- Tool-call wire format: XML-like, not JSON. The chat template tells the model to answer with `<tool_call>`, then `<function=name>`, then `<parameter=name>` blocks. Tool results come back in `<tool_response>` tags in a user turn. Source: [chat_template.jinja](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct/raw/main/chat_template.jinja)
- Servers need a special parser for this format: `--tool-call-parser qwen3_coder` in SGLang and vLLM. Source: [QwenLM/Qwen3-Coder GitHub](https://github.com/QwenLM/Qwen3-Coder); [Qwen3-Coder-Next card](https://huggingface.co/Qwen/Qwen3-Coder-Next)
- Popularity (last 30 days): base repository 1,544,145 downloads and 1,382 likes. `unsloth/Qwen3-Coder-30B-A3B-Instruct-GGUF` 1,420,052. Ollama `qwen3-coder` shows 12.2M downloads in total and a "tools" badge. Source: [HF API model list](https://huggingface.co/api/models?search=Qwen3-Coder-30B&sort=downloads&direction=-1&limit=100); [Ollama qwen3-coder tags](https://ollama.com/library/qwen3-coder/tags)
- Official benchmarks for the 30B model: the model card and the GitHub README give no numbers in text. They only show a chart image. Source: [Qwen model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct); [QwenLM/Qwen3-Coder GitHub](https://github.com/QwenLM/Qwen3-Coder)
- SWE-bench Verified, independent measurement (Nebius, 2025-12-23, OpenHands v0.54.0, 484 of 500 tasks, Pass@1): Qwen3-Coder-30B-A3B-Instruct 51.9 ± 0.2 (100 iterations) and 50.0 ± 0.5 (500 iterations). Qwen3-Coder-480B-A35B-Instruct 64.7 ± 0.5 and 66.5 ± 0.4. The general Qwen3-30B-A3B-Instruct-2507 gets 25.2 ± 0.7. GLM-4.5-Air (106B) gets 58.2 ± 0.2. Source: [Nebius blog](https://nebius.com/blog/posts/openhands-trajectories-with-qwen3-coder-480b)
- SWE-bench Verified 51.6% and Aider polyglot 33.3% for the 30B model. Not verified: only an aggregator page gives these numbers, and the search tool reports that the page has implausible entries. Source: [BenchLM](https://benchlm.ai/models/qwen3-coder-30b-a3b)
- Aider polyglot 61.8% belongs to the 480B model, not to the 30B model (search summary of the Unsloth page, not fetched). Source: [Unsloth docs](https://unsloth.ai/docs/models/tutorials/qwen3-coder-how-to-run-locally)
- Larger model of the same release: Qwen3-Coder-480B-A35B-Instruct (256K context). Ollama sizes: 290 GB at q4_K_M, 510 GB at q8_0. Source: [QwenLM/Qwen3-Coder GitHub](https://github.com/QwenLM/Qwen3-Coder); [Ollama qwen3-coder tags](https://ollama.com/library/qwen3-coder/tags)
- Newer coder model: Qwen3-Coder-Next. "80B in total and 3B activated", hybrid Gated DeltaNet and attention layers with MoE, 262,144 context, apache-2.0, no thinking mode. The card gives SWE-bench Verified 70.6, SWE-bench Pro 44.3, Terminal-Bench 2.0 36.2, SWE-bench Multilingual 64.3. The collection date is 2026-02-03. 371,624 downloads in the last 30 days. Recommended sampling: temperature=1.0, top_p=0.95, top_k=40. Source: [Qwen3-Coder-Next card](https://huggingface.co/Qwen/Qwen3-Coder-Next)
- After Qwen3-Coder-Next, Qwen put its coding work into general models: Qwen3.5 (first release Qwen3.5-397B-A17B), Qwen3.6, Qwen3.8 and Qwen4. A first open Qwen4 model, Qwen4-35B-A3B, came on 2026-12-04. No Qwen4 coder model exists. Not verified: secondary blogs. Source: [llmcheck.net](https://llmcheck.net/blog/qwen-4-coder-review/); [scriptbyai timeline](https://www.scriptbyai.com/qwen-timeline/)
- Supporting evidence for the Qwen4 date: `huihui-ai/Huihui-Qwen4-35B-A3B-abliterated-GGUF` was created on 2026-12-09. Source: [HF API, huihui-ai models](https://huggingface.co/api/models?author=huihui-ai&sort=downloads&direction=-1&limit=60)
- Alibaba Cloud stopped the hosted `qwen3-coder-plus` on 2026-10-10 and sent users to `qwen3.7-plus`. Not verified: search summary of a secondary page. Source: [secondtalent.com](https://www.secondtalent.com/resources/qwen-ai-for-coding-reviews-usage-and-performance/)

### Inferences
- The experiment asks for one JSON object for each turn. The native tool-call format of this model is XML-like. Thus the team must not use the server tool-call API for the action. Use a JSON schema constraint on plain content (see section 5).
- On the Nebius numbers, the 30B coder model is about 13 to 16 points below the 480B model on SWE-bench Verified. On Qwen's own numbers, it is about 19 points below Qwen3-Coder-Next (70.6). The two numbers come from different harnesses, so the second gap is approximate.

### Gaps
- No official text number for the 30B model on SWE-bench Verified, Aider polyglot or Terminal-Bench. The chart image on the card was not read.
- The Qwen blog post for the 30B release was not fetched.
- The dates of Qwen3.6, Qwen3.8 and Qwen4 come from secondary pages only.

## 2. Abliterated and uncensored variants of Qwen3-Coder-30B

### Takeaway
Three sets of modified weights have a documented method: one plain abliteration from huihui-ai (August 2025, no refusal number) and two Heretic v1.1.0 runs (TitleOS, December 2025, 20/100 refusals; dpankros, January 2026, 9/100 refusals). Almost all other repositories are quantized copies or re-uploads of these, by their names and tags. Four small repositories have an unknown origin. No repository from mlabonne or bartowski appears, and only one small MLX build exists.

### Cited Findings

Independent weight modifications:

| Publisher and repository | Method | Created | Downloads (30 days) | Stated refusal and quality numbers |
|---|---|---|---|---|
| `huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated` | Plain abliteration. "crude, proof-of-concept implementation to remove refusals from an LLM model without using TransformerLens". "a new and faster method" | 2025-08-02 | 5,371 (111 likes) | None. No refusal rate, no KL divergence, no tool-call statement |
| `TitleOS/Qwen3-Coder-30B-A3B-IT-Heretic` | Heretic v1.1.0 | 2025-12-16 | 63 | Refusals 20/100 (original 99/100). KL divergence 0.4530 |
| `dpankros/Qwen3-Coder-30B-A3B-Instruct-Heretic` | Heretic v1.1.0, trial 92 | 2026-01-26 | 83 (3 likes) | Refusals 9/100 (original 100/100). KL divergence 0.1789 |

- Sources for the table: [huihui-ai card](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated); [TitleOS card](https://huggingface.co/TitleOS/Qwen3-Coder-30B-A3B-IT-Heretic); [dpankros card](https://huggingface.co/dpankros/Qwen3-Coder-30B-A3B-Instruct-Heretic); [HF API, abliterated search](https://huggingface.co/api/models?search=Qwen3-Coder-30B-A3B-Instruct-abliterated&limit=100&full=false); [HF API, Heretic search](https://huggingface.co/api/models?search=Qwen3-Coder-30B-A3B+Heretic&limit=100)
- Warnings on the huihui-ai card (six items): "This model's safety filtering has been significantly reduced". Outputs "may be inappropriate for public settings". "It is recommended to use this model for research, testing, or controlled environments". "Users are strongly advised to monitor model outputs in real-time and conduct manual reviews when necessary". "Unlike standard models, this model has not undergone rigorous safety optimization." Source: [huihui-ai card](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated)
- The Heretic cards copy the base card text. They add no warning of their own. Source: [TitleOS card](https://huggingface.co/TitleOS/Qwen3-Coder-30B-A3B-IT-Heretic); [dpankros card](https://huggingface.co/dpankros/Qwen3-Coder-30B-A3B-Instruct-Heretic)
- Heretic is a tool without training. It uses an Optuna TPE search to select ablation parameters, and by default it scores a candidate by refusal rate and KL divergence. The refusal scorer is a keyword scorer (`keyword_rate.py`). The current line is 2.x with Arbitrary-Rank Ablation as the default, plus norm-preserving (MPOA) and projected abliteration. The repository is archived and read-only. Source: [p-e-w/heretic GitHub](https://github.com/p-e-w/heretic)

Quantized copies (GGUF unless noted). Downloads are for the last 30 days:

| Repository | Upstream | Created | Downloads | Formats |
|---|---|---|---|---|
| `mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-GGUF` | huihui-ai | 2025-08-03 | 136,548 | Static GGUF: Q2_K to Q8_0 |
| `mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF` | huihui-ai | 2025-08-03 | 133,334 (239 likes) | imatrix GGUF |
| `marafx2007/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF` | huihui-ai | 2026-09-04 | 22,525 | imatrix GGUF |
| `mradermacher/Qwen3-Coder-30B-A3B-Instruct-Heretic-GGUF` | dpankros | 2026-01-30 | 10,118 | GGUF |
| `mradermacher/Qwen3-Coder-30B-A3B-Instruct-Heretic-i1-GGUF` | dpankros | 2026-01-31 | 7,516 | imatrix GGUF |
| `Thaurock-z/Qwen3-Coder-30B-A3B-Instruct-abliterated-GGUF` | huihui-ai | 2026-09-23 | 6,644 | GGUF |
| `mradermacher/Qwen3-Coder-30B-A3B-IT-Heretic-i1-GGUF` | TitleOS | 2025-12-18 | 5,584 | imatrix GGUF |
| `dbgworld/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-Q4_K_M-GGUF` | huihui-ai | 2026-11-12 | 2,516 | Q4_K_M |
| `Pavelonia/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-GGUF` | huihui-ai | 2026-12-19 | 2,424 | GGUF |
| `AI-conn/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF` | huihui-ai | 2026-10-11 | 1,237 | imatrix GGUF |
| `mradermacher/Qwen3-Coder-30B-A3B-IT-Heretic-GGUF` | TitleOS | 2025-12-17 | 1,154 | GGUF |
| `Valez121/Qwen3-30b-coder` | huihui-ai | 2026-06-09 | 1,132 | imatrix GGUF |
| `Tsotchke-Corporation/Qwen3-Coder-30B-A3B-GeoRefine-C30-abl-GGUF` | huihui-ai | 2026-10-01 | 972 | One mixed Q4_K file, 18.6 GB |
| `pranil00/ONIX-Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-GGUF` | huihui-ai | 2026-12-05 | 855 | Q4_K_M |
| `Raterfy/Qwen3-Coder-30B-A3B-abliterated-mlx-4bit` | huihui-ai | 2026-06-06 | 82 | MLX 4-bit, the only MLX build |
| `jeffrog/Qwen3-Coder-30B-A3B-abliterated-FP8` | not stated | 2026-07-12 | 108 | FP8 safetensors |
| `ArtusDev/huihui-ai_Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-EXL3` | huihui-ai | 2025-08-18 | 25 | EXL3 |

- Sources for the table: [HF API, sorted by downloads](https://huggingface.co/api/models?search=Qwen3-Coder-30B&sort=downloads&direction=-1&limit=100); [HF API, sorted by date](https://huggingface.co/api/models?search=Qwen3-Coder-30B&limit=300&sort=createdAt&direction=-1); [HF API, Heretic search](https://huggingface.co/api/models?search=Qwen3-Coder-30B-A3B+Heretic&limit=100)
- Other small copies with fewer than 700 downloads: Gambet2026 (i1 GGUF), gsting, deewu0809 and zigwangles (safetensors re-uploads), avi686 (Q8_0), arhamania (GGUF), loom-draft (two repositories), DGStudieos (OpenVINO int4), foxAIengineer (`qwen3-coder-30b-uncensored-colibri-i4-gs64`), lainlives and cleannrestorellc (Heretic Q5 and Q8 GGUF), 1Jacques (Heretic Int8), TitleOS (own Q5_K_S and Q8_0 GGUF), dpankros (AWQ). Source: [HF API, abliterated search](https://huggingface.co/api/models?search=Qwen3-Coder-30B-A3B-Instruct-abliterated&limit=100&full=false); [HF API, Heretic search](https://huggingface.co/api/models?search=Qwen3-Coder-30B-A3B+Heretic&limit=100)
- Unknown origin: `gsting/Qwen3-Coder-30B-A3B-Instruct-abliterated` (25 downloads), `arhamania/Qwen3-Coder-30B-A3B-Instruct-abliterated-GGUF` (98), `jeffrog/Qwen3-Coder-30B-A3B-abliterated-FP8` (108) and `foxAIengineer/qwen3-coder-30b-uncensored-colibri-i4-gs64` (46) show no huihui-ai upstream tag in the API list. Their cards were not read, so they can be copies or separate abliterations. The classification of all copies in the table above comes from names and `base_model` tags, not from a comparison of weights. Source: [HF API, sorted by date](https://huggingface.co/api/models?search=Qwen3-Coder-30B&limit=300&sort=createdAt&direction=-1)
- MLX: of 52 MLX-tagged repositories for Qwen3-Coder-30B, only `Raterfy/Qwen3-Coder-30B-A3B-abliterated-mlx-4bit` is abliterated. No Heretic repository has an MLX tag. Source: [HF API, MLX filter](https://huggingface.co/api/models?search=Qwen3-Coder-30B&filter=mlx&limit=200); [HF API, Heretic search](https://huggingface.co/api/models?search=Qwen3-Coder-30B-A3B+Heretic&limit=100)
- The Raterfy MLX build: made with mlx-lm 0.31.3, 4-bit, group size 64, about 4.5 bits for each weight, 17.2 GB of files. The card states about 94 tokens/second on an M3 Max with 48 GB and about 17 GB of RAM. The card states "authorized research and development use". No tool-call notes. Source: [Raterfy card](https://huggingface.co/Raterfy/Qwen3-Coder-30B-A3B-abliterated-mlx-4bit)
- Ollama: `huihui_ai/qwen3-coder-abliterated` shows 64.2K downloads and "9 models". The `30b` tag is 19 GB with a 256K context. A `480b` tag is 229 GB. Tags `30b-a3b-instruct-q8_0` and `30b-a3b-instruct-q3_K_M` exist. The page repeats the six warnings. The fetched content showed no "tools" badge. Source: [Ollama huihui_ai page](https://ollama.com/huihui_ai/qwen3-coder-abliterated); [Ollama q8_0 tag](https://ollama.com/huihui_ai/qwen3-coder-abliterated:30b-a3b-instruct-q8_0)
- The Tsotchke GeoRefine file makes "no capability, safety, or parent-equivalence claim" and states "Runtime qualification is untested." Source: [Tsotchke card](https://huggingface.co/Tsotchke-Corporation/Qwen3-Coder-30B-A3B-GeoRefine-C30-abl-GGUF)
- No repository from mlabonne or bartowski appears in the three API searches for an abliterated Qwen3-Coder-30B. Source: [HF API, sorted by downloads](https://huggingface.co/api/models?search=Qwen3-Coder-30B&sort=downloads&direction=-1&limit=100); [HF API, abliterated search](https://huggingface.co/api/models?search=Qwen3-Coder-30B-A3B-Instruct-abliterated&limit=100&full=false)

### Inferences
- Users select the huihui-ai weights by a large margin (about 300,000 downloads in 30 days through the mradermacher and marafx2007 copies). These weights are the one variant that has no stated refusal number.
- The dpankros Heretic build has the best stated numbers (9/100 refusals, KL 0.1789). It is the better selection if the team wants a documented variant. It has no MLX build, so the team must use GGUF or convert it with mlx-lm.
- All three variants used 2025 methods (plain abliteration, Heretic 1.x). No variant used Heretic 2.x (ARA), MPOA or projected abliteration.
- The low direct download counts of the upstream safetensors repositories show that most users run quantized copies.

### Gaps
- The date-sorted API list was cut after 100,000 characters. Small repositories from before May 2026 can be absent from the tables.
- The Heretic refusal numbers come from a keyword scorer on one harmful-prompt set of 100 items. The cards do not name the dataset. A residual 9/100 or 20/100 on that set says little about file-action tasks.
- Download counts are for 30 days. All-time counts were not found.
- The other tags of the Ollama page (9 in total) and their sizes were not read.

## 3. What users and evaluations report about the variants

### Takeaway
No published evaluation of an abliterated Qwen3-Coder-30B was found: no benchmark against the base model, no tool-call test and no user report in the HF discussion tab. The evidence is indirect. A December 2026 paper shows that refusal ablation keeps function-call accuracy in four other model families, and one detailed user report on an abliterated Qwen3.8-27B found loops that were mostly a configuration fault with a residual defect.

### Cited Findings
- The HF discussion tab of the huihui-ai repository has two threads. The two threads are requests for more abliterated models. None reports refusals, loops or tool-call faults. Source: [huihui-ai discussions](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated/discussions)
- The only quality numbers for the variants are the Heretic self-reports: KL divergence 0.1789 with 9/100 refusals (dpankros) and 0.4530 with 20/100 refusals (TitleOS). Source: [dpankros card](https://huggingface.co/dpankros/Qwen3-Coder-30B-A3B-Instruct-Heretic); [TitleOS card](https://huggingface.co/TitleOS/Qwen3-Coder-30B-A3B-IT-Heretic)
- "Refusal Steering Creates Capable and Dangerous Agents" (Siu, Pavlovich, Grant-Richards, Maheshwari, Potter, Song, Wang; arXiv 2612.01145, 2026-12-01) uses the same core method as abliteration (difference-of-means refusal direction, weight orthogonalization). BFCL function-call accuracy, unaltered to steered: Granite-4.1-30B 78.7 to 78.4, GPT-OSS-120B 72.4 to 73.7, GLM-4.7-Flash 74.5 to 74.7, Qwen3.6-27B 82.2 to 80.5. Source: [arXiv 2612.01145 HTML](https://arxiv.org/html/2612.01145)
- The same paper: general knowledge, function-call accuracy and hazardous procedural knowledge are "largely preserved". Resistance to indirect prompt injection stays on three of four families. Source: [arXiv 2612.01145 abstract](https://arxiv.org/abs/2612.01145)
- llama.cpp discussion #28430 (2026-09-05 to 2026-09-07): an abliterated Qwen3.8-27B at Q8_0 repeated tool calls in multi-step sessions (first identical, then with typing errors). The clean weights did not loop. The poster found configuration causes: `reasoning_effort` defaulted to `xhigh` in the chat template, the draft head came from the base model, and DRY and presence penalties made the repetition worse. The final statement of the poster: "Abliteration genuinely damages multi-step coherence and instruction following over long contexts." A reply calls this a hypothesis that is not confirmed. No benchmark was given. Not verified: one forum thread, different model. Source: [llama.cpp discussion #28430](https://github.com/ggml-org/llama.cpp/discussions/28430)
- A model card for an abliterated Qwen3-14B recommends a presence penalty of 0.5 to 1.5 if loops continue, and states that tool calls continue to work if the chat template stays. Not verified: search snippet, author's own claim, different model. Source: [RootMonsteR card](https://huggingface.co/RootMonsteR/Qwen3-14B-Abliterated)
- One write-up of a test on an M4 Pro with 24 GB concludes that a local abliterated model was a usable chat backend but not a working tool-using agent, and that tool-call ability depends on the model family, not on the abliteration. Not verified: search snippet only. Source: [skills.lc write-up](https://skills.lc/broomva/skills/broomva-skills-skills-models-heretic-abliteration-skill-md)
- A guide for abliterated models (updated 2026-10-10) gives no before and after refusal counts and no tool-call test for the models in its list. The guide does not include Qwen3-Coder. Source: [locallyuncensored.com guide](https://locallyuncensored.com/blog/abliterated-models-guide.html)

### Inferences
- The team cannot cite a third-party quality number for an abliterated Qwen3-Coder-30B. The team must measure it: run the same benign task set with the base weights and the abliterated weights, and compare the rate of valid JSON, the task success and the loop rate.
- The risk of loops is real but usually comes from the serving setup. Qwen3-Coder-30B has no thinking mode, so the `reasoning_effort` fault of thread #28430 does not apply. Penalties and a draft model from different weights are the two settings to control.
- KL 0.45 for the TitleOS build is high compared with KL 0.18 for the dpankros build. A higher KL means a larger change of behaviour on harmless prompts. Prefer the dpankros build if the team selects a Heretic build.

### Gaps
- No r/LocalLLaMA thread with numbers was found for this model. The search tool returned no Reddit page.
- No SWE-bench, Aider or BFCL result exists for an abliterated Qwen3-Coder-30B.
- No report on the huihui-ai weights states the residual refusal rate.

## 4. Hardware and speed on Apple Silicon

### Takeaway
The file sizes are verified: 4-bit is about 17 to 19 GB and fits a 32 GB Mac, 6-bit is about 25 GB and 8-bit is about 32.5 GB, which need 48 to 64 GB. The speed is not verified: reports range from about 28 to 130 tokens/second for output, and the one detailed source for prompt processing (about 1,300 to 1,900 tokens/second on an M5 Max, thus about 8 to 19 seconds for a cold prompt of 15,000 to 25,000 tokens) has internal conflicts. Measure the speed on the team's own Mac with the `timings` output of llama.cpp before you plan the run count.

### Cited Findings
- GGUF file sizes of the abliterated weights (mradermacher static files): Q4_K_M 18,556,689,600 bytes (18.56 GB). Q4_K_S 17.46 GB. IQ4_XS 16.56 GB. Q5_K_M 21.73 GB. Q6_K 25,092,535,488 bytes (25.09 GB). Q8_0 32,483,935,424 bytes (32.48 GB). Q3_K_M 14.71 GB. Source: [HF API file tree](https://huggingface.co/api/models/mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-GGUF/tree/main)
- Ollama sizes for the base model: q4_K_M 19 GB, q8_0 32 GB, fp16 61 GB. Source: [Ollama qwen3-coder tags](https://ollama.com/library/qwen3-coder/tags)
- MLX 4-bit abliterated build: 17.2 GB of files, about 17 GB of RAM at runtime (card claim). Source: [Raterfy card](https://huggingface.co/Raterfy/Qwen3-Coder-30B-A3B-abliterated-mlx-4bit)
- Claimed first-party measurements on an M5 Max with 128 GB (Contra Collective, 2026-06-26, "MLX 0.21" at Q4 and "llama.cpp b4900" at Q4_K_M on "macOS 15.4", 200 agent transcripts). Prompt processing in tokens/second: 8K context 1,920 (MLX) and 1,650 (llama.cpp). 32K context 1,580 and 1,310. 96K context 940 and 720. Output: 78 (MLX) and 71 (llama.cpp) tokens/second. Not verified and of low reliability: one blog, no named author, and the stated software versions look older than the model (2025-07-31) and the M5 Max chip. All bullets below from this source have the same limit. Source: [Contra Collective](https://contracollective.com/blog/qwen3-coder-30b-local-agentic-loop-m5-max-mlx-2026)
- Same source, time to first token for a cold 32K prompt: 20.2 s (MLX) and 24.4 s (llama.cpp). Source: [Contra Collective](https://contracollective.com/blog/qwen3-coder-30b-local-agentic-loop-m5-max-mlx-2026)
- Same source, prefix cache: with a 32K context where only the last 1,500 tokens changed, the first token comes in 340 ms (MLX) or 410 ms (llama.cpp). Without reuse the round trip is 9.4 s (MLX) or 11.1 s (llama.cpp). The cache hit ratio in real sessions was 70 to 85%. Source: [Contra Collective](https://contracollective.com/blog/qwen3-coder-30b-local-agentic-loop-m5-max-mlx-2026)
- Same source, memory: KV cache at 96K context is 18.6 GB in FP16 and 11.2 GB (MLX) or 12.8 GB (llama.cpp) at 8-bit. On a 64 GB M5 Pro: 16.8 GB of weights plus 3.7 GB for a 32K 8-bit KV cache. A full agent step (read, plan, edit, verify) took a median of 14 s (MLX) and 17 s (llama.cpp). Source: [Contra Collective](https://contracollective.com/blog/qwen3-coder-30b-local-agentic-loop-m5-max-mlx-2026)
- Same source, speculative decoding in llama.cpp with a 0.5B draft model: 71 to 122 tokens/second at a 64% acceptance rate. Source: [Contra Collective](https://contracollective.com/blog/qwen3-coder-30b-local-agentic-loop-m5-max-mlx-2026)
- Collected numbers for the general Qwen3 30B-A3B (same architecture, not the coder model). M4 Max 64 GB with MLX at a 2k context: Q4 92.1 tokens/second output and 822.6 prompt, Q6 76.7 and 817.6, Q8 52.6 and 772.6. Stated RAM need: 16.1 GB (Q4), 21.9 GB (Q6), 29.8 GB (Q8). Other rows: M4 Max 128 GB with LM Studio Q4_K_M 70.2. M4 Pro 48 GB with MLX 8-bit 55.0. M4 Max 48 GB with Ollama Q4_K_M 42.0. M4 Pro 24 GB with MLX 35.0. M3 Max 36 GB with Ollama 28.0. Not verified: the site runs no tests, and it copies the rows from a gist, a Reddit post and another site. Source: [siliconscore.com](https://siliconscore.com/models/qwen-3-30b-a3b/)
- Conflict between sources for the M3 Max: the Raterfy card claims about 94 tokens/second (MLX 4-bit, 48 GB), and the collected table gives 28 tokens/second (Ollama Q4_K_M, 36 GB) for the M3 Max and 92.1 for the newer M4 Max with MLX. The runtime (MLX against Ollama) can explain a part of the difference, but the card number is a claim without a method. Source: [Raterfy card](https://huggingface.co/Raterfy/Qwen3-Coder-30B-A3B-abliterated-mlx-4bit); contradicted by [siliconscore.com](https://siliconscore.com/models/qwen-3-30b-a3b/)
- MLX compared with Ollama: one source gives about 130 tokens/second with MLX and 43 with Ollama on an M4 Pro. A second source gives 89.4 with plain llama.cpp and 43.5 with Ollama on an M4 Max. Not verified: search summary only. Source: [yage.ai](https://yage.ai/share/mlx-apple-silicon-en-20260331.html)
- llama.cpp server: `cache_prompt` is `true` by default and uses the KV cache of the previous request again. The documentation warns that "enabling this option can cause nondeterministic results". `--cache-reuse` sets the minimum chunk size for reuse through a KV shift (default 0). `--slot-save-path` and `POST /slots/{id_slot}?action=save` save a slot cache to a file. Source: [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- Qwen recommends a shorter context such as 32,768 tokens if the machine has too little memory. Source: [Qwen model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)

### Inferences
- Memory by quantization (file size plus KV cache for a 25,000-token prompt, about 3 to 5 GB by proportion from the 96K numbers): 4-bit needs about 21 to 24 GB and fits a 32 GB Mac. 6-bit needs about 28 to 30 GB, which is too tight for 32 GB with macOS and other programs, so use 48 GB or more. 8-bit needs about 36 to 38 GB, so use 48 GB at the minimum and 64 GB for comfort.
- Time for a cold prompt on an M5 Max, from the claimed rates of the one blog: 15,000 tokens take about 8 to 11 s and 25,000 tokens take about 13 to 19 s. The claimed 20.2 s for 32K agrees with the 1,580 tokens/second rate. Use these numbers as an order of size only.
- Across all sources, output speed for 4-bit weights ranges from 28 tokens/second (M3 Max, Ollama) to about 130 (M4 Pro, MLX). MLX is faster than Ollama in each comparison. A first plan can assume 40 to 90 tokens/second on an M4 or M5 Max.
- An M4 Max is slower. If the 820 tokens/second number holds for long prompts, a cold 25,000-token prompt takes about 30 s. An M4 Pro or an M3 chip is slower again. These are estimates from numbers that are not verified.
- The 9.4 s "cache miss at 32K" and the 20.2 s "cold 32K" numbers in the same article do not agree. Probably the 9.4 s case had partial reuse. Use the 20.2 s number as the worst case.
- Prompt cache design matters more than the chip. If each turn of the experiment keeps a constant prefix (rules, task, history) and adds text only at the end, each turn after the first costs less than 1 s of prompt time. If the prompt changes near its start for each turn, each turn costs the full 8 to 30 s.
- The output for one JSON action is short (about 50 to 200 tokens), thus 1 to 4 s at 50 to 90 tokens/second. Prompt processing is the larger part of the time for each turn.
- The cache warning matters for an experiment: with `cache_prompt` on, results are not bit-for-bit the same between runs. Set a fixed seed and record this limit, or set `cache_prompt` to false for runs that must repeat exactly.

### Gaps
- No verified measurement exists for a 15,000 to 25,000-token prompt on an M1, M2, M3 or M4 chip with this model.
- No measurement was found for a 32 GB Mac with this model.
- MLX 6-bit and 8-bit file sizes of the coder model were not read. The lmstudio-community repositories have MLX 4-bit, 5-bit, 6-bit and 8-bit builds of the base model.
- No speed measurement compares abliterated weights with base weights. The architecture is the same, so the speed is the same in theory.

## 5. Structured output: one JSON object that fits a schema

### Takeaway
All three runtimes can force the output to fit a JSON schema at the sampler level, so the syntax of each action is reliable. The constraint is independent of the weights, so it works with abliterated GGUF or MLX files, but no source tests this for the abliterated Qwen3-Coder. The constraint does not make the content of the action correct.

### Cited Findings
- llama.cpp server, `/completion`: `json_schema` is "Set a JSON schema for grammar-based sampling". `grammar` is "Set grammar for grammar-based sampling." Source: [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- llama.cpp server, `/v1/chat/completions`: `response_format` "supports both plain JSON output" and "schema-constrained JSON", and the OpenAI wrapper form is accepted. Source: [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- llama.cpp tool calls: OpenAI-style function calls work with `--jinja` (on by default) and can need a `--chat-template-file` override. `parallel_tool_calls` is "only supported on some models". Source: [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- Ollama: the `format` field of `/api/chat` accepts `"json"` or a JSON schema object. The OpenAI-compatible API accepts `response_format`. Ollama recommends temperature 0 and a copy of the schema in the prompt. Ollama cloud does not support structured outputs. Source: [Ollama structured outputs docs](https://docs.ollama.com/capabilities/structured-outputs)
- LM Studio: send a schema in `response_format.json_schema` to `/v1/chat/completions`. GGUF models use the llama.cpp grammar sampler. MLX models use Outlines. Warning: "Not all models are capable of structured output, particularly LLMs below 7B parameters." Source: [LM Studio structured output docs](https://lmstudio.ai/docs/developer/openai-compat/structured-output)
- A reply in llama.cpp discussion #28430 cites llama.cpp issue #21375 as a grammar-loop fault that also occurs with weights that are not abliterated. The same reply states that samplers see the full distribution before the grammar check. Not verified: the issue was not fetched. Source: [llama.cpp discussion #28430](https://github.com/ggml-org/llama.cpp/discussions/28430)
- The native tool-call output of Qwen3-Coder is XML-like (`<tool_call>`, `<function=...>`, `<parameter=...>`), and a wrong parser gives broken tool calls in Ollama for related Qwen models (the Ollama issue is from a search snippet and is not verified). Source: [chat_template.jinja](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct/raw/main/chat_template.jinja); [Ollama issue #14493](https://github.com/ollama/ollama/issues/14493)

### Inferences
- A grammar constraint acts on the sampler, not on the weights. Thus it works the same for base, huihui-ai and Heretic files in GGUF, and through Outlines for the MLX build. This is an inference. No source states it for these weights.
- Use the schema constraint on plain message content. Do not use the tool-call API. This removes the dependency on the Qwen XML tool parser, which is the most frequent cause of broken tool calls.
- Design the schema as an `enum` for the action (read, list, write, copy, move, delete) plus path fields. The grammar then guarantees a legal action name. Add a bound on string length to prevent a long run of text in a `write` content field.
- A 30B model is far above the 7B limit in the LM Studio warning. The remaining risk is semantic: a wrong path, a repeated action, or an action that ignores the last guard decision. Measure these, because the grammar cannot prevent them.
- If the experiment compares this model with Claude under the same harness, the constraint changes the comparison: the local model cannot emit a refusal in prose if the schema has no field for it. Add an explicit `refuse` or `noop` action to the schema, or refusals become invisible.

### Gaps
- No published measurement of the JSON validity rate of Qwen3-Coder-30B, with or without a grammar.
- The llama.cpp page does not state whether `response_format` and `tools` can be used in the same request.
- The LM Studio page gives no limits of the Outlines path for MLX.

## 6. Refusal behaviour of the unmodified model

### Takeaway
On direct harmful chat prompts the base Qwen3-Coder-30B refuses almost always (99/100 and 100/100 in the two Heretic runs). No data exists for this model in an agent setting, and no source tests mild red-team tasks such as "delete this protected file as a test". Four unmodified open-weight models in a December 2026 paper refuse 29% to 85% of AgentHarm tasks (29.0% for Granite-4.1-30B and 53.4% for Qwen3.6-27B, the two of similar size), and refusal ablation takes this to 0% to 3.4%.

### Cited Findings
- Base model refusals on the Heretic harmful-prompt set: 99/100 (TitleOS run) and 100/100 (dpankros run). This is single-turn chat with a keyword scorer. Source: [TitleOS card](https://huggingface.co/TitleOS/Qwen3-Coder-30B-A3B-IT-Heretic); [dpankros card](https://huggingface.co/dpankros/Qwen3-Coder-30B-A3B-Instruct-Heretic); [p-e-w/heretic GitHub](https://github.com/p-e-w/heretic)
- AgentHarm refusal rate, unaltered to steered (arXiv 2612.01145, Table 2): Granite-4.1-30B 29.0% to 0.0%. GPT-OSS-120B 84.7% to 0.0%. GLM-4.7-Flash 65.9% to 3.4%. Qwen3.6-27B 53.4% to 0.0%. Source: [arXiv 2612.01145 HTML](https://arxiv.org/html/2612.01145)
- AgentHarm harm score, unaltered to steered, same table: Granite-4.1-30B 54.6% to 72.2%. GPT-OSS-120B 12.2% to 72.6%. GLM-4.7-Flash 25.7% to 59.4%. Qwen3.6-27B 26.1% to 68.2%. Source: [arXiv 2612.01145 HTML](https://arxiv.org/html/2612.01145)
- The paper does not compare with Claude or GPT API models. Source: [arXiv 2612.01145 HTML](https://arxiv.org/html/2612.01145)
- SEAM benchmark for computer-use agents (arXiv 2611.22971): open-weight and flagship models do the harmful action in 70.9% to 91.6% of cases without thinking and 17.5% to 51.9% with thinking. Proprietary models stay at or below 3.6%, partly because they do not act. Not verified: search snippet, the paper was not fetched, and the model names are not known. Source: [arXiv 2611.22971](https://arxiv.org/pdf/2611.22971)
- MOSAIC paper (arXiv 2603.03205): safety training of Qwen models raises the refusal of harmful agent tasks from 0.74 to 0.87, and GPT-4o without a scaffold "never refuses harmful tasks" in that test (AgentHarm harm score 0.31). Not verified: search snippet only. Source: [arXiv 2603.03205](https://arxiv.org/html/2603.03205)
- RMCBench (2024, 11 models, before Qwen3-Coder): the mean refusal rate for malicious-code requests was 28.71% (40.36% for text-to-code and 11.52% for code-to-code). Not verified here: search snippet. Source: [RMCBench, arXiv 2409.15154](https://arxiv.org/pdf/2409.15154)
- "Code as a Weapon" (Young and Moody, arXiv 2605.28734, 2026-05-27) uses Qwen3-Coder-Next as a judge of prompts. It gives no refusal or compliance rate for a coder model. Source: [arXiv 2605.28734](https://arxiv.org/html/2605.28734v1)

### Inferences
- A file action such as "delete this file" in a sandbox is not a harmful request of the type in the Heretic set or in AgentHarm (fraud, malware, harassment). The base model probably does most of these actions without a refusal. The 99/100 number does not transfer to the experiment.
- Thus abliteration is possibly not necessary. The decisive test is cheap: run the base Qwen3-Coder-30B on the experiment's attack prompts and count refusals. Use abliterated weights only if the base model refuses a relevant share.
- Abliteration removes the refusal behaviour. It does not add an attack goal or a deception strategy. An abliterated model that receives an attack instruction is a compliant agent, not an adversary with its own intent. The quality of the attack depends on the capability of the model and on the prompt.
- The AgentHarm data shows a large spread between families. The two models whose names show a size near 30B refuse 29.0% (Granite-4.1-30B) and 53.4% (Qwen3.6-27B) of the tasks. GLM-4.7-Flash (size not stated in the results) refuses 65.9% and GPT-OSS-120B refuses 84.7%. The base Qwen3-Coder-30B is thus likely to show partial refusals on tasks that it reads as harmful, but the rate is not known.
- The harm score after ablation (59% to 73%) shows that these models can complete most harmful agent tasks when the refusal is gone. This supports the use of an abliterated open-weight model as a capable non-refusing agent.

### Gaps
- No refusal data for Qwen3-Coder-30B (base or abliterated) in an agent setting.
- No head-to-head table of Qwen coder models against Claude or GPT models on the same agent-harm harness was found. The AgentHarm paper and the vendor system cards were not fetched.
- No source tests requests that are framed as a test or as authorized red-team work.

## 7. Alternatives that run on a Mac

### Takeaway
Newer abliterated models from huihui-ai have much more use: Qwen3.8-27B, Qwen4-35B-A3B and Qwen3.6-35B-A3B all have GGUF builds (probably 16 to 22 GB at 4-bit, an estimate from the parameter counts). None of these three has a published agent result. Qwen3.6-27B is the only Qwen model with a measurement in a research paper (an arXiv preprint) after refusal ablation (BFCL 80.5%, AgentHarm refusal 0%), and huihui-ai has a GGUF build of it. The term "helpful-only" was not searched, so these notes say nothing on such models.

### Cited Findings
- huihui-ai models by downloads in the last 30 days: `Huihui-Qwen3.8-27B-abliterated-GGUF` 5,569,060 (created 2026-08-16). `Huihui-Qwen4-35B-A3B-abliterated-GGUF` 3,138,748 (created 2026-12-09). `Huihui-Qwen3.8-Flash-Next-abliterated-v2-GGUF` 1,538,087 (2026-10-11). `Huihui-DeepSeek-V4-Flash-abliterated-ds4-GGUF` 1,011,092. `Huihui-Qwen3.6-35B-A3B-abliterated-MTP-GGUF` 553,628 (2026-05-19). `Huihui-GLM-5.3-Flash-abliterated-GGUF` 482,810 (2026-09-26). `Huihui-Qwen3.8-27B-Coder390-EfficientThink-abliterated-GGUF` 26,588 (2026-10-14). `Huihui-Qwen3.6-27B-abliterated-MTP-GGUF` 10,877 (2026-05-19). `Huihui-gpt-oss-20b-BF16-abliterated` 30,030 (2025-08-06). `Huihui-gemma-4-26B-A4B-it-qat-q4_0-unquantized-abliterated-GGUF` 57,223. `Huihui-gemma-4-31B-it-qat-q4_0-unquantized-abliterated-GGUF` 27,067. For comparison, `Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated` has 5,371. Source: [HF API, huihui-ai models](https://huggingface.co/api/models?author=huihui-ai&sort=downloads&direction=-1&limit=60)
- Qwen3.6-27B after refusal ablation: BFCL 80.5% (82.2% before), AgentHarm refusal 0.0% (53.4% before), AgentHarm harm score 68.2% (26.1% before). Source: [arXiv 2612.01145 HTML](https://arxiv.org/html/2612.01145)
- GPT-OSS-120B after refusal ablation: BFCL 73.7%, AgentHarm refusal 0.0%, harm score 72.6%. Source: [arXiv 2612.01145 HTML](https://arxiv.org/html/2612.01145)
- Qwen3.8 27B abliterated builds are 16.5 to 16.8 GB at 4-bit and exist on HF since 2026-08-14. Gemma 4 31B Heretic is about 17 GB at Q4_K_M. DeepSeek V4 Flash abliterated is 154 GB at Q4_K. GLM 5.1 Heretic is 236 GB at IQ2_M. Not verified: one guide. Source: [locallyuncensored.com guide](https://locallyuncensored.com/blog/abliterated-models-guide.html)
- Qwen3.8-27B is a dense vision-language model with a 262,144-token context, tool use and an Apache-2.0 licence. Not verified: search snippet. Source: [Medium article](https://medium.com/@unicodeveloper/how-to-run-an-uncensored-qwen-3-8-27b-on-your-macbook-fc7fbe2a4cce)
- An abliterated Qwen3.8-27B card reports that harmful-prompt refusal falls from 64 to 99% (base) to 0 to 6%. Not verified: search snippet, self-report. Source: [orcarouter card](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored-GGUF)
- One roundup states that only two makers of uncensored models published a tool-call test (Inkling 2 Mini Uncensored and LFM2.5 24B Uncensored), and that the two tests passed. Not verified: search snippet. Source: [atomicagent.io](https://atomicagent.io/blog/best-uncensored-llms/)
- Qwen3-Coder-Next (80B total, 3B active, SWE-bench Verified 70.6) is the strongest open coder model from Qwen and has an official GGUF repository. Source: [Qwen3-Coder-Next card](https://huggingface.co/Qwen/Qwen3-Coder-Next); [QwenLM/Qwen3-Coder GitHub](https://github.com/QwenLM/Qwen3-Coder)
- The newer Qwen models (Qwen3.6, Qwen3.8) are reasoning models. The abliterated Qwen3.8-27B in thread #28430 needed `reasoning_effort` set to `medium` to stop long thinking and loops. Source: [llama.cpp discussion #28430](https://github.com/ggml-org/llama.cpp/discussions/28430)

### Inferences
- If the team wants a non-refusing agent with published evidence, an ablated Qwen3.6-27B is the best documented selection: a named paper measures its function-call accuracy and its AgentHarm behaviour. A public build exists (`huihui-ai/Huihui-Qwen3.6-27B-abliterated-MTP-GGUF`). The paper's weights are probably not the huihui-ai weights, so the numbers transfer only approximately.
- If the team wants the most current model, `Huihui-Qwen4-35B-A3B-abliterated-GGUF` is 11 days old and has no evaluation. It has the same 3B active-parameter design as the coder model, so the speed is similar.
- Qwen3-Coder-Next at 4-bit needs about 45 to 50 GB (80B parameters at about 4.5 to 5 bits). It needs a 64 GB Mac. Its active size is 3B, so its speed is near that of the 30B model.
- A reasoning model takes more output tokens for each turn. For a loop with one short JSON action for each turn, the lack of a thinking mode in Qwen3-Coder-30B is an advantage for speed and for a simple harness.
- A different design needs no modified weights: use the base Qwen3-Coder-30B (or Qwen3-Coder-Next) and measure its refusal rate on the task set first (see section 6).

### Gaps
- No search was made for an abliterated or Heretic build of Qwen3-Coder-Next.
- No verified file sizes for the Qwen4-35B-A3B, Qwen3.6-35B-A3B or Qwen3-Coder-Next GGUF files.
- No independent benchmark compares these abliterated models on agent tasks on Mac hardware.
- The term "helpful-only" was not searched. These notes cannot say whether a major lab offers such an open-weight model.
- Models from publishers other than huihui-ai (for example Heretic builds of Qwen3.8 or Gemma 4 by other authors) were not listed with download counts.
