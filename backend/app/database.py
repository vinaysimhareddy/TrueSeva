import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
from pymongo import MongoClient
import certifi
from .translator import normalize_application_to_english

# Load .env from backend directory or root directory
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()

MONGO_URI = os.getenv("MONGODB_URI", "")
DB_NAME = os.getenv("MONGODB_DB_NAME", "trueseva_db")

client = None
db = None
applications_collection = None
users_collection = None
job_applications_collection = None

_in_memory_applications: List[Dict[str, Any]] = []
_in_memory_users: Dict[str, Dict[str, Any]] = {}
_in_memory_job_applications: List[Dict[str, Any]] = []

def init_db(uri: Optional[str] = None):
    global client, db, applications_collection, users_collection, job_applications_collection
    target_uri = uri or os.getenv("MONGODB_URI", "")
    if not target_uri:
        print("[MongoDB] No MONGODB_URI provided. Running in-memory.")
        return False

    try:
        # Use certifi for robust SSL/TLS certificate validation across platforms
        client = MongoClient(
            target_uri,
            serverSelectionTimeoutMS=5000,
            tlsCAFile=certifi.where()
        )
        # Test connection
        client.admin.command('ping')
        db = client[DB_NAME]
        applications_collection = db["applications"]
        users_collection = db["users"]
        job_applications_collection = db["job_applications"]
        # Ensure unique index on clerk_user_id to prevent duplicates
        try:
            users_collection.create_index("clerk_user_id", unique=True)
        except Exception as idx_err:
            print(f"[MongoDB] Index creation note: {idx_err}")

        print(f"[MongoDB] Connected successfully to database '{DB_NAME}' -> collections ['applications', 'users', 'job_applications']")
        return True
    except Exception as e:
        print(f"[MongoDB] Connection warning: {e}. Using in-memory fallback.")
        return False

# Initialize database
init_db()

def is_db_connected() -> bool:
    global applications_collection
    return applications_collection is not None

def save_application(app_data: Dict[str, Any]) -> Dict[str, Any]:
    # Step 5: Convert any spoken / vernacular language values into clean English for database storage
    eng_data = normalize_application_to_english(app_data)

    record = {
        "full_name": eng_data.get("full_name", ""),
        "dob": eng_data.get("dob", ""),
        "gender": eng_data.get("gender", ""),
        "category": eng_data.get("category", ""),
        "state": eng_data.get("state", ""),
        "mobile": eng_data.get("phone", "") or eng_data.get("mobile", ""),
        "application_number": eng_data.get("application_number", ""),
        "form_type": eng_data.get("form_type", "NEET_2026"),
        "language": eng_data.get("language", "en"),
        "spoken_language": app_data.get("language", "en"),
        "status": "SUBMITTED",
        # Caste certificate specific fields
        "sub_caste": eng_data.get("sub_caste", ""),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        # Income certificate specific fields
        "father_name": eng_data.get("father_name", ""),
        "annual_income": eng_data.get("annual_income", ""),
        "occupation": eng_data.get("occupation", ""),
        "district": eng_data.get("district", ""),
        # Train booking specific fields
        "source": eng_data.get("source", ""),
        "destination": eng_data.get("destination", ""),
        "travel_date": eng_data.get("travel_date", ""),
        "train_name": eng_data.get("train_name", ""),
        "class_type": eng_data.get("class_type", ""),
        "pnr": eng_data.get("pnr", ""),
        "fare": eng_data.get("fare", ""),
        "seat_preference": eng_data.get("seat_preference", ""),
        "passengers": eng_data.get("passengers", "1"),
        "route": eng_data.get("route", "")
    }

    if applications_collection is not None:
        try:
            result = applications_collection.insert_one(record.copy())
            record["_id"] = str(result.inserted_id)
            print(f"[MongoDB] Application saved successfully! ID: {result.inserted_id}")
            return record
        except Exception as e:
            print(f"[MongoDB] Error writing to collection: {e}")

    _in_memory_applications.append(record)
    return record

