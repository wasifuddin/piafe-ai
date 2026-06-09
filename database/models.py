import json
import datetime
from bson.objectid import ObjectId
import bcrypt
from .db import get_connection

def create_user(username, password, security_answer=None):
    db = get_connection()
    if db.users.find_one({"username": username}):
        return False, "Username already exists."
    
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    db.users.insert_one({
        "username": username,
        "password": hashed,
        "security_answer": security_answer.lower() if security_answer else None,
        "created_at": datetime.datetime.utcnow()
    })
    return True, "User created successfully."

def authenticate_user(username, password):
    db = get_connection()
    user = db.users.find_one({"username": username})
    if user and bcrypt.checkpw(password.encode('utf-8'), user["password"]):
        return True, str(user["_id"])
    return False, None

def reset_password(username, security_answer, new_password):
    db = get_connection()
    user = db.users.find_one({"username": username})
    if user and user.get("security_answer") == security_answer.lower():
        hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        db.users.update_one({"_id": user["_id"]}, {"$set": {"password": hashed}})
        return True, "Password updated successfully."
    return False, "Invalid username or security answer."

def save_image(file_path: str, file_format: str, width: int, height: int, user_id: str) -> str:
    db = get_connection()
    doc = {
        "user_id": ObjectId(user_id),
        "file_path": file_path,
        "file_format": file_format,
        "width": width,
        "height": height,
        "status": "queued",
        "upload_date": datetime.datetime.utcnow()
    }
    result = db.images.insert_one(doc)
    return str(result.inserted_id)


def update_image_status(image_id: str, status: str):
    db = get_connection()
    db.images.update_one({"_id": ObjectId(image_id)}, {"$set": {"status": status}})


def get_recent_images(user_id: str, limit: int = 20):
    db = get_connection()
    images = list(db.images.find({"user_id": ObjectId(user_id)}).sort("upload_date", -1).limit(limit))
    
    results = []
    for img in images:
        img_id = img["_id"]
        classification = db.classifications.find_one({"image_id": img_id})
        features = db.features.find_one({"image_id": img_id})
        
        row = {
            "image_id": str(img_id),
            "file_path": img.get("file_path"),
            "file_format": img.get("file_format"),
            "width": img.get("width"),
            "height": img.get("height"),
            "status": img.get("status"),
            "upload_date": img.get("upload_date")
        }
        if classification:
            row["room_type"] = classification.get("room_type")
            row["confidence_score"] = classification.get("confidence_score")
        else:
            row["room_type"] = None
            row["confidence_score"] = None
            
        if features:
            row["flooring_type"] = features.get("flooring_type")
            row["lighting_quality"] = features.get("lighting_quality")
            row["window_present"] = features.get("window_present")
            row["property_condition"] = features.get("property_condition")
        else:
            row["flooring_type"] = None
            row["lighting_quality"] = None
            row["window_present"] = None
            row["property_condition"] = None
            
        results.append(row)
    return results


def save_classification(image_id: str, room_type: str, confidence: float,
                        all_scores: dict, model_id: int = 1):
    db = get_connection()
    doc = {
        "image_id": ObjectId(image_id),
        "model_id": model_id,
        "room_type": room_type,
        "confidence_score": confidence,
        "all_scores": all_scores,
        "classification_date": datetime.datetime.utcnow()
    }
    db.classifications.insert_one(doc)


def save_features(image_id: str, features: dict, model_id: int = 1):
    db = get_connection()
    doc = {
        "image_id": ObjectId(image_id),
        "model_id": model_id,
        "flooring_type": features["flooring"]["value"],
        "flooring_conf": features["flooring"]["confidence"],
        "lighting_quality": features["lighting"]["value"],
        "lighting_conf": features["lighting"]["confidence"],
        "window_present": features["window"]["value"],
        "window_conf": features["window"]["confidence"],
        "property_condition": features["condition"]["value"],
        "condition_conf": features["condition"]["confidence"],
        "feature_date": datetime.datetime.utcnow()
    }
    db.features.insert_one(doc)


def save_output(image_id: str, output_format: str, file_path: str):
    db = get_connection()
    doc = {
        "image_id": ObjectId(image_id),
        "output_format": output_format,
        "file_path": file_path,
        "generated_date": datetime.datetime.utcnow(),
        "export_status": "ready"
    }
    db.outputs.insert_one(doc)


def get_stats(user_id: str):
    db = get_connection()
    uid = ObjectId(user_id)
    
    total_images = db.images.count_documents({"user_id": uid, "status": "complete"})
    
    # Calculate avg confidence
    pipeline = [
        {"$lookup": {
            "from": "images",
            "localField": "image_id",
            "foreignField": "_id",
            "as": "image"
        }},
        {"$unwind": "$image"},
        {"$match": {"image.user_id": uid}},
        {"$group": {"_id": None, "avg_conf": {"$avg": "$confidence_score"}}}
    ]
    avg_res = list(db.classifications.aggregate(pipeline))
    avg_confidence = round(avg_res[0]["avg_conf"] * 100, 1) if avg_res else 0.0
    
    # Total outputs
    out_pipeline = [
        {"$lookup": {
            "from": "images",
            "localField": "image_id",
            "foreignField": "_id",
            "as": "image"
        }},
        {"$unwind": "$image"},
        {"$match": {"image.user_id": uid}},
        {"$count": "total"}
    ]
    out_res = list(db.outputs.aggregate(out_pipeline))
    total_outputs = out_res[0]["total"] if out_res else 0
    
    # Room distribution
    dist_pipeline = [
        {"$lookup": {
            "from": "images",
            "localField": "image_id",
            "foreignField": "_id",
            "as": "image"
        }},
        {"$unwind": "$image"},
        {"$match": {"image.user_id": uid}},
        {"$group": {"_id": "$room_type", "count": {"$sum": 1}}}
    ]
    dist_res = list(db.classifications.aggregate(dist_pipeline))
    room_distribution = {r["_id"]: r["count"] for r in dist_res}
    
    return {
        "total_images": total_images,
        "avg_confidence": avg_confidence,
        "total_outputs": total_outputs,
        "room_distribution": room_distribution
    }


def get_active_model():
    db = get_connection()
    model = db.model_versions.find_one({"is_active": 1}, sort=[("_id", -1)])
    if model:
        model["_id"] = str(model["_id"])
        return model
    return {}
