import streamlit as st
from utils.auth import login_user, register_user


def show_login():
    st.markdown("""
    <style>
    .login-container {
        max-width: 480px;
        margin: 0 auto;
        padding: 2rem 0;
    }
    .brand-header {
        text-align: center;
        margin-bottom: 2.5rem;
    }
    .brand-icon {
        font-size: 4rem;
        display: block;
        margin-bottom: 0.5rem;
    }
    .brand-title {
        font-family: 'Syne', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.1;
        margin: 0;
    }
    .brand-sub {
        color: #64748b;
        font-size: 0.95rem;
        margin-top: 0.4rem;
    }
    .auth-card {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 4px 24px rgba(0,0,0,0.08);
        border: 1px solid #e2e8f0;
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div class="brand-header">
            <span class="brand-icon">📚</span>
            <h1 class="brand-title">Organiza Aí<br>Estudos</h1>
            <p class="brand-sub">Organize sua rotina de estudos com inteligência</p>
        </div>
        """, unsafe_allow_html=True)

        tab_login, tab_cadastro = st.tabs(["🔑 Entrar", "✨ Novo Cadastro"])

        with tab_login:
            with st.form("form_login"):
                st.markdown("### Bem-vindo de volta!")
                username = st.text_input("Usuário", placeholder="seu_usuario")
                password = st.text_input("Senha", type="password", placeholder="••••••••")
                submitted = st.form_submit_button("Entrar →", use_container_width=True, type="primary")

                if submitted:
                    if not username or not password:
                        st.error("Preencha todos os campos.")
                    else:
                        ok, msg, user_id = login_user(username, password)
                        if ok:
                            st.session_state.logged_in = True
                            st.session_state.user_id = user_id
                            st.session_state.username = username
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

        with tab_cadastro:
            with st.form("form_cadastro"):
                st.markdown("### Crie sua conta")
                new_username = st.text_input("Usuário", placeholder="escolha_um_usuario")
                new_email = st.text_input("E-mail", placeholder="seu@email.com")
                new_pass = st.text_input("Senha", type="password", placeholder="mínimo 6 caracteres")
                new_pass2 = st.text_input("Confirmar senha", type="password", placeholder="repita a senha")
                submitted2 = st.form_submit_button("Criar conta →", use_container_width=True, type="primary")

                if submitted2:
                    if not all([new_username, new_email, new_pass, new_pass2]):
                        st.error("Preencha todos os campos.")
                    elif len(new_pass) < 6:
                        st.error("A senha deve ter pelo menos 6 caracteres.")
                    elif new_pass != new_pass2:
                        st.error("As senhas não coincidem.")
                    else:
                        ok, msg = register_user(new_username, new_email, new_pass)
                        if ok:
                            st.success(msg + " Agora faça o login.")
                        else:
                            st.error(msg)
