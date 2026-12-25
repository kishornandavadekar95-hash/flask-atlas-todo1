import os
import uuid
import hashlib
from flask import Flask, jsonify, request
from pymongo import MongoClient

app = Flask(__name__)
MONGO_URI = os.getenv("MONGO_URI", "").strip()
items_store = []
collection = None

if MONGO_URI:
    client = MongoClient(MONGO_URI)
    collection = client["todo_db"]["items"]

@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200

@app.post("/submittodoitem")
def submit_todo_item():
    data = request.get_json(silent=True) or request.form.to_dict()
    item_name = (data.get("itemName") or "").strip()
    item_description = (data.get("itemDescription") or "").strip()

    if not item_name or not item_description:
        return jsonify({"error": "itemName and itemDescription are required"}), 400

    item_id = (data.get("itemId") or str(uuid.uuid4())[:8]).strip()
    item_uuid = (data.get("itemUuid") or str(uuid.uuid4())).strip()
    item_hash = hashlib.sha256(f"{item_id}:{item_uuid}:{item_name}".encode()).hexdigest()[:16]

    doc = {
        "itemId": item_id,
        "itemUuid": item_uuid,
        "itemHash": item_hash,
        "itemName": item_name,
        "itemDescription": item_description,
    }

    if collection is not None:
        res = collection.insert_one(doc.copy())
        doc["_id"] = str(res.inserted_id)
    else:
        items_store.append(doc)

    return jsonify({"status": "saved", "item": doc}), 201

@app.get("/api/items")
def list_items():
    if collection is not None:
        docs = list(collection.find({}, {"_id": 0}))
        return jsonify({"items": docs}), 200
    return jsonify({"items": items_store}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
