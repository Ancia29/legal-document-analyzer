"""
db.py
------
Handles saving and querying processed contract data in MongoDB.

Install MongoDB locally, or use a free MongoDB Atlas cluster
(https://www.mongodb.com/cloud/atlas) and put your connection string
in the MONGO_URI variable below.
"""

from pymongo import MongoClient
from datetime import datetime

"""
Handles saving and querying processed contract data in MongoDB.

Use MongoDB Atlas and store the connection string in the MONGO_URI
environment variable. Do not put the MongoDB password directly in this file.
"""

import os
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "legal_doc_analyzer"

def get_collection():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    return db[COLLECTION_NAME]


def save_contract(filename: str, entities: list, clauses: list) -> str:
    """
    Saves a processed contract's extracted entities + clauses into MongoDB.
    Returns the inserted document's ID as a string.
    """
    collection = get_collection()
    document = {
        "filename": filename,
        "processed_at": datetime.utcnow(),
        "entities": entities,
        "clauses": clauses,
        "high_risk_clause_count": sum(1 for c in clauses if c["high_risk"]),
    }
    result = collection.insert_one(document)
    return str(result.inserted_id)


def get_all_contracts() -> list:
    """Returns all processed contracts, most recent first."""
    collection = get_collection()
    return list(collection.find().sort("processed_at", -1))


def search_by_clause_type(clause_type: str) -> list:
    """
    Finds all contracts that contain a given clause type,
    e.g. search_by_clause_type("Termination")
    """
    collection = get_collection()
    return list(collection.find({"clauses.clause_types": clause_type}))


def get_high_risk_contracts() -> list:
    """Returns contracts that have at least one high-risk clause."""
    collection = get_collection()
    return list(collection.find({"high_risk_clause_count": {"$gt": 0}}))
