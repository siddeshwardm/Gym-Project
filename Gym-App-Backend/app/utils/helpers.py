from bson import ObjectId


def convert_objectid_to_str(document):
    """
    Convert MongoDB ObjectId fields to strings for Pydantic compatibility.

    Args:
        document: MongoDB document dictionary

    Returns:
        Document with ObjectId fields converted to strings
    """
    if not document:
        return document

    # Convert _id if it exists
    if "_id" in document and isinstance(document["_id"], ObjectId):
        document["id"] = str(document["_id"])
        del document["_id"]

    # Convert assigned_trainer if it exists
    if "assigned_trainer" in document and isinstance(document["assigned_trainer"], ObjectId):
        document["assigned_trainer"] = str(document["assigned_trainer"])

    # Convert member_id if it exists
    if "member_id" in document and isinstance(document["member_id"], ObjectId):
        document["member_id"] = str(document["member_id"])

    # Convert trainer_id if it exists
    if "trainer_id" in document and isinstance(document["trainer_id"], ObjectId):
        document["trainer_id"] = str(document["trainer_id"])

    # Convert routine_id if it exists
    if "routine_id" in document and isinstance(document["routine_id"], ObjectId):
        document["routine_id"] = str(document["routine_id"])

    # Convert workout_id if it exists
    if "workout_id" in document and isinstance(document["workout_id"], ObjectId):
        document["workout_id"] = str(document["workout_id"])

    return document