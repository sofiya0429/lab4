import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import SessionLocal
from app.models import User, Role, user_roles
from app.security import hash_password
from sqlalchemy import select

client = TestClient(app)

def test_register_success():
    response = client.post("/api/register", json={"login": "testuser", "password": "Str0ng!Pass"})
    assert response.status_code == 201
    assert response.json()["message"] == "user создан"

def test_register_duplicate():
    client.post("/api/register", json={"login": "dupuser", "password": "Str0ng!Pass"})
    response = client.post("/api/register", json={"login": "dupuser", "password": "Str0ng!Pass"})
    assert response.status_code == 409

def test_register_weak_password():
    response = client.post("/api/register", json={"login": "weakuser", "password": "weak"})
    assert response.status_code == 422

def test_moderator_can_edit():
    # Регистрируем и выдаем роль модератора
    client.post("/api/register", json={"login": "modtest", "password": "Str0ng!Pass"})
    db = SessionLocal()
    user = db.scalar(select(User).where(User.login == "modtest"))
    role = db.scalar(select(Role).where(Role.name == "moderator"))
    db.execute(user_roles.insert().values(user_id=user.id, role_id=role.id))
    db.commit()
    db.close()

    # Логинимся
    login_resp = client.post("/api/login", json={"login": "modtest", "password": "Str0ng!Pass"})
    token = login_resp.json()["access_token"]
    
    # Пытаемся отредактировать пост (должно быть 200)
    headers = {"Authorization": f"Bearer {token}"}
    resp = client.put("/api/posts/1", json={"title": "Test", "content": "Test content"}, headers=headers)
    assert resp.status_code == 200

def test_user_cannot_delete():
    # Обычный пользователь не может удалять
    client.post("/api/register", json={"login": "usertest", "password": "Str0ng!Pass"})
    login_resp = client.post("/api/login", json={"login": "usertest", "password": "Str0ng!Pass"})
    token = login_resp.json()["access_token"]
    
    headers = {"Authorization": f"Bearer {token}"}
    resp = client.delete("/api/posts/1", headers=headers)
    assert resp.status_code == 403