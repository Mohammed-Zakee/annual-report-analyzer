import json
import os

from analyzer import BM25, ReportQA, chunk_pages, read_pages

HERE = os.path.dirname(__file__)
PDF = os.path.join(HERE, "..", "samples", "lanka_finserve_2026.pdf")
EVAL = os.path.join(HERE, "..", "samples", "eval_questions.json")


def test_pdf_reads_into_page_tagged_chunks():
    chunks = chunk_pages(read_pages(PDF))
    assert {c.page for c in chunks} == set(range(1, 7))
    assert all(len(c.text) <= 900 for c in chunks)


def test_bm25_prefers_exact_terms():
    idx = BM25(["the tier 1 capital ratio was high", "revenue grew strongly", "dividend per share"])
    assert idx.top("tier 1 capital", 1)[0][0] == 0
    assert idx.top("nothing matches xyz") == []


def test_retrieval_finds_the_right_page():
    qa = ReportQA.from_pdf(PDF, use_llm=False)
    items = json.load(open(EVAL))
    hits = sum(it["page"] in [c.page for c in qa.ask(it["q"]).sources[:3]] for it in items)
    assert hits / len(items) >= 0.9


def test_extractive_answers_cite_pages():
    qa = ReportQA.from_pdf(PDF, use_llm=False)
    a = qa.ask("What dividend per share did the board recommend?")
    assert "4.50" in a.text and a.pages[0] == 2


def test_unknown_question_says_so():
    qa = ReportQA.from_pdf(PDF, use_llm=False)
    assert "don't say" in qa.ask("zebra quantum telescope").text


def test_briefing_answers_come_from_the_right_section():
    from analyzer.qa import summary
    qa = ReportQA.from_pdf(PDF, use_llm=False)
    answers = dict(summary(qa))
    outlook = answers["What does management expect for next year?"]
    assert outlook.pages == [6] and "2027" in outlook.text
    risks = answers["What are the main risks the company highlights?"]
    assert risks.pages == [4] and "credit risk" in risks.text


def test_headings_are_not_glued_to_sentences():
    chunks = chunk_pages(read_pages(PDF))
    outlook = next(c for c in chunks if c.page == 6)
    assert outlook.text.startswith("Outlook. Management expects")


def test_light_stemming_matches_plural_and_verb_forms():
    from analyzer.retrieve import tokenize
    assert tokenize("Management expects risks") == tokenize("management expect risk")
    assert tokenize("14.2% ratio") == ["14.2", "ratio"]
