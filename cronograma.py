import streamlit as st
import io
from utils.db import execute_query

DIAS_ORDEM = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira",
              "Sexta-feira", "Sábado", "Domingo"]
DIAS_ABREV = {"Segunda-feira": "SEG", "Terça-feira": "TER", "Quarta-feira": "QUA",
              "Quinta-feira": "QUI", "Sexta-feira": "SEX", "Sábado": "SÁB", "Domingo": "DOM"}


def show_cronograma():
    user_id = st.session_state.user_id

    st.markdown("""
    <h1 style="font-family: 'Syne', sans-serif; font-size: 2rem; margin-bottom: 0.2rem;">🗓️ Cronograma</h1>
    <p style="color: #64748b;">Seu cronograma de estudos personalizado.</p>
    """, unsafe_allow_html=True)

    horarios = execute_query(
        "SELECT * FROM horarios WHERE user_id = %s ORDER BY dia_semana, hora_inicio",
        (user_id,), fetch=True
    )
    disciplinas = execute_query(
        "SELECT * FROM disciplinas WHERE user_id = %s ORDER BY prioridade, nome",
        (user_id,), fetch=True
    )

    if not horarios:
        st.warning("⏰ Você ainda não cadastrou horários livres. Vá para **Rotina** e adicione seus horários.")
        return
    if not disciplinas:
        st.warning("📖 Você ainda não cadastrou disciplinas. Vá para **Disciplinas** e adicione suas matérias.")
        return

    cronograma = _gerar_cronograma(horarios, disciplinas)

    # Botão de exportar PDF
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("📄 Exportar PDF", type="primary"):
            pdf_bytes = _gerar_pdf(cronograma, disciplinas, st.session_state.username)
            st.download_button(
                label="⬇️ Baixar PDF",
                data=pdf_bytes,
                file_name="cronograma_estudos.pdf",
                mime="application/pdf",
                key="download_pdf"
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # Visualização do cronograma
    st.markdown("### 📅 Visão Semanal")

    for dia in DIAS_ORDEM:
        if dia in cronograma and cronograma[dia]:
            st.markdown(f"**{dia}**")
            for bloco in cronograma[dia]:
                cor = bloco["cor"]
                st.markdown(f"""
                <div style="display: flex; align-items: center; gap: 0.8rem; padding: 0.7rem 1rem;
                            background: {cor}15; border-left: 4px solid {cor}; border-radius: 8px;
                            margin-bottom: 0.5rem;">
                    <span style="font-size: 0.85rem; color: #64748b; min-width: 100px;">
                        🕐 {bloco['inicio']} – {bloco['fim']}
                    </span>
                    <span style="font-weight: 600; font-family: 'Syne', sans-serif; color: #1e293b;">
                        {bloco['disciplina']}
                    </span>
                    <span style="font-size: 0.8rem; color: {cor}; margin-left: auto;">
                        {bloco['duracao']}
                    </span>
                </div>
                """, unsafe_allow_html=True)

    # Resumo por disciplina
    st.markdown("### 📊 Resumo por disciplina")
    resumo = {}
    for dia, blocos in cronograma.items():
        for b in blocos:
            nome = b["disciplina"]
            resumo[nome] = resumo.get(nome, 0) + b["duracao_min"]

    if resumo:
        cols = st.columns(min(len(resumo), 4))
        for i, (nome, mins) in enumerate(sorted(resumo.items(), key=lambda x: -x[1])):
            cor = next((d["cor"] for d in disciplinas if d["nome"] == nome), "#6366f1")
            h, m = mins // 60, mins % 60
            with cols[i % len(cols)]:
                st.markdown(f"""
                <div style="background: {cor}15; border: 1px solid {cor}40; border-radius: 12px;
                            padding: 1rem; text-align: center; margin-bottom: 0.5rem;">
                    <div style="font-size: 1.4rem; font-weight: 800; color: {cor}; font-family: 'Syne', sans-serif;">
                        {h}h{m:02d}
                    </div>
                    <div style="font-size: 0.85rem; color: #475569; margin-top: 0.2rem;">{nome}</div>
                </div>
                """, unsafe_allow_html=True)


def _minutos(inicio, fim):
    h1, m1 = map(int, inicio.split(":"))
    h2, m2 = map(int, fim.split(":"))
    return (h2 * 60 + m2) - (h1 * 60 + m1)


def _fmt_duracao(mins):
    h, m = mins // 60, mins % 60
    if m == 0:
        return f"{h}h"
    return f"{h}h{m:02d}min"


def _gerar_cronograma(horarios, disciplinas):
    """Distribui disciplinas nos horários disponíveis, priorizando as de maior prioridade."""
    cronograma = {dia: [] for dia in DIAS_ORDEM}

    if not disciplinas:
        return cronograma

    # Calcular horas totais disponíveis
    total_disponivel = sum(_minutos(h["hora_inicio"], h["hora_fim"]) for h in horarios)

    # Calcular peso por disciplina (prioridade 1=alta → mais horas)
    total_peso = sum((4 - d["prioridade"]) * d["horas_semana"] for d in disciplinas)
    if total_peso == 0:
        return cronograma

    # Alocar minutos por disciplina proporcional ao pedido e prioridade
    alocacao = []
    for d in disciplinas:
        peso = (4 - d["prioridade"]) * d["horas_semana"]
        mins_alocados = int((peso / total_peso) * total_disponivel)
        alocacao.append({"nome": d["nome"], "cor": d["cor"], "restante": mins_alocados})

    # Ordenar disciplinas: prioridade alta primeiro
    alocacao.sort(key=lambda x: -x["restante"])

    disc_idx = 0

    for h in sorted(horarios, key=lambda x: (DIAS_ORDEM.index(x["dia_semana"]) if x["dia_semana"] in DIAS_ORDEM else 99, x["hora_inicio"])):
        dia = h["dia_semana"]
        inicio_min = int(h["hora_inicio"].split(":")[0]) * 60 + int(h["hora_inicio"].split(":")[1])
        fim_min = int(h["hora_fim"].split(":")[0]) * 60 + int(h["hora_fim"].split(":")[1])
        cursor = inicio_min

        while cursor < fim_min:
            # Encontrar próxima disciplina com restante > 0
            disc = None
            for _ in range(len(alocacao)):
                d = alocacao[disc_idx % len(alocacao)]
                disc_idx += 1
                if d["restante"] > 0:
                    disc = d
                    break

            if disc is None:
                # Todas zeraram → redistribui com todas
                disc = alocacao[(disc_idx - 1) % len(alocacao)]

            disponivel_bloco = fim_min - cursor
            usar = min(disc["restante"] if disc["restante"] > 0 else 60, disponivel_bloco, 120)
            if usar <= 0:
                break

            inicio_str = f"{cursor // 60:02d}:{cursor % 60:02d}"
            fim_str = f"{(cursor + usar) // 60:02d}:{(cursor + usar) % 60:02d}"

            cronograma[dia].append({
                "inicio": inicio_str,
                "fim": fim_str,
                "disciplina": disc["nome"],
                "cor": disc["cor"],
                "duracao": _fmt_duracao(usar),
                "duracao_min": usar,
            })

            disc["restante"] = max(0, disc["restante"] - usar)
            cursor += usar

    return cronograma


def _gerar_pdf(cronograma, disciplinas, username):
    """Gera PDF do cronograma usando reportlab."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.colors import HexColor

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                                rightMargin=2*cm, leftMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        styles = getSampleStyleSheet()
        story = []

        # Título
        title_style = ParagraphStyle(
            "title", parent=styles["Title"],
            fontSize=20, textColor=HexColor("#6366f1"),
            spaceAfter=6
        )
        story.append(Paragraph("📚 Organiza Aí Estudos", title_style))
        story.append(Paragraph(f"Cronograma de Estudos — {username}", styles["Normal"]))
        story.append(Spacer(1, 0.5*cm))

        for dia in DIAS_ORDEM:
            if dia not in cronograma or not cronograma[dia]:
                continue

            # Cabeçalho do dia
            day_style = ParagraphStyle(
                "day", parent=styles["Heading2"],
                fontSize=12, textColor=HexColor("#1e293b"),
                spaceBefore=10, spaceAfter=4
            )
            story.append(Paragraph(dia, day_style))

            data = [["Horário", "Disciplina", "Duração"]]
            for bloco in cronograma[dia]:
                data.append([
                    f"{bloco['inicio']} – {bloco['fim']}",
                    bloco["disciplina"],
                    bloco["duracao"]
                ])

            table = Table(data, colWidths=[4*cm, 10*cm, 3*cm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), HexColor("#6366f1")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#f8fafc"), colors.white]),
                ("PADDING", (0, 0), (-1, -1), 6),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            story.append(table)
            story.append(Spacer(1, 0.3*cm))

        # Resumo final
        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph("Resumo por Disciplina", styles["Heading2"]))

        resumo = {}
        for dia, blocos in cronograma.items():
            for b in blocos:
                resumo[b["disciplina"]] = resumo.get(b["disciplina"], 0) + b["duracao_min"]

        resumo_data = [["Disciplina", "Total Semanal"]]
        for nome, mins in sorted(resumo.items(), key=lambda x: -x[1]):
            h, m = mins // 60, mins % 60
            resumo_data.append([nome, f"{h}h{m:02d}min"])

        if len(resumo_data) > 1:
            t = Table(resumo_data, colWidths=[11*cm, 6*cm])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), HexColor("#10b981")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#f0fdf4"), colors.white]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(t)

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    except ImportError:
        # Fallback: gerar HTML simples como bytes
        html = f"<h1>Cronograma - {username}</h1>"
        for dia in DIAS_ORDEM:
            if dia in cronograma and cronograma[dia]:
                html += f"<h2>{dia}</h2><ul>"
                for b in cronograma[dia]:
                    html += f"<li>{b['inicio']}–{b['fim']}: {b['disciplina']} ({b['duracao']})</li>"
                html += "</ul>"
        return html.encode("utf-8")
