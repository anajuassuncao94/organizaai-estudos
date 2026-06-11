import os
import streamlit as st

# Tenta usar PostgreSQL (Render) se DATABASE_URL estiver configurada, senão usa SQLite local
DATABASE_URL = os.environ.get("DATABASE_URL", "")

if DATABASE_URL:
    import psycopg2
    from psycopg2.extras import RealDictCursor

    def get_connection():
        return psycopg2.connect(DATABASE_URL, sslmode="require")

    def execute_query(query, params=None, fetch=False):
        conn = get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params or ())
                if fetch:
                    result = cur.fetchall()
                    return [dict(r) for r in result]
                conn.commit()
                return None
        finally:
            conn.close()

    def init_db():
        execute_query("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                email VARCHAR(200) UNIQUE NOT NULL,
                password_hash VARCHAR(200) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        execute_query("""
            CREATE TABLE IF NOT EXISTS horarios (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id),
                dia_semana VARCHAR(20) NOT NULL,
                hora_inicio VARCHAR(5) NOT NULL,
                hora_fim VARCHAR(5) NOT NULL
            )
        """)
        execute_query("""
            CREATE TABLE IF NOT EXISTS disciplinas (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id),
                nome VARCHAR(200) NOT NULL,
                prioridade INTEGER DEFAULT 1,
                horas_semana INTEGER DEFAULT 2,
                cor VARCHAR(7) DEFAULT '#3b82f6'
            )
        """)

else:
    import sqlite3

    DB_PATH = "organiza_ai.db"

    def get_connection():
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def execute_query(query, params=None, fetch=False):
        # Converter sintaxe PostgreSQL para SQLite
        query = query.replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
        query = query.replace("TIMESTAMP DEFAULT CURRENT_TIMESTAMP", "DATETIME DEFAULT CURRENT_TIMESTAMP")
        query = query.replace("INTEGER REFERENCES users(id)", "INTEGER")
        query = query.replace("VARCHAR(100)", "TEXT")
        query = query.replace("VARCHAR(200)", "TEXT")
        query = query.replace("VARCHAR(20)", "TEXT")
        query = query.replace("VARCHAR(5)", "TEXT")
        query = query.replace("VARCHAR(7)", "TEXT")
        query = query.replace("%s", "?")

        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(query, params or ())
            if fetch:
                rows = cur.fetchall()
                return [dict(r) for r in rows]
            conn.commit()
            return cur.lastrowid
        finally:
            conn.close()

    def init_db():
        execute_query("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        execute_query("""
            CREATE TABLE IF NOT EXISTS horarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                dia_semana TEXT NOT NULL,
                hora_inicio TEXT NOT NULL,
                hora_fim TEXT NOT NULL
            )
        """)
        execute_query("""
            CREATE TABLE IF NOT EXISTS disciplinas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                nome TEXT NOT NULL,
                prioridade INTEGER DEFAULT 1,
                horas_semana INTEGER DEFAULT 2,
                cor TEXT DEFAULT '#3b82f6'
            )
        """)
