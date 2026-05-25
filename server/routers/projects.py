import os
from fastapi import APIRouter, Header, HTTPException, Query
from fastapi.responses import HTMLResponse
from database import get_db, dict_from_row, config
from models import ProjectResponse, ProjectUpdate
from typing import Optional

router = APIRouter(prefix="/api/projects", tags=["projects"])

STORAGE_PATH = os.path.join(os.path.dirname(__file__), "..", "..", config["projects"]["storage_path"])
os.makedirs(os.path.abspath(STORAGE_PATH), exist_ok=True)

def _get_user_project(project_id: int, user_id: int):
    db = get_db()
    row = db.execute("""
        SELECT p.* FROM projects p
        JOIN conversations c ON p.conversation_id = c.id
        WHERE p.id = ? AND c.user_id = ?
    """, (project_id, user_id)).fetchone()
    db.close()
    return row

@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, x_user_id: int = Header(..., alias="X-User-Id")):
    row = _get_user_project(project_id, x_user_id)
    if not row:
        raise HTTPException(status_code=404, detail="Project not found")
    return dict_from_row(row)

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, req: ProjectUpdate, x_user_id: int = Header(..., alias="X-User-Id")):
    row = _get_user_project(project_id, x_user_id)
    if not row:
        raise HTTPException(status_code=404, detail="Project not found")

    db = get_db()
    db.execute("UPDATE projects SET html_content = ? WHERE id = ?", (req.html_content, project_id))
    db.commit()
    row = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    db.close()

    file_path = os.path.join(os.path.abspath(STORAGE_PATH), f"project_{project_id}.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(req.html_content)

    return dict_from_row(row)

@router.get("/{project_id}/preview", response_class=HTMLResponse)
def preview_project(project_id: int, user_id: Optional[int] = Query(None)):
    """预览端点：通过查询参数 user_id 鉴权（iframe 无法传自定义 header）"""
    db = get_db()
    if user_id:
        row = db.execute("""
            SELECT p.* FROM projects p
            JOIN conversations c ON p.conversation_id = c.id
            WHERE p.id = ? AND c.user_id = ?
        """, (project_id, user_id)).fetchone()
    else:
        row = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    db.close()
    if not row:
        raise HTTPException(status_code=404, detail="Project not found")

    project = dict_from_row(row)

    file_path = os.path.join(os.path.abspath(STORAGE_PATH), f"project_{project_id}.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(project["html_content"])

    return HTMLResponse(content=project["html_content"])

@router.get("/conversation/{conv_id}", response_model=ProjectResponse)
def get_conversation_project(conv_id: int, x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()
    row = db.execute("""
        SELECT p.* FROM projects p
        JOIN conversations c ON p.conversation_id = c.id
        WHERE p.conversation_id = ? AND c.user_id = ?
        ORDER BY p.created_at DESC LIMIT 1
    """, (conv_id, x_user_id)).fetchone()
    db.close()
    if not row:
        raise HTTPException(status_code=404, detail="No project found for this conversation")
    return dict_from_row(row)
