"""
TrueSeva Chat Session & Message Persistence Module
Handles MongoDB Atlas persistence for:
- chat_sessions: { session_id, user_id, title, active_flow, active_state, context_slots, offered_options, created_at, updated_at }
- chat_messages: { session_id, user_id, role, display_text, spoken_text, detected_language, metadata, timestamp }
- RAG grounding over past turns and confirmed citizen applications/bookings
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from .database import db, applications_collection

# In-memory fallbacks when MongoDB is offline
_in_memory_chat_sessions: Dict[str, Dict[str, Any]] = {}
_in_memory_chat_messages: List[Dict[str, Any]] = []

def get_chat_sessions_col():
    if db is not None:
        return db["chat_sessions"]
    return None

def get_chat_messages_col():
    if db is not None:
        return db["chat_messages"]
    return None

def create_chat_session(user_id: Optional[str] = None, title: str = "New Chat", session_id: Optional[str] = None) -> Dict[str, Any]:
    """Creates and persists a fresh chat session in MongoDB Atlas."""
    sid = session_id or f"session_{uuid.uuid4().hex[:12]}"
    now_iso = datetime.now(timezone.utc).isoformat()
    record = {
        "session_id": sid,
        "user_id": user_id or "anonymous",
        "title": title,
        "active_flow": None,
        "active_state": "INIT",
        "context_slots": {},
        "offered_options": [],
        "created_at": now_iso,
        "updated_at": now_iso
    }

    col = get_chat_sessions_col()
    if col is not None:
        try:
            col.update_one(
                {"session_id": sid},
                {"$setOnInsert": record},
                upsert=True
            )
            print(f"[MongoDB] Chat session created: {sid} for user: {user_id}")
            return record
        except Exception as e:
            print(f"[MongoDB] Error creating chat session: {e}")

    _in_memory_chat_sessions[sid] = record
    return record

def get_chat_session(session_id: str) -> Optional[Dict[str, Any]]:
    """Fetches session metadata, active flow state, slots, and offered options."""
    col = get_chat_sessions_col()
    if col is not None:
        try:
            doc = col.find_one({"session_id": session_id})
            if doc:
                doc["_id"] = str(doc["_id"])
                return doc
        except Exception as e:
            print(f"[MongoDB] Error getting chat session: {e}")

    return _in_memory_chat_sessions.get(session_id)

def update_chat_session(session_id: str, updates: Dict[str, Any]) -> bool:
    """Updates active flow, slots, offered options, title, and timestamp."""
    updates["updated_at"] = datetime.now(timezone.utc).isoformat()
    col = get_chat_sessions_col()
    if col is not None:
        try:
            col.update_one(
                {"session_id": session_id},
                {"$set": updates},
                upsert=True
            )
            return True
        except Exception as e:
            print(f"[MongoDB] Error updating chat session: {e}")

    if session_id in _in_memory_chat_sessions:
        _in_memory_chat_sessions[session_id].update(updates)
    else:
        _in_memory_chat_sessions[session_id] = {
            "session_id": session_id,
            "created_at": updates["updated_at"],
            **updates
        }
    return True

def get_user_chat_sessions(user_id: str, limit: int = 30) -> List[Dict[str, Any]]:
    """Retrieves list of previous chat sessions for a specific user, sorted newest first."""
    if not user_id:
        return []

    col = get_chat_sessions_col()
    if col is not None:
        try:
            cursor = col.find(
                {"user_id": user_id}
            ).sort("updated_at", -1).limit(limit)
            results = []
            for doc in cursor:
                doc["_id"] = str(doc["_id"])
                results.append(doc)
            return results
        except Exception as e:
            print(f"[MongoDB] Error fetching user sessions: {e}")

    user_sessions = [s for s in _in_memory_chat_sessions.values() if s.get("user_id") == user_id]
    user_sessions.sort(key=lambda s: s.get("updated_at", ""), reverse=True)
    return user_sessions[:limit]

def save_chat_message(
    session_id: str,
    role: str,
    display_text: str,
    spoken_text: str,
    detected_language: str = "en",
    metadata: Optional[Dict[str, Any]] = None,
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """Appends a conversation message to chat_messages collection in MongoDB Atlas."""
    now_iso = datetime.now(timezone.utc).isoformat()
    msg = {
        "session_id": session_id,
        "user_id": user_id or "anonymous",
        "role": role,
        "display_text": display_text,
        "spoken_text": spoken_text,
        "detected_language": detected_language,
        "metadata": metadata or {},
        "timestamp": now_iso
    }

    col = get_chat_messages_col()
    if col is not None:
        try:
            res = col.insert_one(msg.copy())
            msg["_id"] = str(res.inserted_id)
            return msg
        except Exception as e:
            print(f"[MongoDB] Error saving chat message: {e}")

    _in_memory_chat_messages.append(msg)
    return msg

def get_session_messages(session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieves full conversation history of a given session in chronological order."""
    col = get_chat_messages_col()
    if col is not None:
        try:
            cursor = col.find(
                {"session_id": session_id}
            ).sort("timestamp", 1).limit(limit)
            msgs = []
            for doc in cursor:
                doc["_id"] = str(doc["_id"])
                msgs.append(doc)
            return msgs
        except Exception as e:
            print(f"[MongoDB] Error fetching session messages: {e}")

    session_msgs = [m for m in _in_memory_chat_messages if m.get("session_id") == session_id]
    session_msgs.sort(key=lambda m: m.get("timestamp", ""))
    return session_msgs[-limit:]

