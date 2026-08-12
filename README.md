# Legal Document Analyzer — Contract Clause Risk Analyzer

Extracts entities and clauses from legal PDF contracts, classifies clause
types (Termination, Indemnity, Confidentiality, Payment, Liability,
Governing Law), flags high-risk language, and stores results in MongoDB.

## 1. Setup

```bash
# Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy's English model (one-time)
python -m spacy download en_core_web_sm
```

## 2. Install MongoDB

- **Local:** install MongoDB Community Server from mongodb.com and run it
  (default connects to `mongodb://localhost:27017/`).
- **Cloud (easier):** create a free cluster on MongoDB Atlas, get your
  connection string, and paste it into `MONGO_URI` in `src/db.py`.

## 3. Get real contract data (CUAD dataset)

Download the CUAD dataset (500+ real, annotated contracts) from:
https://www.atticusprojectai.org/cuad
Unzip a few sample PDFs into the `data/` folder to test with real
documents instead of made-up text.

## 4. Run the app

```bash
streamlit run app.py
```

Upload a contract PDF in the browser, and you'll see:
- Extracted entities (parties, durations, money amounts, governing law)
- Clauses classified by type
- High-risk clauses highlighted in red
- Option to save results to MongoDB and search past contracts

## 5. Evaluate your model (for your resume metric)

1. Open `data/labeled_test_set.csv` — it already has 7 example rows.
2. Add 15-20 more paragraphs from real CUAD contracts, and manually
   label their true clause type(s).
3. Run:
   ```bash
   cd src
   python evaluate.py
   ```
   This prints Precision, Recall, and F1-score — the real number you
   can put on your resume, e.g. "Achieved 0.85 F1-score in clause
   classification across a hand-labeled test set of 25 contracts."

## Project Structure

```
legal-doc-analyzer/
├── app.py                     # Streamlit UI (main entry point)
├── requirements.txt
├── data/
│   └── labeled_test_set.csv   # for evaluation
├── src/
│   ├── pdf_extractor.py       # PDF -> raw text
│   ├── preprocessor.py        # cleaning, sentence/paragraph splitting
│   ├── ner_extractor.py       # spaCy custom entity extraction
│   ├── clause_extractor.py    # rule-based clause classification + risk flags
│   ├── db.py                  # MongoDB read/write
│   └── evaluate.py            # precision/recall/F1 scoring
```

## Resume bullet points you can now honestly write

- Built an NLP pipeline using spaCy with custom entity recognition
  (EntityRuler) to extract parties, durations, and monetary clauses from
  unstructured legal contracts.
- Designed a rule-based clause classification system covering 6 clause
  types (Termination, Indemnity, Confidentiality, Payment, Liability,
  Governing Law), achieving [YOUR F1 SCORE] on a hand-labeled test set.
- Stored structured contract data in MongoDB with query support for
  clause-type search and high-risk clause filtering.
- Built an interactive Streamlit app for uploading contracts and
  visually flagging high-risk clauses in real time.
