from bson import ObjectId


def serialize_mongo_document(document: dict) -> dict:
    serialized = document.copy()
    serialized["_id"] = str(serialized.get("_id"))
    return serialized


def parse_object_id(product_id: str) -> ObjectId:
    return ObjectId(product_id)
