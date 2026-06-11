import streamlit as st
from utils.db import execute_query

DIAS = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]

HORAS = [f"{h:02d}:{m:02d}" for h in range(5, 24) for m in (0, 30)]


def show_rotina():
    user_id = st.session_state.user_id

    st.markdown("""
    <h1 style="font-family: 'Syne', sans-serif; font-size: 2rem; margin-bottom: 0.2rem;">⏰ Rotina Semanal</h1>
    <p style="color: #64748b;">Cadastre seus horários livres para estudo durante a semana.</p>
    """, unsafe_allow_html=True)

    # Formulário de cadastro
    with st.expander("➕ Adicionar horário livre", expanded=True):
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        with col1:
            dia = st.selectbox("Dia da semana", DIAS)
        with col2:
            inicio = st.selectbox("Início", HORAS, index=HORAS.index("08:00"))
        with col3:
            fim = st.selectbox("Fim", HORAS, index=HORAS.index("10:00"))
        with col4:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Adicionar", use_container_width=True, type="primary"):
                if inicio >= fim:
                    st.error("O horário de início deve ser antes do fim.")
                else:
                    # Verificar sobreposição
                    existentes = execute_query(
                        "SELECT * FROM horarios WHERE user_id = %s AND dia_semana = %s",
                        (user_id, dia), fetch=True
                    )
                    sobreposicao = False
                    for h in existentes:
                        if not (fim <= h["hora_inicio"] or inicio >= h["hora_fim"]):
                            sobreposicao = True
                            break
                    if sobreposicao:
                        st.error("Este horário se sobrepõe a um já cadastrado neste dia.")
                    else:
                        execute_query(
                            "INSERT INTO horarios (user_id, dia_semana, hora_inicio, hora_fim) VALUES (%s, %s, %s, %s)",
                            (user_id, dia, inicio, fim)
                        )
                        st.success(f"Horário adicionado: {dia} {inicio}–{fim}")
                        st.rerun()

    # Visualização por dia
    st.markdown("### 📅 Seus horários cadastrados")

    horarios = execute_query(
        "SELECT * FROM horarios WHERE user_id = %s ORDER BY dia_semana, hora_inicio",
        (user_id,), fetch=True
    )

    if not horarios:
        st.info("Nenhum horário cadastrado ainda. Adicione seus horários livres acima.")
        return

    # Agrupar por dia
    por_dia = {dia: [] for dia in DIAS}
    for h in horarios:
        if h["dia_semana"] in por_dia:
            por_dia[h["dia_semana"]].append(h)

    cols = st.columns(2)
    col_idx = 0
    for dia in DIAS:
        if por_dia[dia]:
            with cols[col_idx % 2]:
                st.markdown(f"**{dia}**")
                for h in por_dia[dia]:
                    c1, c2 = st.columns([4, 1])
                    with c1:
                        duracao = _calcular_duracao(h["hora_inicio"], h["hora_fim"])
                        st.markdown(f"""
                        <div style="background: #f0f4ff; border-left: 3px solid #6366f1;
                                    padding: 0.5rem 0.8rem; border-radius: 6px; margin-bottom: 0.4rem;
                                    font-size: 0.9rem;">
                            🕐 {h["hora_inicio"]} – {h["hora_fim"]}
                            <span style="color: #6366f1; font-size: 0.8rem;"> ({duracao})</span>
                        </div>
                        """, unsafe_allow_html=True)
                    with c2:
                        if st.button("🗑️", key=f"del_h_{h['id']}", help="Remover"):
                            execute_query("DELETE FROM horarios WHERE id = %s AND user_id = %s", (h["id"], user_id))
                            st.rerun()
            col_idx += 1

    # Resumo total
    total_min = sum(
        _minutos(h["hora_inicio"], h["hora_fim"]) for h in horarios
    )
    horas_tot = total_min // 60
    min_tot = total_min % 60
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #6366f1, #8b5cf6); color: white;
                border-radius: 12px; padding: 1rem 1.5rem; margin-top: 1rem; text-align: center;">
        <b>Total disponível por semana: {horas_tot}h {min_tot:02d}min</b>
    </div>
    """, unsafe_allow_html=True)


def _minutos(inicio, fim):
    h1, m1 = map(int, inicio.split(":"))
    h2, m2 = map(int, fim.split(":"))
    return (h2 * 60 + m2) - (h1 * 60 + m1)


def _calcular_duracao(inicio, fim):
    mins = _minutos(inicio, fim)
    h, m = mins // 60, mins % 60
    if m == 0:
        return f"{h}h"
    return f"{h}h{m:02d}min"
