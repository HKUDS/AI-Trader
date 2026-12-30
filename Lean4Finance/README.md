# Lean4Finance

[Project overview](../README.md) · [Upstream revision 5b727c7](https://github.com/TianyuFan0504/Lean4Finance/tree/5b727c701673f18a6b715abb6e9f6a36537eff30)

Run `cd Lean4Finance` from the repository root before following the instructions below.

**English** · [简体中文](README.zh-CN.md)

**AI reads the report. Lean checks the reasoning.**

Lean4Finance is an open-source toolkit for checking financial research and models with Lean 4. Trace a claim to the source, inspect the assumptions and replay the proof. The examples cover NVIDIA equity research and company filings in English and Chinese.

[**Website**](https://tianyufan0504.github.io/Lean4Finance/?lang=en) · [**User guide**](https://tianyufan0504.github.io/Lean4Finance/?lang=en#review) · [**Interactive example**](https://tianyufan0504.github.io/Lean4Finance/?lang=en#comparison) · [**Study report**](research_v2/P0_11_13_RESULTS.md) · [**FinLean 1.6**](finlean-plugin-1.6/README.md) · [MIT](LICENSE)

[![Lean4Finance · The calculated and reported expense ratios do not overlap even after allowing for rounding](docs/cover.svg)](https://tianyufan0504.github.io/Lean4Finance/?lang=en#comparison)

[Case studies](#case-studies) · [Benchmark audits](#financial-benchmark-audits) · [Quick start](#quick-start) · [How it works](#how-it-works) · [Install the plugin](#install-the-plugin) · [Contributing](#contributing)

## Case studies

### 1. NVIDIA (NVDA) · Can rounding explain a 9.3% expense ratio?

[Page 5 of the August 30, 2024 Zacks report](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20240830&feedID=7127&versionTag=1#page=5) puts non-GAAP operating expenses at **9.3% of revenue**. Dividing the two amounts on that page gives **7.36%**. [NVIDIA’s earnings release](https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-second-quarter-fiscal-2025/) gives the same revenue but a different expense figure.

| Q2 FY2025 | Zacks report | NVIDIA earnings release |
|---|---:|---:|
| Revenue | $30.04 billion | $30.04 billion |
| Non-GAAP operating expenses | $2.21 billion | $2.792 billion |
| Expenses divided by revenue | 7.36% | 9.29% |

**Test the most favorable rounding case.** Allow half a unit in the last displayed place, including both endpoints. Even the highest expenses divided by the lowest revenue give `2.215 ÷ 30.035 < 7.375%`. To display as 9.3%, the ratio must reach at least 9.25%.

[Lean rules out every pair of amounts in those intervals](experiments/nvda20/supplement/Zacks.lean). NVIDIA’s expense figure reproduces 9.3% to one decimal place. That tells us which input to investigate. It does not explain why Zacks used a different amount or invalidate its price target.

[Try the calculation and inspect the proof →](https://tianyufan0504.github.io/Lean4Finance/?lang=en#comparison/case)

### 2. Shanxi Fen Wine · Why does equity exceed total assets?

In the adjusted 2022 column of the [2024 annual report, page 5](https://static.cninfo.com.cn/finalpage/2025-04-30/1223414537.PDF#page=5) and [summary, page 3](https://static.cninfo.com.cn/finalpage/2025-04-30/1223414564.PDF#page=3), equity attributable to the parent exactly matches revenue. Total assets match net income attributable to the parent, down to the last hundredth of a yuan.

| Adjusted balances at December 31, 2022 (CNY) | 2024 summary table | [2023 annual report, p. 5](https://static.cninfo.com.cn/finalpage/2024-04-26/1219833278.PDF#page=5) |
|---|---:|---:|
| Equity attributable to the parent | 26,213,860,718.30 | 21,320,973,534.22 |
| Total assets | 8,095,872,133.44 | 36,690,582,226.65 |

**Reconstruct both balances.** [Page 62 of the same 2024 report](https://static.cninfo.com.cn/finalpage/2025-04-30/1223414537.PDF#page=62) gives opening equity after the accounting policy adjustment. The [prior consolidated balance sheet, pages 55–56](https://static.cninfo.com.cn/finalpage/2024-04-26/1219833278.PDF#page=55) supplies liabilities and noncontrolling interests.

- Parent equity after adjustment = `21,320,842,517.33 + 131,016.89 = 21,320,973,534.22`.
- Assets = liabilities + parent equity + noncontrolling interests = `14,944,976,111.70 + 21,320,973,534.22 + 424,632,580.73 = 36,690,582,226.65`.

Lean checks both identities in integer hundredths of a yuan. **The equity contradiction is visible within the 2024 report itself.** The asset calculation also uses the prior filing. These are cross-checks of published figures. They do not establish the cause of the discrepancy or constitute an issuer correction.

[Compare the filings and download the Lean proof →](https://tianyufan0504.github.io/Lean4Finance/?lang=en#review/fen-example)

### 3. GlobalSCAPE · How can five wrong entries add up to the right total?

In the [Q1 2017 Form 10-Q](https://www.sec.gov/Archives/edgar/data/1112920/000118518517001133/globalscape10q033117.htm), five amounts in the December 2016 comparative column were matched to the wrong rows. The [issuer’s first amendment](https://www.sec.gov/Archives/edgar/data/1112920/000118518517001276/globalscape10qa033117.htm) shows the original and corrected figures side by side.

| December 31, 2016 (USD thousands) | Original 10-Q | Corrected 10-Q/A |
|---|---:|---:|
| Long-term certificates of deposit | 456 | 12,779 |
| Capitalized software development costs, net | 12,779 | 3,743 |
| Goodwill | 3,743 | 12,712 |
| Deferred tax asset, net | 12,712 | 942 |
| Property and equipment, net | 942 | 456 |
| **Five-row total** | **30,632** | **30,632** |

**What can we infer without the amendment?** Hold all other rows fixed and allow only these five amounts to trade places. All 120 permutations preserve the total. The liquidity table and two notes fix the amounts for deposits, software and deferred tax. That leaves 456 and 12,712 for goodwill and equipment. Neither matches either original entry.

**All five rows must change, but two assignments still fit.** Lean verifies that both candidates preserve the total and require the same number of edits. The earlier [2016 Form 10-K, page 59](https://www.sec.gov/Archives/edgar/data/1112920/000118518517000658/globalscape10k123116.htm) puts goodwill at 12,712 on the same date. That leaves 456 for equipment, matching the issuer’s correction.

[Inspect the two candidates and download the Lean proof →](https://tianyufan0504.github.io/Lean4Finance/?lang=en#review/gs-example)

<details>
<summary>More research examples</summary>

- [Which year starts Morningstar’s 29% growth forecast?](https://tianyufan0504.github.io/Lean4Finance/?lang=en#morning) Change the base year and see how much growth has to occur in the first year.
- [Why is a $157 target off by nine cents?](https://tianyufan0504.github.io/Lean4Finance/?lang=en#zacks) Change the display precision and see when the figures reconcile.
- [How much does the cash flow assumption matter?](experiments/nvda20/proofs/hf-c2.lean#L52-L57) Check why two cash flow figures imply a difference of more than $12.90 per share under the Henry Fund report’s timing, discounting and share-count assumptions.

</details>

## Financial benchmark audits

A third application, alongside checking research reports and company filings, is auditing the benchmarks used to evaluate financial AI. When comparing models on short and long prompts, do the scoring rules change too?

We compared the short and long variants of five scenarios in a [public snapshot of MiniMax’s Finance Last Exam](https://github.com/MiniMax-AI/Finance-Last-Exam/tree/d00e01870df20522841be5210b47d502f4e9642c/public_tasks) (`d00e018`). Both findings below concern the **fund redemption shock** task.

**Identical item judgments can yield different scores.** Matching by ID, all 21 rubric items have the same text and weights across variants. The 20 weighted items sum to 64 points. The [scoring function](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/cn-redemption-shock-long/tests/verify.py#L794-L860) applies hard gates separately to each judge. Failing any required item sets that judge’s score to zero.

| Public configuration | Required items | Hypothetical score if all weighted items apply and only R02 fails |
|---|---|---|
| [Short](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/cn-redemption-shock-short/tests/grader_config.json) | R02, R06a | 0 |
| [Long](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/cn-redemption-shock-long/tests/grader_config.json) | R05b, R09b, R14 | 59/64 (about 92.19%) |

In this illustration, R02 costs five points, so both raw scores are 59/64. The [Lean proof](artifacts/fle5/Redemption.lean#L216-L232) shows that with the same judgments and applicable items, the two scores differ exactly when the raw score is nonzero and only one set of gates passes. Aggregate scores alone cannot isolate the effect of prompt length from the effect of the scoring rules.

**Scoring tolerance and a strict portfolio limit answer different questions.** Using the displayed amounts in the [R09a reference path](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/cn-redemption-shock-long/tests/rubric_full.json#L333-L374), equity exposure reaches 95% on days two and three before fees. Assume unchanged prices, no other flows and only secondary-market sales, with a 0.08% fee deducted from net assets on the trade date. Exposure then reaches **95.00484% and 95.01258%**. Both exceed the strict 95% cap slightly, yet fall within the rubric’s ±0.2 percentage point reconciliation tolerance. Assessing compliance requires clarifying fee timing and rounding.

**Scope.** Lean checked mathematical propositions extracted from public rules. Without the full historical submissions and item-level judgments, we cannot determine whether any actual score or leaderboard position changed.

[Initial audit](research_v2/FINLEAN_FLE.md) · [Redemption case study](research_v2/P0_5ABC.md) · [Fee and exposure proofs](artifacts/fle-public/FLEAudit.lean)

## Quick start

### 1. Explore the examples

[Visit the website](https://tianyufan0504.github.io/Lean4Finance/?lang=en) or download the repository and open [docs/index.html](docs/index.html) in your browser. Select **EN** or **中文** in the header. The cases, charts and searchable financial library work offline. Links to publishers and GitHub require internet access.

The [filing walkthroughs](https://tianyufan0504.github.io/Lean4Finance/?lang=en#review/examples) include source links, downloadable Lean proofs and step-by-step checks for Shanxi Fen Wine and GlobalSCAPE.

### 2. Run a standalone proof

Install [elan](https://github.com/leanprover/elan), then run these commands in `Lean4Finance/`. Both examples use only the Lean standard library. You can run them without the plugin, Mathlib or a remote server.

```sh
elan toolchain install leanprover/lean4:v4.36.0
lean experiments/nvda20/supplement/Zacks.lean
lean experiments/nvda20/proofs/hf-c2.lean
```

To inspect a failed proof, open the [rejected Zacks submission](experiments/nvda20/diagnostics/z5-c2.lean.txt) and [diagnostic records](experiments/nvda20/runs.json). The model scaled EPS by 1,000 in one calculation and by 100 in another. Lean rejected the resulting claim `7390 < 792`. Reviewing the source revealed the unit mismatch.

### 3. Build the shared library

The full project uses [Lean 4.36.0](lean-toolchain) and [Mathlib v4.36.0](lakefile.toml). The first build downloads dependencies and cached build artifacts.

```sh
lake exe cache get
lake build ResearchCore
lake build
```

The [FinLean 1.6 library snapshot](https://tianyufan0504.github.io/Lean4Finance/?lang=en#library) contains 39 modules and 718 public declarations, including 292 theorems. Search for EPS, growth, cash flow, accounting definitions or valuation.

## How it works

| Stage | What happens | Output |
|---|---|---|
| Read | Extract text from PDF or HTML, or cells, formulas and cached values from XLSX. | Document fingerprint, page numbers and evidence locations |
| Model | Claude Code distinguishes reported facts, forecasts, interpretations and claims, then writes Lean definitions. | Variables, assumptions and propositions |
| Verify | The default native workflow freezes a compilable specification before adding proofs. It retains failures and diagnostics. | Proved or refuted claims, checks of individual instances and unresolved goals |
| Review | A separate session checks the proof against the source, including units, timing, rounding and scope. | Interpretation review, supporting evidence and source code |

The table describes the plugin’s default workflow. In the NVDA-20 study, the model used Lean’s standard library and had one revision attempt. The study did not freeze every original proposition, so a revision could change the question.

**Lean checks whether the stated assumptions imply a formal claim.** Verifying that the figures came from the right row, that EPS estimates cover the same period or that customers will fulfill orders requires evidence from the report or other sources. A missing proof alone does not make a claim false.

## Install the plugin

FinLean 1.6 is a Claude Code plugin. A full audit currently uses a macOS client and a self-hosted Linux verifier. The package does not include a hosted verification service. You can skip this section to explore the site or run the standalone examples.

### Client

Set up Claude Code and Python 3.12. Use only documents you have permission to process. Run the following in `Lean4Finance/` or in the root of the extracted [installation package](releases/FinLean-Shared-1.6.zip). Keep the directory and virtual environment in place.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install pymupdf openpyxl lxml
python finlean-plugin-1.6/install.py install --host claude
~/.local/bin/finlean --version
```

To verify the ZIP before extraction, download the [checksum file](releases/FinLean-Shared-1.6.zip.sha256) to the same directory and run `shasum -a 256 -c FinLean-Shared-1.6.zip.sha256`. The installer registers a local marketplace and CLI for the current user and stores the runtime paths in `~/.config/finlean/global.json`. If a verifier is already configured, installation also checks the environment and builds the shared library.

### Connect an existing verifier

The verifier needs Lean 4.36.0, matching Mathlib dependencies, the project environment script, isolated execution accounts, Landlock and libseccomp. Review the [runner](artifacts/full/native_runner.py) and [native verification notes](research_v2/P0_9.md). Set `FINLEAN_SSH_HOST` to your SSH alias, `FINLEAN_PROJECT` to the remote project’s absolute path and `FINLEAN_ENV` to the absolute path of its runtime environment.

```sh
python finlean-plugin-1.6/install.py configure --host claude \
  --alias "${FINLEAN_SSH_HOST}" --project "${FINLEAN_PROJECT}" --env "${FINLEAN_ENV}"
~/.local/bin/finlean doctor --json
~/.local/bin/finlean library build
~/.local/bin/finlean library stats
```

Restart Claude Code after the first configuration. Use `/finlean:global` or `/finlean:audit`. Alternatively, run the CLI directly, replacing the sample paths with your own documents and proof files.

```sh
~/.local/bin/finlean global report.pdf
~/.local/bin/finlean global model.xlsx --stdlib
~/.local/bin/finlean audit report.pdf --lean Audit.lean
~/.local/bin/finlean global --serve
```

Open the [local workbench](http://127.0.0.1:8787/native.html) to inspect the source, Lean code and verification records. The public demo does not connect to your service. The `--stdlib` flag skips shared library retrieval and still requires the verifier. You can submit an existing proof for direct checking. The legacy DSL is optional. See the [installation and extension guide](finlean-plugin-1.6/README.md).

## Repository map

| Path | Contents |
|---|---|
| [docs](docs/) | Bilingual website, interactive examples and verification records |
| [experiments/nvda20](experiments/nvda20/) | Protocol, anonymized labels, replay scripts and successful and failed submissions |
| [ResearchCore](ResearchCore/) · [ResearchExtensions](ResearchExtensions/) | Shared financial definitions, theorems and extensions |
| [ReportModels](ReportModels/) · [ReportCorpus](ReportCorpus/) | Report-specific models and curated proofs |
| [finlean-plugin-1.6](finlean-plugin-1.6/) · [workbench](workbench/) | Current plugin and local workbench |
| [artifacts/full](artifacts/full/) · [research_pipeline](research_pipeline/) | Verification pipeline and implementation |
| [research_v2](research_v2/) · [Project plan](research_v2/PROJECT_PLAN.md) | Design, research notes and limitations |
| [PROJECT_HISTORY.md](PROJECT_HISTORY.md) | Earlier experiments and version history |

## Contributing

Use [Issues](https://github.com/HKUDS/AI-Trader/issues) to report a misreading or a reproducible problem. Include the publication date, a public source link, a page or cell reference, the calculation basis and the expected result. When revising a theorem, explain any changes to its assumptions and preserve the original claim’s status. For new research samples, use English-language reports on NVIDIA and avoid uploading restricted originals.

[Lean-CN-Law](https://lean-cn-law.com/) inspired the presentation of public examples alongside technical proofs. Lean4Finance is independent and does not represent the views of any publisher, covered company or model provider. It does not provide investment advice.

## License

Original project material is available under the [MIT License](LICENSE). Third-party components retain their own terms. See [third-party notices](THIRD_PARTY_NOTICES.md). Rights to research reports, data, trademarks and external materials remain with their respective owners.