def retrieve_user_context_rag(
    user_id: Optional[str],
    current_query: str,
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    RAG Grounding: Retrieves conversation context from:
    1. Current session's recent messages (last 15 turns)
    2. Active session state (flow, slots, offered options)
    3. Past user messages across previous sessions (cross-session recall)
    4. Past verified bookings & applications from MongoDB Atlas
    """
    context: Dict[str, Any] = {
        "recent_messages": [],
        "past_bookings": [],
        "past_user_facts": [],
        "session_state": {}
    }

    # 1. Recent session messages (short-term conversation memory - last 15 turns)
    if session_id:
        sess = get_chat_session(session_id)
        if sess:
            context["session_state"] = {
                "active_flow": sess.get("active_flow"),
                "active_state": sess.get("active_state"),
                "context_slots": sess.get("context_slots", {}),
                "offered_options": sess.get("offered_options", [])
            }
        messages = get_session_messages(session_id, limit=15)
        context["recent_messages"] = [
            {"role": m.get("role"), "text": m.get("display_text") or m.get("spoken_text")}
            for m in messages
        ]

    # 2. Past applications / confirmed bookings for this user (long-term memory)
    if user_id and user_id != "anonymous" and applications_collection is not None:
        try:
            cursor = applications_collection.find(
                {"status": {"$in": ["SUBMITTED", "CONFIRMED", "PAID"]}}
            ).sort("timestamp", -1).limit(5)
            for doc in cursor:
                context["past_bookings"].append({
                    "form_type": doc.get("form_type"),
                    "application_number": doc.get("application_number") or doc.get("pnr"),
                    "details": {
                        "source": doc.get("source"),
                        "destination": doc.get("destination"),
                        "train_name": doc.get("train_name"),
                        "consumer_number": doc.get("consumer_number"),
                        "board_name": doc.get("board_name")
                    }
                })
        except Exception as e:
            print(f"[MongoDB] RAG past bookings warning: {e}")

    # 3. Cross-session recall: Past user messages from other sessions for the same user
    if user_id and user_id != "anonymous":
        col_msgs = get_chat_messages_col()
        if col_msgs is not None:
            try:
                query_filter = {
                    "user_id": user_id,
                    "session_id": {"$ne": session_id} if session_id else {"$exists": True}
                }
                cursor = col_msgs.find(query_filter).sort("timestamp", -1).limit(12)
                for doc in cursor:
                    txt = doc.get("display_text") or doc.get("spoken_text") or ""
                    if txt:
                        context["past_user_facts"].append({
                            "session_id": doc.get("session_id"),
                            "role": doc.get("role"),
                            "text": txt,
                            "timestamp": doc.get("timestamp")
                        })
            except Exception as e:
                print(f"[MongoDB] RAG past user messages warning: {e}")
        else:
            for m in reversed(_in_memory_chat_messages):
                if m.get("user_id") == user_id and m.get("session_id") != session_id:
                    txt = m.get("display_text") or m.get("spoken_text") or ""
                    if txt:
                        context["past_user_facts"].append({
                            "session_id": m.get("session_id"),
                            "role": m.get("role"),
                            "text": txt,
                            "timestamp": m.get("timestamp")
                        })
                    if len(context["past_user_facts"]) >= 10:
                        break

    return context
