"""Chat with an annual report:  streamlit run app.py"""
import os
import tempfile

import streamlit as st

from analyzer import ReportQA, summary

SAMPLE = os.path.join(os.path.dirname(__file__), "samples", "lanka_finserve_2026.pdf")

st.set_page_config(page_title="Annual Report Analyzer", page_icon="📊")
st.title("📊 Annual Report Analyzer")
st.caption("Upload a company's annual report and ask questions. Every answer cites the page it came from.")

with st.sidebar:
    up = st.file_uploader("Annual report (PDF)", type="pdf")
    st.caption("No file? The fictional *Lanka FinServe 2026* sample is loaded.")
    mode = "Claude" if os.environ.get("ANTHROPIC_API_KEY") else "extractive (set ANTHROPIC_API_KEY for Claude)"
    st.caption(f"Answer mode: {mode}")


@st.cache_resource(show_spinner="Reading and indexing the report…")
def load(path_or_bytes, name):
    if isinstance(path_or_bytes, bytes):
        f = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        f.write(path_or_bytes); f.close()
        return ReportQA.from_pdf(f.name)
    return ReportQA.from_pdf(path_or_bytes)


qa = load(up.getvalue(), up.name) if up else load(SAMPLE, "sample")
st.success(f"Indexed {len(qa.chunks)} passages from {up.name if up else 'the sample report'}.")

if st.button("Generate key-facts briefing"):
    for q, a in summary(qa):
        st.markdown(f"**{q}**\n\n{a.text}")

if "history" not in st.session_state:
    st.session_state.history = []
for role, text in st.session_state.history:
    st.chat_message(role).markdown(text)

if q := st.chat_input("e.g. What was net profit and how did it change?"):
    st.chat_message("user").markdown(q)
    a = qa.ask(q)
    with st.chat_message("assistant"):
        st.markdown(a.text)
        with st.expander("Sources"):
            for c in a.sources:
                st.markdown(f"**p. {c.page}**: {c.text}")
    st.session_state.history += [("user", q), ("assistant", a.text)]
