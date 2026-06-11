# 📚 Organiza Aí Estudos

Sistema web para organização de estudos com login, rotina semanal, gestão de disciplinas e geração de cronograma com exportação em PDF.

## ✨ Funcionalidades

- 🔐 **Login/Cadastro** — Autenticação por usuário e senha
- 🏠 **Início** — Dashboard com resumo do progresso
- ⏰ **Rotina** — Cadastro de horários livres por dia da semana
- 📖 **Disciplinas** — Gerenciamento de matérias com prioridade e carga horária
- 🗓️ **Cronograma** — Geração automática + **exportação em PDF**

---

## 🚀 Deploy: GitHub + Render (PostgreSQL) + Streamlit Cloud

### 1. Criar repositório no GitHub

```bash
git init
git add .
git commit -m "feat: initial commit - Organiza Aí Estudos"
git remote add origin https://github.com/SEU_USUARIO/organiza-ai-estudos.git
git push -u origin main
```

---

### 2. Criar banco PostgreSQL no Render (gratuito)

1. Acesse [render.com](https://render.com) e crie uma conta
2. Clique em **New → PostgreSQL**
3. Preencha:
   - **Name:** `organiza-ai-db`
   - **Region:** escolha a mais próxima
   - **Plan:** Free
4. Clique em **Create Database**
5. Após criar, copie a **External Database URL** (começa com `postgresql://...`)

---

### 3. Deploy no Streamlit Cloud

1. Acesse [share.streamlit.io](https://share.streamlit.io) e faça login com GitHub
2. Clique em **New app**
3. Escolha o repositório `organiza-ai-estudos`
4. Configure:
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Vá em **Advanced settings → Secrets** e adicione:

```toml
DATABASE_URL = "postgresql://usuario:senha@host:5432/nome_banco"
```

> ⚠️ Cole a URL copiada do Render no campo acima

6. Clique em **Deploy!**

---

## 💻 Rodar localmente

```bash
# 1. Clone o repositório
git clone https://github.com/SEU_USUARIO/organiza-ai-estudos.git
cd organiza-ai-estudos

# 2. Instale as dependências
pip install -r requirements.txt

# 3. (Opcional) Configure .env para usar PostgreSQL local
# Sem DATABASE_URL, usará SQLite automaticamente

# 4. Execute
streamlit run app.py
```

---

## 🗂️ Estrutura do projeto

```
organiza-ai-estudos/
├── app.py                  # Entry point principal
├── requirements.txt
├── .streamlit/
│   └── config.toml         # Tema visual
├── pages/
│   ├── login.py            # Tela de login e cadastro
│   ├── sidebar.py          # Navegação lateral
│   ├── inicio.py           # Dashboard inicial
│   ├── rotina.py           # Horários livres
│   ├── disciplinas.py      # Gestão de matérias
│   └── cronograma.py       # Geração + PDF
└── utils/
    ├── auth.py             # Autenticação
    └── db.py               # PostgreSQL/SQLite
```

---

## 🔧 Variáveis de ambiente

| Variável | Descrição |
|----------|-----------|
| `DATABASE_URL` | URL de conexão PostgreSQL do Render. Se ausente, usa SQLite local. |

---

## 📦 Dependências

- `streamlit` — Framework web
- `psycopg2-binary` — Driver PostgreSQL
- `reportlab` — Geração de PDF
