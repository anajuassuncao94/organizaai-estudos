import streamlit as st
import psycopg2
import hashlib
import os
from fpdf import FPDF

# ── Banco de dados ──────────────────────────────────────────────
DB_URL = st.secrets["DATABASE_URL"]

def conn():
    return psycopg2.connect(DB_URL)

def setup():
    c = conn()
    cur = c.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id SERIAL PRIMARY KEY,
            usuario TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS horarios (
            id SERIAL PRIMARY KEY,
            usuario TEXT NOT NULL,
            dia TEXT NOT NULL,
            inicio TEXT NOT NULL,
            fim TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS disciplinas (
            id SERIAL PRIMARY KEY,
            usuario TEXT NOT NULL,
            nome TEXT NOT NULL,
            horas_semana INTEGER NOT NULL
        )
    """)
    c.commit()
    c.close()

setup()

# ── Auth ────────────────────────────────────────────────────────
def hash_senha(s):
    return hashlib.sha256(s.encode()).hexdigest()

def cadastrar(usuario, senha):
    try:
        c = conn()
        cur = c.cursor()
        cur.execute("INSERT INTO usuarios (usuario, senha) VALUES (%s, %s)", (usuario, hash_senha(senha)))
        c.commit()
        c.close()
        return True, "Cadastro realizado!"
    except:
        return False, "Usuário já existe."

def logar(usuario, senha):
    c = conn()
    cur = c.cursor()
    cur.execute("SELECT senha FROM usuarios WHERE usuario = %s", (usuario,))
    row = cur.fetchone()
    c.close()
    if row and row[0] == hash_senha(senha):
        return True
    return False

# ── Session ─────────────────────────────────────────────────────
if "usuario" not in st.session_state:
    st.session_state.usuario = None

# ── Login / Cadastro ────────────────────────────────────────────
if not st.session_state.usuario:
    st.title("📚 Organiza Aí Estudos")
    aba = st.radio("", ["Entrar", "Cadastrar"], horizontal=True)

    if aba == "Entrar":
        usuario = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        if st.button("Entrar"):
            if logar(usuario, senha):
                st.session_state.usuario = usuario
                st.rerun()
            else:
                st.error("Usuário ou senha incorretos.")

    else:
        usuario = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        if st.button("Cadastrar"):
            ok, msg = cadastrar(usuario, senha)
            if ok:
                st.success(msg + " Faça o login.")
            else:
                st.error(msg)
    st.stop()

# ── App principal ────────────────────────────────────────────────
usuario = st.session_state.usuario
st.sidebar.title("📚 Organiza Aí")
st.sidebar.write(f"Olá, **{usuario}**")
aba = st.sidebar.radio("Menu", ["Início", "Rotina", "Disciplinas", "Cronograma"])
if st.sidebar.button("Sair"):
    st.session_state.usuario = None
    st.rerun()

DIAS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
HORAS = [f"{h:02d}:{m:02d}" for h in range(5, 24) for m in (0, 30)]

# ── Início ───────────────────────────────────────────────────────
if aba == "Início":
    st.title("Início")
    c = conn()
    cur = c.cursor()
    cur.execute("SELECT COUNT(*) FROM horarios WHERE usuario = %s", (usuario,))
    n_h = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM disciplinas WHERE usuario = %s", (usuario,))
    n_d = cur.fetchone()[0]
    c.close()
    col1, col2 = st.columns(2)
    col1.metric("Blocos de horário", n_h)
    col2.metric("Disciplinas", n_d)
    if n_h == 0:
        st.info("Vá em **Rotina** e cadastre seus horários livres.")
    if n_d == 0:
        st.info("Vá em **Disciplinas** e cadastre suas matérias.")

# ── Rotina ───────────────────────────────────────────────────────
elif aba == "Rotina":
    st.title("Rotina")

    with st.form("add_horario"):
        col1, col2, col3 = st.columns(3)
        dia = col1.selectbox("Dia", DIAS)
        inicio = col2.selectbox("Início", HORAS, index=HORAS.index("08:00"))
        fim = col3.selectbox("Fim", HORAS, index=HORAS.index("10:00"))
        if st.form_submit_button("Adicionar"):
            if inicio >= fim:
                st.error("O início deve ser antes do fim.")
            else:
                c = conn()
                cur = c.cursor()
                cur.execute("INSERT INTO horarios (usuario, dia, inicio, fim) VALUES (%s, %s, %s, %s)",
                            (usuario, dia, inicio, fim))
                c.commit()
                c.close()
                st.success("Horário adicionado!")
                st.rerun()

    c = conn()
    cur = c.cursor()
    cur.execute("SELECT id, dia, inicio, fim FROM horarios WHERE usuario = %s ORDER BY dia, inicio", (usuario,))
    horarios = cur.fetchall()
    c.close()

    if horarios:
        for h in horarios:
            col1, col2 = st.columns([5, 1])
            col1.write(f"**{h[1]}** — {h[2]} às {h[3]}")
            if col2.button("Remover", key=f"rh{h[0]}"):
                c = conn()
                cur = c.cursor()
                cur.execute("DELETE FROM horarios WHERE id = %s", (h[0],))
                c.commit()
                c.close()
                st.rerun()
    else:
        st.info("Nenhum horário cadastrado.")

# ── Disciplinas ──────────────────────────────────────────────────
elif aba == "Disciplinas":
    st.title("Disciplinas")

    with st.form("add_disc"):
        col1, col2 = st.columns([3, 1])
        nome = col1.text_input("Nome da disciplina")
        horas = col2.number_input("Horas/semana", min_value=1, max_value=40, value=2)
        if st.form_submit_button("Adicionar"):
            if not nome.strip():
                st.error("Digite o nome da disciplina.")
            else:
                c = conn()
                cur = c.cursor()
                cur.execute("INSERT INTO disciplinas (usuario, nome, horas_semana) VALUES (%s, %s, %s)",
                            (usuario, nome.strip(), horas))
                c.commit()
                c.close()
                st.success("Disciplina adicionada!")
                st.rerun()

    c = conn()
    cur = c.cursor()
    cur.execute("SELECT id, nome, horas_semana FROM disciplinas WHERE usuario = %s ORDER BY nome", (usuario,))
    disciplinas = cur.fetchall()
    c.close()

    if disciplinas:
        for d in disciplinas:
            col1, col2 = st.columns([5, 1])
            col1.write(f"**{d[1]}** — {d[2]}h/semana")
            if col2.button("Remover", key=f"rd{d[0]}"):
                c = conn()
                cur = c.cursor()
                cur.execute("DELETE FROM disciplinas WHERE id = %s", (d[0],))
                c.commit()
                c.close()
                st.rerun()
    else:
        st.info("Nenhuma disciplina cadastrada.")

# ── Cronograma ───────────────────────────────────────────────────
elif aba == "Cronograma":
    st.title("Cronograma")

    c = conn()
    cur = c.cursor()
    cur.execute("SELECT dia, inicio, fim FROM horarios WHERE usuario = %s ORDER BY dia, inicio", (usuario,))
    horarios = cur.fetchall()
    cur.execute("SELECT nome, horas_semana FROM disciplinas WHERE usuario = %s ORDER BY nome", (usuario,))
    disciplinas = cur.fetchall()
    c.close()

    if not horarios:
        st.warning("Cadastre seus horários em **Rotina** primeiro.")
        st.stop()
    if not disciplinas:
        st.warning("Cadastre suas disciplinas em **Disciplinas** primeiro.")
        st.stop()

    # Gerar cronograma: distribuir disciplinas nos blocos de horário
    total_horas_disponiveis = sum(
        (int(f[:2])*60+int(f[3:])) - (int(i[:2])*60+int(i[3:]))
        for _, i, f in horarios
    )
    total_horas_pedidas = sum(h for _, h in disciplinas)

    cronograma = []  # lista de (dia, inicio, fim, disciplina)

    disc_idx = 0
    disc_min_restante = [d[1] * 60 for d in disciplinas]

    for dia, inicio, fim in horarios:
        cur_min = int(inicio[:2])*60 + int(inicio[3:])
        fim_min = int(fim[:2])*60 + int(fim[3:])

        while cur_min < fim_min and disc_idx < len(disciplinas):
            disponivel = fim_min - cur_min
            usar = min(disc_min_restante[disc_idx], disponivel, 120)
            if usar <= 0:
                disc_idx += 1
                continue

            h_ini = f"{cur_min//60:02d}:{cur_min%60:02d}"
            h_fim = f"{(cur_min+usar)//60:02d}:{(cur_min+usar)%60:02d}"
            cronograma.append((dia, h_ini, h_fim, disciplinas[disc_idx][0]))

            disc_min_restante[disc_idx] -= usar
            if disc_min_restante[disc_idx] <= 0:
                disc_idx += 1
            cur_min += usar

    # Exibir
    dia_atual = None
    for dia, ini, fim, disc in cronograma:
        if dia != dia_atual:
            st.subheader(dia)
            dia_atual = dia
        st.write(f"🕐 {ini} – {fim} &nbsp;&nbsp; **{disc}**")

    # Exportar PDF
    st.divider()
    if st.button("📄 Exportar PDF"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "Cronograma de Estudos", ln=True)
        pdf.set_font("Helvetica", "", 11)
        pdf.ln(4)

        dia_atual = None
        for dia, ini, fim, disc in cronograma:
            if dia != dia_atual:
                pdf.set_font("Helvetica", "B", 12)
                pdf.ln(4)
                pdf.cell(0, 8, dia, ln=True)
                pdf.set_font("Helvetica", "", 11)
                dia_atual = dia
            pdf.cell(0, 7, f"  {ini} - {fim}   {disc}", ln=True)

        import io
        buf = io.BytesIO(pdf.output())
        st.download_button("⬇️ Baixar PDF", data=buf, file_name="cronograma.pdf", mime="application/pdf")
