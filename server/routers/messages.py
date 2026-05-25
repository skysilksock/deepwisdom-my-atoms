import json
import asyncio
from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import StreamingResponse
from database import get_db, dict_from_row
from models import ChatRequest, MessageResponse
from services.ai_service import build_messages, stream_chat, extract_html_blocks
from services.skill_service import parse_skill_command, list_skills
from typing import List

router = APIRouter(prefix="/api/conversations", tags=["messages"])

@router.get("/{conv_id}/messages", response_model=List[MessageResponse])
def get_messages(conv_id: int, x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()
    conv = db.execute("SELECT * FROM conversations WHERE id = ? AND user_id = ?", (conv_id, x_user_id)).fetchone()
    if not conv:
        db.close()
        raise HTTPException(status_code=404, detail="Conversation not found")
    rows = db.execute(
        "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC",
        (conv_id,)
    ).fetchall()
    db.close()
    return [dict_from_row(r) for r in rows]

@router.get("/{conv_id}/active-skill")
def get_active_skill(conv_id: int, x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()
    conv = db.execute("SELECT * FROM conversations WHERE id = ? AND user_id = ?", (conv_id, x_user_id)).fetchone()
    if not conv:
        db.close()
        raise HTTPException(status_code=404, detail="Conversation not found")
    conv_dict = dict_from_row(conv)
    db.close()
    return {"skill": conv_dict.get("active_skill", "")}

@router.post("/{conv_id}/chat")
async def chat(conv_id: int, req: ChatRequest, x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()

    conv = db.execute("SELECT * FROM conversations WHERE id = ? AND user_id = ?", (conv_id, x_user_id)).fetchone()
    if not conv:
        db.close()
        raise HTTPException(status_code=404, detail="Conversation not found")
    conv_dict = dict_from_row(conv)

    # Parse skill command
    skill_name, cleaned_message = parse_skill_command(req.message)
    effective_message = cleaned_message if cleaned_message else req.message

    # Handle /help
    if skill_name == "help":
        db.close()
        skills = list_skills()
        help_text = "Available skills:\n\n" + "\n".join(
            [f"- **/{s['name']}** — {s['description']}" for s in skills]
        ) + "\n\nType `/skillname` followed by your request to activate a skill."
        help_response = {
            "role": "assistant",
            "content": help_text,
        }
        async def help_gen():
            yield f"event: message\ndata: {json.dumps({'delta': help_text})}\n\n"
            yield f"event: done\ndata: {json.dumps({})}\n\n"
        return StreamingResponse(help_gen(), media_type="text/event-stream")

    # Update active skill if specified
    if skill_name:
        db.execute("UPDATE conversations SET active_skill = ? WHERE id = ?", (skill_name, conv_id))
        db.commit()

    # Get current active skill
    active_skill = skill_name or conv_dict.get("active_skill", "")

    # Save user message (use the original message so /skill is visible in history)
    db.execute(
        "INSERT INTO messages (conversation_id, role, content) VALUES (?, 'user', ?)",
        (conv_id, req.message)
    )
    if not conv_dict.get("title") or conv_dict["title"] == "":
        title = req.message[:30] + ("..." if len(req.message) > 30 else "")
        db.execute("UPDATE conversations SET title = ? WHERE id = ?", (title, conv_id))
    db.execute("UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?", (conv_id,))
    db.commit()

    # Load history
    history_rows = db.execute(
        "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY created_at ASC",
        (conv_id,)
    ).fetchall()
    history = [{"role": r["role"], "content": r["content"]} for r in history_rows]
    db.close()

    # Build messages with skill
    messages = build_messages(history[:-1], effective_message, active_skill)

    async def generate():
        full_content = ""
        try:
            for token in stream_chat(messages):
                full_content += token
                yield f"event: message\ndata: {json.dumps({'delta': token})}\n\n"
                await asyncio.sleep(0)

            db2 = get_db()
            db2.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (?, 'assistant', ?)",
                (conv_id, full_content)
            )
            db2.commit()

            html_blocks = extract_html_blocks(full_content)
            project_id = None
            html_content = ""
            skill_info = {"active_skill": active_skill} if active_skill else {}

            if html_blocks:
                html_content = html_blocks[-1]
                row = db2.execute("SELECT id FROM messages WHERE rowid = last_insert_rowid()").fetchone()
                if row:
                    message_id = row["id"]
                    db2.execute(
                        "INSERT INTO projects (conversation_id, message_id, html_content, status) VALUES (?, ?, ?, 'ready')",
                        (conv_id, message_id, html_content)
                    )
                    db2.commit()
                    project_id = db2.execute("SELECT id FROM projects WHERE rowid = last_insert_rowid()").fetchone()["id"]

            db2.close()

            if project_id:
                yield f"event: project\ndata: {json.dumps({'id': project_id, 'html_content': html_content, **skill_info})}\n\n"
            elif active_skill:
                yield f"event: project\ndata: {json.dumps({'active_skill': active_skill})}\n\n"

            yield f"event: done\ndata: {json.dumps({})}\n\n"

        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
