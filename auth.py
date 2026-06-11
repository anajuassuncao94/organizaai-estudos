import hashlib
import streamlit as st
from utils.db import execute_query


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username: str, email: str, password: str) -> tuple[bool, str]:
    existing = execute_query(
        "SELECT id FROM users WHERE username = %s OR email = %s",
        (username, email),
        fetch=True
    )
    if existing:
        return False, "Usuário ou e-mail já cadastrado."
    try:
        execute_query(
            "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
            (username, email, hash_password(password))
        )
        return True, "Cadastro realizado com sucesso!"
    except Exception as e:
        return False, f"Erro ao cadastrar: {e}"


def login_user(username: str, password: str) -> tuple[bool, str, int | None]:
    rows = execute_query(
        "SELECT id, password_hash FROM users WHERE username = %s",
        (username,),
        fetch=True
    )
    if not rows:
        return False, "Usuário não encontrado.", None
    user = rows[0]
    if user["password_hash"] == hash_password(password):
        return True, "Login realizado!", user["id"]
    return False, "Senha incorreta.", None


def check_session():
    return st.session_state.get("logged_in", False)
