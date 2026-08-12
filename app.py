"""
app.py
-------
Streamlit UI for the Legal Document Analyzer.

Run with:  streamlit run app.py

Flow: Upload PDF -> extract text -> clean -> extract entities ->
classify clauses -> flag risky ones -> display results -> save to MongoDB.
"""

import streamlit as st
import sys
import os
import tempfile

sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from pdf_extractor import extract_text_from_pdf
from preprocessor import clean_text, split_into_paragraphs
from ner_extractor import extract_entities
from clause_extractor import analyze_paragraphs
from db import save_contract, get_high_risk_contracts, search_by_clause_type

st.set_page_config(page_title="Legal Document Analyzer", layout="wide")
st.title("📄 Legal Document Analyzer")
st.caption("Upload a contract PDF to extract entities, classify clauses, and flag risky terms.")

tab1, tab2 = st.tabs(["Analyze a Contract", "Search Past Contracts"])

with tab1:
    uploaded_file = st.file_uploader("Upload a contract PDF", type=["pdf"])

    if uploaded_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name

        with st.spinner("Extracting and analyzing document..."):
            raw_text = extract_text_from_pdf(tmp_path)
            cleaned = clean_text(raw_text)
            paragraphs = split_into_paragraphs(cleaned)

            entities = extract_entities(cleaned)
            clause_results = analyze_paragraphs(paragraphs)

        st.success(f"Processed {len(paragraphs)} paragraphs, found {len(entities)} entities.")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("Clauses Found")
            for clause in clause_results:
                if clause["high_risk"]:
                    st.markdown(f":red[**⚠ HIGH RISK — {', '.join(clause['clause_types'])}**]")
                    st.markdown(f":red[{clause['text']}]")
                else:
                    st.markdown(f"**{', '.join(clause['clause_types'])}**")
                    st.write(clause["text"])
                st.divider()

        with col2:
            st.subheader("Entities Detected")
            for ent in entities[:30]:  # cap display for readability
                st.write(f"`{ent['label']}` — {ent['text']}")

        if st.button("💾 Save to Database"):
            doc_id = save_contract(uploaded_file.name, entities, clause_results)
            st.success(f"Saved with ID: {doc_id}")

with tab2:
    st.subheader("Search by Clause Type")
    clause_type = st.selectbox(
        "Clause type",
        ["Termination", "Indemnity", "Confidentiality", "Payment", "Liability", "Governing Law"],
    )
    if st.button("Search"):
        results = search_by_clause_type(clause_type)
        st.write(f"Found {len(results)} contract(s) containing a '{clause_type}' clause.")
        for r in results:
            st.write(f"- {r['filename']} ({r['processed_at']})")

    st.subheader("High-Risk Contracts")
    if st.button("Show High-Risk Contracts"):
        risky = get_high_risk_contracts()
        st.write(f"Found {len(risky)} contract(s) with high-risk clauses.")
        for r in risky:
            st.write(f"- {r['filename']}: {r['high_risk_clause_count']} risky clause(s)")
