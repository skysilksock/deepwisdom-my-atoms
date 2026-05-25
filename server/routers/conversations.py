from fastapi import APIRouter, Header, HTTPException
from database import get_db, dict_from_row
from models import ConversationCreate, ConversationUpdate, ConversationResponse
from typing import List

router = APIRouter(prefix="/api/conversations", tags=["conversations"])

@router.get("", response_model=List[ConversationResponse])
def list_conversations(x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()
    rows = db.execute(
        "SELECT * FROM conversations WHERE user_id = ? ORDER BY updated_at DESC",
        (x_user_id,)
    ).fetchall()
    db.close()
    return [dict_from_row(r) for r in rows]

@router.post("", response_model=ConversationResponse)
def create_conversation(req: ConversationCreate, x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()
    db.execute(
        "INSERT INTO conversations (user_id, title) VALUES (?, ?)",
        (x_user_id, req.title or "")
    )
    db.commit()
    row = db.execute("SELECT * FROM conversations WHERE id = last_insert_rowid()").fetchone()
    db.close()
    return dict_from_row(row)

@router.put("/{conv_id}", response_model=ConversationResponse)
def update_conversation(conv_id: int, req: ConversationUpdate, x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()
    row = db.execute("SELECT * FROM conversations WHERE id = ? AND user_id = ?", (conv_id, x_user_id)).fetchone()
    if not row:
        db.close()
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.execute(
        "UPDATE conversations SET title = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (req.title, conv_id)
    )
    db.commit()
    row = db.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,)).fetchone()
    db.close()
    return dict_from_row(row)

@router.delete("/{conv_id}")
def delete_conversation(conv_id: int, x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()
    row = db.execute("SELECT * FROM conversations WHERE id = ? AND user_id = ?", (conv_id, x_user_id)).fetchone()
    if not row:
        db.close()
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
    db.commit()
    db.close()
    return {"ok": True}
