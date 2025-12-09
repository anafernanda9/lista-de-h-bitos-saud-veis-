import streamlit as st
from datetime import date, timedelta
from collections import Counter
import random
import pandas as pd
import json
import os
import hashlib
import calendar

# ---------------------------
# Config
# ---------------------------
st.set_page_config(page_title="Planejador de Hábitos Saudáveis", layout="wide", initial_sidebar_state="expanded")

FILE_PERFIL = "perfil.json"

# ---------------------------
# Helpers JSON / Senha
# ---------------------------
def salvar_json(arquivo, dados):
    try:
        with open(arquivo, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        st.error(f"Erro ao salvar arquivo: {e}")
        return False

def carregar_json(arquivo):
    try:
        if os.path.exists(arquivo):
            with open(arquivo, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        st.error(f"Erro ao carregar arquivo: {e}")
    return None

def hash_senha(senha: str) -> str:
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()

# ---------------------------
# Inicializa session_state
# ---------------------------
if "perfil" not in st.session_state:
    st.session_state.perfil = carregar_json(FILE_PERFIL)

if "logado" not in st.session_state:
    st.session_state.logado = False

if "habitos" not in st.session_state:
    st.session_state.habitos = {
        "beber água": "Beber 3L de água",
        "caminhar": "Caminhar por 30 minutos",
    }

if "registros" not in st.session_state:
    st.session_state.registros = []

# inicializa com 4 slots fixos (1 por semana do mês)
if "tabela_mensal" not in st.session_state or not isinstance(st.session_state.tabela_mensal, list) or len(st.session_state.tabela_mensal) != 4:
    st.session_state.tabela_mensal = [{}, {}, {}, {}]

# ---------------------------
# Funções utilitárias
# ---------------------------
def data_iso_to_date(s):
    return date.fromisoformat(s)

def date_to_iso(d):
    return d.isoformat()

# ---------------------------
# Classe Planejador
# ---------------------------
class PlanejadorHabitos:
    def cadastrar_habito(self, nome: str, descricao: str):
        key = nome.strip().lower()
        if not key:
            st.error("Nome do hábito inválido.")
            return False
        if key in st.session_state.habitos:
            st.warning("Hábito já cadastrado.")
            return False
        st.session_state.habitos[key] = descricao.strip()
        st.success(f"Hábito '{nome.title()}' cadastrado.")
        return True

    def marcar_cumprimento(self, nome_habito: str, dt: date, cumpriu: bool):
        key = nome_habito.lower()
        iso = date_to_iso(dt)
        for i, (hab, d_iso, _) in enumerate(st.session_state.registros):
            if hab == key and d_iso == iso:
                st.session_state.registros[i] = (key, iso, cumpriu)
                return True
        st.session_state.registros.append((key, iso, cumpriu))
        return True

    def calcular_percentual(self, nome_habito: str = None):
        key = nome_habito.lower() if nome_habito else None
        registros_filtrados = [
            r for r in st.session_state.registros
            if key is None or r[0] == key
        ]
        total = len(registros_filtrados)
        cumpridos = sum(1 for _, _, ok in registros_filtrados if ok)
        pct = (cumpridos / total) * 100 if total > 0 else 0.0
        return pct, cumpridos, total

    def ranking(self):
        cumpridos = [hab for hab, _, ok in st.session_state.registros if ok]
        return Counter(cumpridos).most_common()

    def mensagem_motivacional(self):
        msgs = [
            "✨ Lembre-se: todo progresso, por menor que seja, é progresso!",
            "🚀 Mantenha o foco! Seus hábitos definem seu futuro.",
            "💡 A consistência é a chave. Continue firme!",
            "🌟 Um dia de cada vez. Você está indo muito bem!"
        ]
        return random.choice(msgs)

planj = PlanejadorHabitos()

# ---------------------------
# Decor / Header
# ---------------------------
st.markdown("""
<style>
.header-box {
  background: linear-gradient(90deg, #d4f5e3 0%, #f0fff4 100%);
  padding: 16px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.titulo-verde-escuro {
  color: #064d1c !important;
}

h1 { margin: 0; }
.small { color: #2f6f49; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="header-box"><h1 class="titulo-verde-escuro">🌿 Planejador de Hábitos Saudáveis</h1>'
    '<div class="small">Crie hábitos, marque seus progressos e acompanhe sua evolução.</div></div>',
    unsafe_allow_html=True
)
st.write("")

# ---------------------------
# Login / Cadastro
# ---------------------------
if not st.session_state.logado:
    tab1, tab2 = st.tabs(["🔐 Login", "🧾 Cadastro"])

    with tab1:
        st.subheader("Entrar no seu perfil")
        with st.form("login_form"):
            nome_login = st.text_input("Nome")
            senha_login = st.text_input("Senha", type="password")
            entrar = st.form_submit_button("Entrar")

        if entrar:
            perfil = st.session_state.perfil
            if perfil and nome_login.strip() == perfil.get("nome") and hash_senha(senha_login) == perfil.get("senha_hash"):
                st.session_state.logado = True
                st.success("Login realizado com sucesso!")
                st.rerun()
            else:
                st.error("Nome ou senha incorretos.")

    with tab2:
        st.subheader("Crie um novo perfil")
        with st.form("cadastro_form"):
            nome = st.text_input("Seu nome (será o login)")
            senha = st.text_input("Crie uma senha", type="password")
            confirmar = st.text_input("Confirmar senha", type="password")
            criar = st.form_submit_button("Criar perfil")

        if criar:
            if not nome.strip() or not senha.strip():
                st.error("Preencha nome e senha.")
            elif senha != confirmar:
                st.error("As senhas não coincidem.")
            else:
                perfil_novo = {"nome": nome.strip(), "senha_hash": hash_senha(senha)}
                if salvar_json(FILE_PERFIL, perfil_novo):
                    st.session_state.perfil = perfil_novo
                    st.session_state.logado = True
                    st.success("Perfil criado e logado!")
                    st.rerun()

    st.stop()

# ---------------------------
# Sidebar
# ---------------------------
with st.sidebar:
    st.markdown("### 👤 Perfil")
    st.write(f"**{st.session_state.perfil.get('nome')}**")

    if st.button("Sair"):
        st.session_state.logado = False
        st.rerun()

    st.markdown("---")
    st.header("➕ Cadastrar Novo Hábito")

    with st.form("form_cadastro_habito"):
        novo_habito = st.text_input("Nome do hábito").strip()
        descricao_habito = st.text_area("Descrição").strip()
        cadastrar_btn = st.form_submit_button("Cadastrar Hábito")
        if cadastrar_btn:
            planj.cadastrar_habito(novo_habito, descricao_habito)

    st.markdown("---")
    st.header("📋 Hábitos Cadastrados")
    for hab, desc in st.session_state.habitos.items():
        st.write(f"**{hab.title()}** — {desc if desc else '—'}")

# ---------------------------
# Main Content
# ---------------------------
col1, col2 = st.columns(2)

# COLUNA 1 — registros e métricas
with col1:
    st.header("📅 Marcar Cumprimento Diário")
    lista_habitos = list(st.session_state.habitos.keys())

    if not lista_habitos:
        st.info("Cadastre um hábito na barra lateral para começar.")
    else:
        with st.form("form_marcar_cumprimento"):
            habito_selecionado = st.selectbox("Selecione o Hábito:", lista_habitos)
            data_registro = st.date_input("Data do Registro:", date.today())
            cumpriu_radio = st.radio(
                f"Você cumpriu '{habito_selecionado.title()}' em {data_registro.isoformat()}?",
                ('Sim', 'Não'),
                index=0
            )
            marcar_btn = st.form_submit_button("Registrar")
            if marcar_btn:
                resultado = cumpriu_radio == 'Sim'
                planj.marcar_cumprimento(habito_selecionado, data_registro, resultado)
                if resultado:
                    st.balloons()
                    st.info(planj.mensagem_motivacional())
                st.success("Registro salvo!")

    st.markdown("---")
    st.header("📊 Porcentagem de Cumprimento")

    total_percentual = 0.0
    detalhes_individuais = []
    total_habitos = len(lista_habitos)

    for hab in lista_habitos:
        percent, cumprido, total = planj.calcular_percentual(hab)
        total_percentual += percent
        detalhes_individuais.append({'habito': hab, 'percent': percent, 'cumprido': cumprido, 'total': total})

    percentual_geral = (total_percentual / total_habitos) if total_habitos > 0 else 0.0

    st.metric(label="Taxa de Sucesso Geral", value=f"{percentual_geral:.2f}%")
    st.progress(min(max(percentual_geral / 100, 0.0), 1.0))

    with st.expander("Ver Percentual Individual"):
        for det in detalhes_individuais:
            pct_norm = min(max(det['percent'] / 100, 0.0), 1.0)
            st.write(f"**{det['habito'].title()}** — {det['percent']:.2f}% ({det['cumprido']}/{det['total']})")
            st.progress(pct_norm)

# ---------------------------------------------------
# COLUNA 2 — TABELAS ORGANIZADAS EM EXPANDERS
# ---------------------------------------------------
with col2:
    st.header("📅 Evolução — Semanas do Mês e Mês Completo")

    hoje = date.today()
    semana_atual_inicio = hoje - timedelta(days=hoje.weekday())

    # -------------------------
    # 📘 TABELAS SEMANAIS
    # -------------------------
    st.subheader("📘 Semanas do Mês (1ª → 4ª) — dias 1-7 / 8-14 / 15-21 / 22-fim")

    semanas_semanais = []

    ano = hoje.year
    mes = hoje.month
    ultimo_dia_mes = calendar.monthrange(ano, mes)[1]
    inicio_mes = date(ano, mes, 1)
    fim_mes = date(ano, mes, ultimo_dia_mes)

    blocos = [
        (inicio_mes, min(inicio_mes + timedelta(days=6), fim_mes)),
        (inicio_mes + timedelta(days=7), min(inicio_mes + timedelta(days=13), fim_mes)),
        (inicio_mes + timedelta(days=14), min(inicio_mes + timedelta(days=20), fim_mes)),
        (inicio_mes + timedelta(days=21), fim_mes)
    ]

    nomes_semanas = [
        "1ª Semana do Mês (01–07)",
        "2ª Semana do Mês (08–14)",
        "3ª Semana do Mês (15-21)",
        f"4ª Semana do Mês (22–{fim_mes.day:02d})"
    ]

    # -------------------------------------------------------
    # 🔥 FUNÇÕES PARA SALVAR SEMANAS NA TABELA MENSAL (POR ÍNDICE FIXO)
    # -------------------------------------------------------
    def semana_foi_concluida(tabela_semana):
        for hab in tabela_semana:
            for d in tabela_semana[hab]:
                if tabela_semana[hab][d] == "":
                    return False
        return True

    def salvar_semana_concluida(idx_block, dias_semana, tabela_semana):
        """
        Salva a semana no índice idx_block (0..3) correspondente à semana do mês.
        """
        # normaliza idx_block
        if idx_block < 0:
            return
        if idx_block > 3:
            return

        semana_formatada = {
            hab: {date_to_iso(d): tabela_semana[hab][d] for d in dias_semana}
            for hab in tabela_semana
        }

        # garante 4 slots
        if "tabela_mensal" not in st.session_state or not isinstance(st.session_state.tabela_mensal, list) or len(st.session_state.tabela_mensal) != 4:
            st.session_state.tabela_mensal = [{}, {}, {}, {}]

        # proteção contra dados mal formatados no slot atual
        slot_atual = st.session_state.tabela_mensal[idx_block]
        if slot_atual and isinstance(slot_atual, dict):
            # compara chaves para evitar sobrescrever se for exatamente a mesma semana
            try:
                primeira_chave = next(iter(slot_atual))
                if isinstance(slot_atual[primeira_chave], dict):
                    chaves_existentes = list(slot_atual[primeira_chave].keys())
                    nova_chaves = list(semana_formatada[next(iter(semana_formatada))].keys())
                    if chaves_existentes == nova_chaves:
                        return  # já salvo exatamente igual
            except Exception:
                pass

        # salva/substitui no índice correspondente (1->slot0, 2->slot1, ...)
        st.session_state.tabela_mensal[idx_block] = semana_formatada

    # -------------------------------------------------------
    # PROCESSA CADA SEMANA DO MÊS
    # -------------------------------------------------------

    for idx_block, (inicio_sem, fim_sem) in enumerate(blocos):

        dias_semana_i = []
        d = inicio_sem
        while d <= fim_sem:
            dias_semana_i.append(d)
            d += timedelta(days=1)

        tabela_i = {
            hab: {dia: "" for dia in dias_semana_i}
            for hab in st.session_state.habitos.keys()
        }

        for hab, d_iso, cumpriu in st.session_state.registros:
            d_reg = data_iso_to_date(d_iso)
            if d_reg in dias_semana_i and hab in tabela_i:
                tabela_i[hab][d_reg] = "✓" if cumpriu else "✗"

        # salva no slot fixo correspondente (0..3)
        if semana_foi_concluida(tabela_i):
            salvar_semana_concluida(idx_block, dias_semana_i, tabela_i)

        semanas_semanais.append((idx_block, dias_semana_i, tabela_i))

    # EXIBIR AS SEMANAS EM ORDEM (1 → 4)
    for idx, (num, dias_semana_i, tabela_i) in enumerate(semanas_semanais):
        nome_semana = nomes_semanas[idx]
        titulo = f"📅 {nome_semana} — {dias_semana_i[0].strftime('%d/%m')} até {dias_semana_i[-1].strftime('%d/%m')}"

        with st.expander(titulo):
            df_sem = pd.DataFrame({
                hab.title(): [tabela_i[hab][dia] for dia in dias_semana_i]
                for hab in tabela_i
            }, index=[d.strftime("%a (%d/%m)") for d in dias_semana_i])

            st.dataframe(df_sem, use_container_width=True)

    st.markdown("---")

    # -------------------------------------------------------
    # 📗 TABELA MENSAL (SLOTS FIXOS: 1→4 na ordem)
    # -------------------------------------------------------

    st.subheader("📗 Tabela Mensal (Semanas 1 → 4 - Ordem Fixa)")

    # garante 4 slots fixos antes de exibir
    if "tabela_mensal" not in st.session_state or not isinstance(st.session_state.tabela_mensal, list) or len(st.session_state.tabela_mensal) != 4:
        st.session_state.tabela_mensal = [{}, {}, {}, {}]

    ultimas_4 = st.session_state.tabela_mensal  # ordem fixa: índice 0 = Semana Mensal 1

    for i, semana in enumerate(ultimas_4, start=1):
        with st.expander(f"📆 Semana Mensal {i}"):
            if not semana:
                st.info("Semana ainda não concluída.")
                continue

            primeira_hab = next(iter(semana))
            datas_semana = list(semana[primeira_hab].keys())

            index = []
            for d in datas_semana:
                try:
                    d2 = data_iso_to_date(d)
                    index.append(d2.strftime("%a (%d/%m)"))
                except:
                    index.append(str(d))

            df_mes = pd.DataFrame({
                hab.title(): [semana[hab][dia] for dia in datas_semana]
                for hab in semana
            }, index=index)

            st.dataframe(df_mes, use_container_width=True)

    st.markdown("---")

    # -------------------------------------------------------
    # RANKING
    # -------------------------------------------------------
    st.header("🏆 Ranking dos Hábitos")

    ranking = planj.ranking()

    if ranking:
        df_rank = pd.DataFrame([{'Hábito': hab.title(), 'Vezes Cumprido': cont} for hab, cont in ranking])
        st.dataframe(df_rank, use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum hábito cumprido ainda para gerar ranking.")
