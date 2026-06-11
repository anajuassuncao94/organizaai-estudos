import streamlit as st
from utils.db import execute_query

CORES = {
    "Azul": "#3b82f6",
    "Roxo": "#8b5cf6",
    "Verde": "#10b981",
    "Laranja": "#f59e0b",
    "Vermelho": "#ef4444",
    "Rosa": "#ec4899",
    "Ciano": "#06b6d4",
    "Lima": "#84cc16",
}


def show_disciplinas():
    user_id = st.session_state.user_id

    st.markdown("""
    <h1 style="font-family: 'Syne', sans-serif; font-size: 2rem; margin-bottom: 0.2rem;">📖 Disciplinas</h1>
    <p style="color: #64748b;">Gerencie as matérias que você está estudando.</p>
    """, unsafe_allow_html=True)

    with st.expander("➕ Adicionar disciplina", expanded=True):
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
        with col1:
            nome = st.text_input("Nome da disciplina", placeholder="Ex: Matemática, Português, Física...")
        with col2:
            prioridade = st.selectbox("Prioridade", [1, 2, 3], format_func=lambda x: ["🔴 Alta", "🟡 Média", "🟢 Baixa"][x-1])
        with col3:
            horas = st.number_input("Horas/semana", min_value=1, max_value=40, value=2)
        with col4:
            cor_nome = st.selectbox("Cor", list(CORES.keys()))

        if st.button("Adicionar disciplina", type="primary", use_container_width=True):
            if not nome.strip():
                st.error("Informe o nome da disciplina.")
            else:
                # Verificar duplicata
                existe = execute_query(
                    "SELECT id FROM disciplinas WHERE user_id = %s AND nome = %s",
                    (user_id, nome.strip()), fetch=True
                )
                if existe:
                    st.error("Você já tem essa disciplina cadastrada.")
                else:
                    execute_query(
                        "INSERT INTO disciplinas (user_id, nome, prioridade, horas_semana, cor) VALUES (%s, %s, %s, %s, %s)",
                        (user_id, nome.strip(), prioridade, horas, CORES[cor_nome])
                    )
                    st.success(f"Disciplina '{nome}' adicionada!")
                    st.rerun()

    # Lista de disciplinas
    st.markdown("### 📋 Suas disciplinas")

    disciplinas = execute_query(
        "SELECT * FROM disciplinas WHERE user_id = %s ORDER BY prioridade, nome",
        (user_id,), fetch=True
    )

    if not disciplinas:
        st.info("Nenhuma disciplina cadastrada ainda.")
        return

    prioridade_labels = {1: "🔴 Alta", 2: "🟡 Média", 3: "🟢 Baixa"}

    for d in disciplinas:
        col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 0.5])
        with col1:
            st.markdown(f"""
            <div style="display: flex; align-items: center; gap: 0.6rem; padding: 0.4rem 0;">
                <div style="width: 14px; height: 14px; border-radius: 50%;
                            background: {d['cor']}; flex-shrink: 0;"></div>
                <span style="font-weight: 600; font-family: 'Syne', sans-serif;">{d['nome']}</span>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div style='padding-top: 0.6rem;'>{prioridade_labels.get(d['prioridade'], '—')}</div>", unsafe_allow_html=True)
        with col3:
            st.markdown(f"<div style='padding-top: 0.6rem; color: #64748b;'>⏱ {d['horas_semana']}h/sem</div>", unsafe_allow_html=True)
        with col4:
            novo_nome = st.text_input(f"", value=d["nome"], key=f"edit_nome_{d['id']}", label_visibility="collapsed")
        with col5:
            if st.button("🗑️", key=f"del_d_{d['id']}", help="Remover"):
                execute_query("DELETE FROM disciplinas WHERE id = %s AND user_id = %s", (d["id"], user_id))
                st.rerun()

    # Resumo
    total_horas = sum(d["horas_semana"] for d in disciplinas)
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #10b981, #059669); color: white;
                border-radius: 12px; padding: 1rem 1.5rem; margin-top: 1rem; text-align: center;">
        <b>Total de {len(disciplinas)} disciplina(s) · {total_horas}h planejadas por semana</b>
    </div>
    """, unsafe_allow_html=True)
