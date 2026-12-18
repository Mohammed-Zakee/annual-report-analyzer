# Annual Report Analyzer: Chat with a Company's Annual Report

[![Tests](https://github.com/Mohammed-Zakee/annual-report-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/Mohammed-Zakee/annual-report-analyzer/actions/workflows/tests.yml)

Upload an annual report PDF and ask questions in plain English: *"What was net profit and how did it change?"* or *"What are the main risks?"*. **Every answer cites the page it came from**, so you can check it in seconds.

It's a compact **retrieval-augmented generation (RAG)** system built for financial documents, with a measurable evaluation set and an offline mode that needs no API key.

```
$ python ask.py samples/lanka_finserve_2026.pdf "What was net profit?"
Net profit after tax was LKR 3.2 billion, compared with LKR 2.4 billion in 2025, an increase of 33%. [p. 3]
```

## Features

- **Page-cited answers.** Chunks never cross a page boundary, so every passage has exactly one page to cite.
- **BM25 retrieval written from scratch** (`analyzer/retrieve.py`). Exact-term matching works well on financial jargon such as "Tier 1 capital ratio" or "net interest income".
- **Two answer modes.** **Claude** writes a grounded answer from the retrieved passages, shows its calculations and refuses when the passages don't cover the question. The **extractive** fallback returns the best-matching sentences with page numbers, so it works offline.
- **One-click briefing.** Answers to the five questions an analyst asks first: revenue, profit, risks, dividend and outlook.
- **Evaluation built in.** A labelled question set checks both retrieval (is the right page in the top 3?) and the answer (does it contain the expected figure?).
- **Streamlit chat app** with PDF upload and an expandable source panel.

## How it works

```
PDF ─► pypdf text per page ─► clean (re-join hyphenation) ─► sentence-aligned chunks (tagged by page)
                                                                   │
question ─────────────────────────────────────────► BM25 top-k ◄───┘
                                                         │
                               ┌─────────────────────────┴───────────────────────┐
                      Claude (grounded, cites [p. N])              extractive fallback (best sentences + [p. N])
```

| File | Responsibility |
| --- | --- |
| `analyzer/ingest.py` | Reads the PDF, cleans the text and splits it into chunks of about 700 characters that stay within one page, with one sentence of overlap |
| `analyzer/retrieve.py` | Okapi BM25 (k1 = 1.5, b = 0.75) with a finance-aware tokenizer that keeps numbers such as `14.2` intact |
| `analyzer/qa.py` | `ReportQA`: retrieval, the Claude prompt with grounding rules, the extractive fallback and the briefing |
| `ask.py` | Command line: one question, `--summary` or `--eval` |
| `app.py` | Streamlit chat interface |
| `samples/` | A **fictional** annual report (`make_sample_report.py` builds the PDF) and a 10-question evaluation set |

## Evaluation

On the bundled sample report, with 10 labelled questions and the offline extractive mode:

| Check | Result |
| --- | --- |
| Correct page in the top 3 retrieved passages | **10 / 10** |
| Answer contains the expected figure | **10 / 10** |

```bash
python ask.py samples/lanka_finserve_2026.pdf --eval samples/eval_questions.json --offline
```

> The sample is short and clean, so these scores are an upper bound. Real annual reports have tables, multi-column layouts and hundreds of pages. Build a question set for a real report and run the same command to measure it.

## Getting started

```bash
git clone https://github.com/Mohammed-Zakee/annual-report-analyzer.git
cd annual-report-analyzer
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python ask.py samples/lanka_finserve_2026.pdf "What dividend did the board recommend?"
python ask.py path/to/real_annual_report.pdf --summary

export ANTHROPIC_API_KEY=sk-ant-...      # optional: grounded answers written by Claude
streamlit run app.py

python -m pytest -q
```

| Variable | Purpose |
| --- | --- |
| `ANTHROPIC_API_KEY` | Turns on Claude answers. Without it, the extractive mode is used |
| `ANTHROPIC_MODEL` | Optional. Defaults to `claude-sonnet-5-5` |

## Roadmap

- **Hybrid retrieval:** combine BM25 with embeddings and a cross-encoder re-ranker.
- **Table extraction:** many key numbers sit in financial-statement tables, which plain text extraction flattens.
- **Comparing years:** load two reports and ask *"how did margins change?"* across both.

## Tech

Python, pypdf, BM25 (implemented here), Claude API, Streamlit, ReportLab (sample generation), pytest.

## License

MIT, see [LICENSE](LICENSE). *Lanka FinServe PLC* and its figures are **fictional**.

---

Built by **Mohammed Zakee (Zakee Nowfal)**, AI undergraduate at SLIIT, working in Sri Lankan fintech · [Portfolio](https://mohammed-zakee.github.io/Portfolio/) · [LinkedIn](https://www.linkedin.com/in/mohammed-zakee/)
