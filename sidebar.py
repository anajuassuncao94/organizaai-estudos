import streamlit as st


def show_sidebar():
    with st.sidebar:
        st.markdown(f"""
        <div style="padding: 1rem 0 2rem 0; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 1rem;">
            <div style="font-size: 1.5rem; margin-bottom: 0.3rem;">📚</div>
            <div style="font-family: 'Syne', sans-serif; font-size: 1.1rem; font-weight: 700; color: white;">Organiza Aí</div>
            <div style="font-size: 0.8rem; color: #94a3b8;">Olá, <b>{st.session_state.username}</b> 👋</div>
        </div>
        """, unsafe_allow_html=True)

        pagina = st.radio(
            "Navegação",
            ["🏠 Início", "⏰ Rotina", "📖 Disciplinas", "🗓️ Cronograma"],
            label_visibility="collapsed"
        )

        st.markdown("---")
        if st.button("🚪 Sair", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.username = ""
            st.rerun()

    # Roteamento
    if pagina == "🏠 Início":
        from pages.inicio import show_inicio
        show_inicio()
    elif pagina == "⏰ Rotina":
        from pages.rotina import show_rotina
        show_rotina()
    elif pagina == "📖 Disciplinas":
        from pages.disciplinas import show_disciplinas
        show_disciplinas()
    elif pagina == "🗓️ Cronograma":
        from pages.cronograma import show_cronograma
        show_cronograma()
