"""Ask questions about an annual report from the terminal.

    python ask.py samples/lanka_finserve_2026.pdf "What was net profit?"
    python ask.py report.pdf --summary          # briefing on the key questions
    python ask.py report.pdf --eval samples/eval_questions.json
"""
import argparse
import json

from analyzer import ReportQA, summary


def evaluate(qa: ReportQA, path: str):
    items = json.load(open(path, encoding="utf-8"))
    hit_page = hit_answer = 0
    for it in items:
        ans = qa.ask(it["q"])
        top_pages = [c.page for c in ans.sources[:3]]
        hit_page += it["page"] in top_pages
        hit_answer += it["expect"].lower() in ans.text.lower()
        print(f"{'✓' if it['expect'].lower() in ans.text.lower() else '✗'} {it['q']}\n   {ans.text}\n")
    n = len(items)
    print(f"Retrieval: correct page in top 3 for {hit_page}/{n} ({hit_page / n:.0%})")
    print(f"Answer contains the expected figure for {hit_answer}/{n} ({hit_answer / n:.0%})")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pdf")
    p.add_argument("question", nargs="?")
    p.add_argument("--summary", action="store_true")
    p.add_argument("--eval")
    p.add_argument("--offline", action="store_true", help="never call the API")
    args = p.parse_args()

    qa = ReportQA.from_pdf(args.pdf, use_llm=False if args.offline else None)
    print(f"{len(qa.chunks)} chunks indexed · answering with {'Claude' if qa.use_llm else 'extractive fallback'}\n")
    if args.eval:
        evaluate(qa, args.eval)
    elif args.summary:
        for q, a in summary(qa):
            print(f"Q: {q}\nA: {a.text}\n")
    elif args.question:
        a = qa.ask(args.question)
        print(a.text)
    else:
        p.error("give a question, --summary or --eval")


if __name__ == "__main__":
    main()
