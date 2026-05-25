from fastapi import APIRouter, Header, HTTPException
from database import get_db, dict_from_row
from models import UserLoginRequest, UserResponse

router = APIRouter(prefix="/api/users", tags=["users"])

@router.post("/login", response_model=UserResponse)
def login(req: UserLoginRequest):
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE username = ?", (req.username,)).fetchone()
    if row:
        user = dict_from_row(row)
    else:
        db.execute("INSERT INTO users (username) VALUES (?)", (req.username,))
        db.commit()
        row = db.execute("SELECT * FROM users WHERE username = ?", (req.username,)).fetchone()
        user = dict_from_row(row)
    db.close()
    return user

@router.get("/me", response_model=UserResponse)
def get_me(x_user_id: int = Header(..., alias="X-User-Id")):
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE id = ?", (x_user_id,)).fetchone()
    db.close()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return dict_from_row(row)
