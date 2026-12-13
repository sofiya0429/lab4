import re
from pydantic import BaseModel, field_validator

class RegisterIn(BaseModel):
    login: str
    password: str

    @field_validator("login")
    @classmethod
    def validate_login(cls, v: str) -> str:
        if not re.fullmatch(r"[a-zA-Z0-9._-]{3,32}", v):
            raise ValueError("логин: от 3 до 32 символов (латиница, цифры, ., _, -)")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8: raise ValueError("пароль: минимум 8 символов")
        if not re.search(r"[A-Z]", v): raise ValueError("пароль: нужна заглавная буква")
        if not re.search(r"[a-z]", v): raise ValueError("пароль: нужна строчная буква")
        if not re.search(r"\d", v): raise ValueError("пароль: нужна цифра")
        if not re.search(r"[^a-zA-Z0-9]", v): raise ValueError("пароль: нужен спецсимвол")
        return v

class LoginIn(BaseModel):
    login: str
    password: str

class MeOut(BaseModel):
    id: int
    login: str
    roles: list[str]
    permissions: list[str]