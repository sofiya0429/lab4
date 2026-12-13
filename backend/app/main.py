import logging
import sys
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.auth import get_current_user
from app.db import get_db
from app.models import User, Role, user_roles, Post
from app.schemas import RegisterIn, LoginIn, MeOut
from app.security import hash_password, verify_password, DUMMY_HASH, create_access_token

logging.basicConfig(
    level=logging.INFO,
    format='{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","msg":"%(message)s"}',
    stream=sys.stdout
)
logger = logging.getLogger("lab4_app")

app = FastAPI(title="Lab4 RBAC")

@app.post("/api/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    user = User(login=data.login, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
        role = db.scalar(select(Role).where(Role.name == "user"))
        if role:
            db.execute(user_roles.insert().values(user_id=user.id, role_id=role.id))
            db.commit()
        logger.info(f"User registered successfully: {user.login}")
    except IntegrityError:
        db.rollback()
        logger.warning(f"Registration failed: login '{data.login}' already exists")
        raise HTTPException(status_code=409, detail="логин уже занят")
    return {"message": "user создан"}

@app.post("/api/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.login == data.login))
    ok = verify_password(data.password, user.password_hash if user else DUMMY_HASH)
    if user is None or not ok:
        logger.warning(f"Login failed for login: {data.login}")
        raise HTTPException(status_code=401, detail="неверный логин или пароль")
    logger.info(f"User logged in: {user.login}")
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}

@app.get("/api/me", response_model=MeOut)
def me(user: User = Depends(get_current_user)):
    roles = [r.name for r in user.roles]
    perms = list({p.code for r in user.roles for p in r.permissions})
    return {"id": user.id, "login": user.login, "roles": roles, "permissions": perms}

@app.get("/api/posts")
def get_posts(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    posts = db.scalars(select(Post)).all()
    return [{"id": p.id, "title": p.title, "content": p.content} for p in posts]

@app.put("/api/posts/{post_id}")
def edit_post(post_id: int, data: dict, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user_perms = {p.code for r in user.roles for p in r.permissions}
    if "comments:moderate" not in user_perms and "admin:panel" not in user_perms:
        raise HTTPException(status_code=403, detail="Только модератор или админ может редактировать посты")
    
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    
    post.title = data.get("title", post.title)
    post.content = data.get("content", post.content)
    db.commit()
    logger.info(f"User {user.login} edited post {post_id}")
    return {"message": "Пост обновлен"}

@app.delete("/api/posts/{post_id}")
def delete_post(post_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user_perms = {p.code for r in user.roles for p in r.permissions}
    if "admin:panel" not in user_perms:
        raise HTTPException(status_code=403, detail="Только администратор может удалять посты")
    
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    
    db.execute(delete(Post).where(Post.id == post_id))
    db.commit()
    logger.info(f"User {user.login} deleted post {post_id}")
    return {"message": "Пост удален"}