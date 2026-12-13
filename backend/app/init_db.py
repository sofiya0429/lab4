from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.models import User, Role, user_roles
from app.security import hash_password
from sqlalchemy import select

def create_default_admin():
    db: Session = SessionLocal()
    try:
        admin = db.scalar(select(User).where(User.login == "admin"))
        if not admin:
            admin_user = User(login="admin", password_hash=hash_password("Admin1!Pass"))
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            
            admin_role = db.scalar(select(Role).where(Role.name == "admin"))
            if admin_role:
                db.execute(user_roles.insert().values(user_id=admin_user.id, role_id=admin_role.id))
                db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()