import streamlit as st
from utils.db import execute_query


def show_inicio():
    user_id = st.session_state.user_id

    st.markdown(f"""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-family: 'Syne', sans-serif; font-size: 2rem; margin-bottom: 0.2rem;">
            Olá, {st.session_state.username}! 👋
        </h1>
        <p style="color: #64748b; font-size: 1rem;">Pronto para estudar hoje?</p>
    </div>
    """, unsafe_allow_html=True)

    # Métricas
    horarios = execute_query(
        "SELECT COUNT(*) as total FROM horarios WHERE user_id = %s",
        (user_id,), fetch=True
    )
    disciplinas = execute_query(
        "SELECT COUNT(*) as total FROM disciplinas WHERE user_id = %s",
        (user_id,), fetch=True
    )

    total_horarios = horarios[0]["total"] if horarios else 0
    total_disciplinas = disciplinas[0]["total"] if disciplinas else 0

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #6366f1, #8b5cf6); border-radius: 16px;
                    padding: 1.5rem; color: white; text-align: center;">
            <div style="font-size: 2.5rem; font-weight: 800; font-family: 'Syne', sans-serif;">{total_horarios}</div>
            <div style="font-size: 0.9rem; opacity: 0.9; margin-top: 0.3rem;">Blocos de horário</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #10b981, #059669); border-radius: 16px;
                    padding: 1.5rem; color: white; text-align: center;">
            <div style="font-size: 2.5rem; font-weight: 800; font-family: 'Syne', sans-serif;">{total_disciplinas}</div>
            <div style="font-size: 0.9rem; opacity: 0.9; margin-top: 0.3rem;">Disciplinas cadastradas</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        status = "✅ Pronto!" if total_horarios > 0 and total_disciplinas > 0 else "⏳ Configure"
        cor = "#f59e0b" if status.startswith("⏳") else "#3b82f6"
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {cor}, {cor}cc); border-radius: 16px;
                    padding: 1.5rem; color: white; text-align: center;">
            <div style="font-size: 1.8rem; font-weight: 800; font-family: 'Syne', sans-serif;">{status}</div>
            <div style="font-size: 0.9rem; opacity: 0.9; margin-top: 0.3rem;">Status do cronograma</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Guia de início rápido
    st.markdown("### 🚀 Como começar")

    steps = [
        ("⏰", "Rotina", "Cadastre seus horários livres de estudo ao longo da semana.", total_horarios > 0),
        ("📖", "Disciplinas", "Adicione as matérias que você estuda e defina prioridades.", total_disciplinas > 0),
        ("🗓️", "Cronograma", "Gere seu cronograma personalizado e exporte em PDF.", total_horarios > 0 and total_disciplinas > 0),
    ]

    for icon, titulo, desc, done in steps:
        status_color = "#10b981" if done else "#6366f1"
        status_icon = "✅" if done else "○"
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 1rem; padding: 1rem 1.2rem;
                    background: white; border-radius: 12px; margin-bottom: 0.8rem;
                    border: 1px solid #e2e8f0; border-left: 4px solid {status_color};">
            <span style="font-size: 1.5rem;">{icon}</span>
            <div style="flex: 1;">
                <div style="font-weight: 600; font-family: 'Syne', sans-serif;">{titulo}</div>
                <div style="font-size: 0.85rem; color: #64748b;">{desc}</div>
            </div>
            <span style="font-size: 1.2rem;">{status_icon}</span>
        </div>
        """, unsafe_allow_html=True)