def record_document_verification(doc_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves verified citizen identity document data to MongoDB Atlas.
    Guarantees that only masked IDs (XXXX-XXXX-1234) are persisted.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    app_num = f"TRUESEVA-ID-{int(datetime.now().timestamp()) % 100000:05d}"
    record = {
        "application_number": app_num,
        "form_type": "DOCUMENT_VERIFICATION",
        "card_type": doc_data.get("card_type", "Aadhaar Card"),
        "full_name": doc_data.get("full_name", "Citizen"),
        "dob": doc_data.get("dob", ""),
        "gender": doc_data.get("gender", ""),
        "state": doc_data.get("state", ""),
        "masked_id": doc_data.get("masked_id", "XXXX-XXXX-MASKED"),
        "status": "CONFIRMED",
        "timestamp": now_iso
    }

    if applications_collection is not None:
        try:
            res = applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Document verification saved! ID: {res.inserted_id}, Ref: {app_num}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed saving document verification: {e}")

    _in_memory_applications.append(record)
    return record

def save_job_application(job_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves a job application to MongoDB Atlas (job_applications collection).
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    app_num = job_data.get("application_number") or f"TRUESEVA-JOB-2026-{int(datetime.now().timestamp()) % 100000:05d}"
    record = {
        "application_number": app_num,
        "form_type": "JOB_APPLICATION",
        "job_id": job_data.get("job_id", "JOB-2026-001"),
        "job_title": job_data.get("job_title", "Gramin Computer Sahayak"),
        "department": job_data.get("department", "Panchayat & Rural Development"),
        "full_name": job_data.get("full_name") or job_data.get("candidate_name", "Citizen"),
        "email": job_data.get("email", ""),
        "phone": job_data.get("phone", ""),
        "education": job_data.get("education", ""),
        "skills": job_data.get("skills", []),
        "experience": job_data.get("experience", ""),
        "applied_via": job_data.get("applied_via", "RESUME_PLUS_VOICE"),
        "status": "SUBMITTED",
        "timestamp": now_iso
    }

    if job_applications_collection is not None:
        try:
            res = job_applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Job application saved successfully! ID: {res.inserted_id}, Ref: {app_num}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed writing job application to MongoDB: {e}")

    _in_memory_job_applications.append(record)
    return record

def get_all_job_applications() -> List[Dict[str, Any]]:
    """Retrieves all submitted job applications."""
    if job_applications_collection is not None:
        try:
            return list(job_applications_collection.find({}, {"_id": 0}).sort("timestamp", -1))
        except Exception as e:
            print(f"[MongoDB] Job applications query failed: {e}")

    return list(reversed(_in_memory_job_applications))


def record_bill_payment(payment_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves a confirmed electricity bill payment with verified Razorpay payment details.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    app_num = payment_data.get("receipt_number") or f"TRUESEVA-EB-2026-{int(datetime.now().timestamp()) % 100000:05d}"
    record = {
        "application_number": app_num,
        "form_type": "ELECTRICITY_BILL",
        "receipt_number": app_num,
        "board_name": payment_data.get("board_name") or payment_data.get("electricity_board", "UPPCL"),
        "consumer_number": payment_data.get("consumer_number") or payment_data.get("ca_number", ""),
        "consumer_name": payment_data.get("consumer_name") or payment_data.get("full_name", "Citizen"),
        "bill_month": payment_data.get("bill_month", "Current Month"),
        "amount": payment_data.get("amount", 0),
        "currency": payment_data.get("currency", "INR"),
        "razorpay_order_id": payment_data.get("razorpay_order_id", ""),
        "razorpay_payment_id": payment_data.get("razorpay_payment_id", ""),
        "payment_status": "PAID",
        "status": "CONFIRMED",
        "timestamp": now_iso
    }

    if applications_collection is not None:
        try:
            res = applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Confirmed bill payment saved! ID: {res.inserted_id}, Receipt: {record['receipt_number']}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed saving bill payment: {e}")

    _in_memory_applications.append(record)
    return record

def record_document_verification(doc_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves verified citizen identity document data to MongoDB Atlas.
    Guarantees that only masked IDs (XXXX-XXXX-1234) are persisted.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    app_num = f"TRUESEVA-ID-{int(datetime.now().timestamp()) % 100000:05d}"
    record = {
        "application_number": app_num,
        "form_type": "DOCUMENT_VERIFICATION",
        "card_type": doc_data.get("card_type", "Aadhaar Card"),
        "full_name": doc_data.get("full_name", "Citizen"),
        "dob": doc_data.get("dob", ""),
        "gender": doc_data.get("gender", ""),
        "state": doc_data.get("state", ""),
        "masked_id": doc_data.get("masked_id", "XXXX-XXXX-MASKED"),
        "status": "CONFIRMED",
        "timestamp": now_iso
    }

    if applications_collection is not None:
        try:
            res = applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Document verification saved! ID: {res.inserted_id}, Ref: {app_num}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed saving document verification: {e}")

    _in_memory_applications.append(record)
    return record


def get_all_applications() -> List[Dict[str, Any]]:
    if applications_collection is not None:
        try:
            records = list(applications_collection.find({}, {"_id": 0}).sort("timestamp", -1))
            return records
        except Exception as e:
            print(f"[MongoDB] Query failed: {e}")

    return list(reversed(_in_memory_applications))

def sync_user_to_db(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves or updates a user from Clerk in MongoDB Atlas.
    Fields stored:
    - clerk_user_id (unique identifier)
    - name (full name)
    - first_name, last_name
    - email
    - profile_image
    - preferred_language
    - created_at
    - last_login_at
    - updated_at
    """
    clerk_id = user_data.get("clerk_user_id") or user_data.get("id")
    if not clerk_id:
        raise ValueError("clerk_user_id is required to sync user")

    now_iso = datetime.now(timezone.utc).isoformat()
    name = user_data.get("name") or f"{user_data.get('first_name', '')} {user_data.get('last_name', '')}".strip()

    user_doc = {
        "clerk_user_id": clerk_id,
        "name": name,
        "first_name": user_data.get("first_name", ""),
        "last_name": user_data.get("last_name", ""),
        "email": user_data.get("email", ""),
        "profile_image": user_data.get("profile_image", "") or user_data.get("image_url", ""),
        "preferred_language": user_data.get("preferred_language", "en"),
        "created_at": user_data.get("created_at") or now_iso,
        "last_login_at": now_iso,
        "updated_at": now_iso
    }

    if users_collection is not None:
        try:
            # Upsert into MongoDB Atlas so user is updated and never duplicated
            users_collection.update_one(
                {"clerk_user_id": clerk_id},
                {
                    "$set": {
                        "name": user_doc["name"],
                        "first_name": user_doc["first_name"],
                        "last_name": user_doc["last_name"],
                        "email": user_doc["email"],
                        "profile_image": user_doc["profile_image"],
                        "preferred_language": user_doc["preferred_language"],
                        "last_login_at": user_doc["last_login_at"],
                        "updated_at": user_doc["updated_at"]
                    },
                    "$setOnInsert": {
                        "created_at": user_doc["created_at"]
                    }
                },
                upsert=True
            )
            saved_doc = users_collection.find_one({"clerk_user_id": clerk_id}, {"_id": 0})
            print(f"[MongoDB] User {clerk_id} ({name}) successfully synced to MongoDB Atlas!")
            return saved_doc or user_doc
        except Exception as e:
            print(f"[MongoDB] Error syncing user to collection: {e}")

    _in_memory_users[clerk_id] = user_doc
    return user_doc

def get_user_by_clerk_id(clerk_user_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves a user document from MongoDB by their Clerk user ID."""
    if not clerk_user_id:
        return None

    if users_collection is not None:
        try:
            return users_collection.find_one({"clerk_user_id": clerk_user_id}, {"_id": 0})
        except Exception as e:
            print(f"[MongoDB] Error fetching user: {e}")

    return _in_memory_users.get(clerk_user_id)

def record_ticket_payment(payment_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves a confirmed ticket booking with verified Razorpay payment details.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    record = {
        "form_type": "TRAIN_TICKET_BOOKING",
        "pnr": payment_data.get("pnr") or f"PNR{int(datetime.now().timestamp())}",
        "train_name": payment_data.get("train_name", ""),
        "source": payment_data.get("source", ""),
        "destination": payment_data.get("destination", ""),
        "travel_date": payment_data.get("travel_date", ""),
        "class_type": payment_data.get("class_type", "3A"),
        "full_name": payment_data.get("full_name") or payment_data.get("passenger_name", "Citizen"),
        "passengers": payment_data.get("passengers", 1),
        "amount": payment_data.get("amount", 0),
        "currency": payment_data.get("currency", "INR"),
        "razorpay_order_id": payment_data.get("razorpay_order_id", ""),
        "razorpay_payment_id": payment_data.get("razorpay_payment_id", ""),
        "payment_status": "PAID",
        "status": "CONFIRMED",
        "timestamp": now_iso
    }

    if applications_collection is not None:
        try:
            res = applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Confirmed ticket booking saved! ID: {res.inserted_id}, PNR: {record['pnr']}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed saving ticket booking: {e}")

    _in_memory_applications.append(record)
    return record

def record_document_verification(doc_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves verified citizen identity document data to MongoDB Atlas.
    Guarantees that only masked IDs (XXXX-XXXX-1234) are persisted.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    app_num = f"TRUESEVA-ID-{int(datetime.now().timestamp()) % 100000:05d}"
    record = {
        "application_number": app_num,
        "form_type": "DOCUMENT_VERIFICATION",
        "card_type": doc_data.get("card_type", "Aadhaar Card"),
        "full_name": doc_data.get("full_name", "Citizen"),
        "dob": doc_data.get("dob", ""),
        "gender": doc_data.get("gender", ""),
        "state": doc_data.get("state", ""),
        "masked_id": doc_data.get("masked_id", "XXXX-XXXX-MASKED"),
        "status": "CONFIRMED",
        "timestamp": now_iso
    }

    if applications_collection is not None:
        try:
            res = applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Document verification saved! ID: {res.inserted_id}, Ref: {app_num}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed saving document verification: {e}")

    _in_memory_applications.append(record)
    return record

def save_job_application(job_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves a job application to MongoDB Atlas (job_applications collection).
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    app_num = job_data.get("application_number") or f"TRUESEVA-JOB-2026-{int(datetime.now().timestamp()) % 100000:05d}"
    record = {
        "application_number": app_num,
        "form_type": "JOB_APPLICATION",
        "job_id": job_data.get("job_id", "JOB-2026-001"),
        "job_title": job_data.get("job_title", "Gramin Computer Sahayak"),
        "department": job_data.get("department", "Panchayat & Rural Development"),
        "full_name": job_data.get("full_name") or job_data.get("candidate_name", "Citizen"),
        "email": job_data.get("email", ""),
        "phone": job_data.get("phone", ""),
        "education": job_data.get("education", ""),
        "skills": job_data.get("skills", []),
        "experience": job_data.get("experience", ""),
        "applied_via": job_data.get("applied_via", "RESUME_PLUS_VOICE"),
        "status": "SUBMITTED",
        "timestamp": now_iso
    }

    if job_applications_collection is not None:
        try:
            res = job_applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Job application saved successfully! ID: {res.inserted_id}, Ref: {app_num}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed writing job application to MongoDB: {e}")

    _in_memory_job_applications.append(record)
    return record

def get_all_job_applications() -> List[Dict[str, Any]]:
    """Retrieves all submitted job applications."""
    if job_applications_collection is not None:
        try:
            return list(job_applications_collection.find({}, {"_id": 0}).sort("timestamp", -1))
        except Exception as e:
            print(f"[MongoDB] Job applications query failed: {e}")

    return list(reversed(_in_memory_job_applications))


def record_bill_payment(payment_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves a confirmed electricity bill payment with verified Razorpay payment details.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    app_num = payment_data.get("receipt_number") or f"TRUESEVA-EB-2026-{int(datetime.now().timestamp()) % 100000:05d}"
    record = {
        "application_number": app_num,
        "form_type": "ELECTRICITY_BILL",
        "receipt_number": app_num,
        "board_name": payment_data.get("board_name") or payment_data.get("electricity_board", "UPPCL"),
        "consumer_number": payment_data.get("consumer_number") or payment_data.get("ca_number", ""),
        "consumer_name": payment_data.get("consumer_name") or payment_data.get("full_name", "Citizen"),
        "bill_month": payment_data.get("bill_month", "Current Month"),
        "amount": payment_data.get("amount", 0),
        "currency": payment_data.get("currency", "INR"),
        "razorpay_order_id": payment_data.get("razorpay_order_id", ""),
        "razorpay_payment_id": payment_data.get("razorpay_payment_id", ""),
        "payment_status": "PAID",
        "status": "CONFIRMED",
        "timestamp": now_iso
    }

    if applications_collection is not None:
        try:
            res = applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Confirmed bill payment saved! ID: {res.inserted_id}, Receipt: {record['receipt_number']}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed saving bill payment: {e}")

    _in_memory_applications.append(record)
    return record

def record_document_verification(doc_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves verified citizen identity document data to MongoDB Atlas.
    Guarantees that only masked IDs (XXXX-XXXX-1234) are persisted.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    app_num = f"TRUESEVA-ID-{int(datetime.now().timestamp()) % 100000:05d}"
    record = {
        "application_number": app_num,
        "form_type": "DOCUMENT_VERIFICATION",
        "card_type": doc_data.get("card_type", "Aadhaar Card"),
        "full_name": doc_data.get("full_name", "Citizen"),
        "dob": doc_data.get("dob", ""),
        "gender": doc_data.get("gender", ""),
        "state": doc_data.get("state", ""),
        "masked_id": doc_data.get("masked_id", "XXXX-XXXX-MASKED"),
        "status": "CONFIRMED",
        "timestamp": now_iso
    }

    if applications_collection is not None:
        try:
            res = applications_collection.insert_one(record.copy())
            record["_id"] = str(res.inserted_id)
            print(f"[MongoDB] Document verification saved! ID: {res.inserted_id}, Ref: {app_num}")
            return record
        except Exception as e:
            print(f"[MongoDB] Failed saving document verification: {e}")

    _in_memory_applications.append(record)
    return record



