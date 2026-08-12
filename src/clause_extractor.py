"""
clause_extractor.py
---------------------
Classifies contract paragraphs into clause types (termination, indemnity,
confidentiality, payment, liability) using keyword + regex rules.

This is the "risk flagging" logic — the part that makes this project more
than an entity extractor. In a real MNC setting this would be a trained
text classifier, but a well-designed rule-based system is a legitimate,
explainable first version and is very commonly shipped in production.
"""

import re

# Keyword patterns per clause type — expand these over time as you see
# more real contracts. Order matters: more specific types first.
CLAUSE_PATTERNS = {
    "Termination": [r"\btermination\b", r"\bterminate this agreement\b", r"\bnotice of termination\b"],
    "Indemnity": [r"\bindemnif(y|ication)\b", r"\bhold harmless\b"],
    "Confidentiality": [r"\bconfidential(ity)?\b", r"\bnon-disclosure\b", r"\bproprietary information\b"],
    "Payment": [r"\bpayment\b", r"\binvoice\b", r"\bfees? due\b", r"\bcompensation\b"],
    "Liability": [r"\bliabilit(y|ies)\b", r"\blimitation of liability\b"],
    "Governing Law": [r"\bgoverning law\b", r"\bjurisdiction\b", r"\bgoverned by\b.*\blaws?\b"],
}

# Simple risk levels — clauses like "unlimited liability" or "immediate
# termination" carry more business risk and should be flagged for review.
HIGH_RISK_MARKERS = [
    r"\bunlimited liability\b",
    r"\bimmediate(ly)? terminat",
    r"\bsole discretion\b",
    r"\bno refund\b",
    r"\bwithout notice\b",
]


def classify_clause(paragraph: str) -> list:
    """
    Returns a list of clause type labels that match this paragraph.
    A single paragraph can match more than one type (e.g. a paragraph
    can be about both Payment and Liability).
    """
    text = paragraph.lower()
    matched_types = []

    for clause_type, patterns in CLAUSE_PATTERNS.items():
        if any(re.search(p, text) for p in patterns):
            matched_types.append(clause_type)

    return matched_types


def flag_risk(paragraph: str) -> bool:
    """
    Returns True if the paragraph contains a high-risk phrase.
    Used by the Streamlit app to highlight risky clauses in red.
    """
    text = paragraph.lower()
    return any(re.search(p, text) for p in HIGH_RISK_MARKERS)


def analyze_paragraphs(paragraphs: list) -> list:
    """
    Runs classify_clause + flag_risk on a list of paragraphs and returns
    structured results ready to store in MongoDB or display in the UI.
    """
    results = []
    for para in paragraphs:
        types = classify_clause(para)
        if not types:
            continue  # skip paragraphs that aren't identifiable clauses
        results.append({
            "text": para,
            "clause_types": types,
            "high_risk": flag_risk(para),
        })
    return results
