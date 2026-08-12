"""
ner_extractor.py
-----------------
Extracts named entities from legal text using spaCy.

Why this matters for the resume: this is where you move from "called
IBM Watson's API" to "built a custom NLP entity extraction layer" —
spaCy's base model gives you people/orgs/dates for free, and the
EntityRuler below adds legal-specific patterns (money, durations,
governing law) that a generic model won't catch out of the box.
"""

import spacy
from spacy.pipeline import EntityRuler

_nlp = None  # cached model, loaded once


def load_model():
    """
    Loads spaCy's English model once and attaches a custom EntityRuler
    with legal-specific patterns. Cached in _nlp so repeated calls don't
    reload the model (which is slow).
    """
    global _nlp
    if _nlp is not None:
        return _nlp

    nlp = spacy.load("en_core_web_sm")

    # Add legal-specific pattern matching BEFORE the default NER component
    ruler = nlp.add_pipe("entity_ruler", before="ner")
    patterns = [
        {"label": "DURATION", "pattern": [{"LIKE_NUM": True}, {"LOWER": {"IN": ["day", "days", "month", "months", "year", "years"]}}]},
        {"label": "MONEY_CLAUSE", "pattern": [{"TEXT": "$"}, {"LIKE_NUM": True}]},
        {"label": "GOVERNING_LAW", "pattern": [{"LOWER": "governing"}, {"LOWER": "law"}]},
        {"label": "PARTY_ROLE", "pattern": [{"LOWER": {"IN": ["lessor", "lessee", "licensor", "licensee", "vendor", "purchaser"]}}]},
    ]
    ruler.add_patterns(patterns)

    _nlp = nlp
    return _nlp


def extract_entities(text: str) -> list:
    """
    Runs the loaded spaCy pipeline on a chunk of contract text and
    returns a list of entities found, each as a dict with type + value.

    Returns something like:
    [
        {"text": "Acme Corp", "label": "ORG"},
        {"text": "30 days", "label": "DURATION"},
        {"text": "$50,000", "label": "MONEY_CLAUSE"},
    ]
    """
    nlp = load_model()
    doc = nlp(text)

    entities = []
    for ent in doc.ents:
        entities.append({"text": ent.text, "label": ent.label_})
    return entities


if __name__ == "__main__":
    sample = (
        "This Agreement is entered into between Acme Corp (the Lessor) and "
        "Beta LLC (the Lessee). The Lessee shall pay $50,000 within 30 days. "
        "Governing Law: State of New York."
    )
    for e in extract_entities(sample):
        print(e)
