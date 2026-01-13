import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# -----------------------------
# BANCO DE DADOS
# -----------------------------
conn = sqlite3.connect("financeiro.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS movimentacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mes TEXT,
    descricao TEXT,
    tipo TEXT,
    categoria TEXT,
    valor REAL,
    observacao TEXT
)
""")
conn.commit()

# -----------------------------
# INTERFACE
# -----------------------------
st.set_page_config(page_title="Financeiro Pessoal", layout="centered")
st.title("💰 Controle Financeiro Mensal")

menu = st.sidebar.radio(
    "Menu",
    ["Nova Movimentação", "Resumo Mensal", "Histórico"]
)

# -----------------------------
# NOVA MOVIMENTAÇÃO
# -----------------------------
if menu == "Nova Movimentação":
    st.subheader("📝 Registrar movimentação")

    mes = st.text_input("Mês (YYYY-MM)", value=date.today().strftime("%Y-%m"))
    descricao = st.text_input("Descrição")
    tipo = st.selectbox("Tipo", ["SAIDA", "ENTRADA"])
    categoria = st.selectbox(
        "Categoria",
        ["FIXA", "PARCELA", "VARIÁVEL"]
    )
    valor = st.number_input("Valor (R$)", min_value=0.0, step=0.01)
    observacao = st.text_input("Observação (opcional)")

    if st.button("Salvar"):
        if not descricao or valor <= 0:
            st.error("Preencha descrição e valor.")
        else:
            cur.execute(
                """
                INSERT INTO movimentacoes
                (mes, descricao, tipo, categoria, valor, observacao)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (mes, descricao, tipo, categoria, valor, observacao)
            )
            conn.commit()
            st.success("Movimentação registrada com sucesso!")

# -----------------------------
# RESUMO MENSAL
# -----------------------------
if menu == "Resumo Mensal":
    st.subheader("📊 Resumo mensal")

    df = pd.read_sql("SELECT * FROM movimentacoes", conn)

    if df.empty:
        st.info("Nenhuma movimentação registrada.")
    else:
        mes = st.selectbox("Selecione o mês", sorted(df["mes"].unique()))
        df_mes = df[df["mes"] == mes]

        entradas = df_mes[df_mes["tipo"] == "ENTRADA"]["valor"].sum()
        saidas = df_mes[df_mes["tipo"] == "SAIDA"]["valor"].sum()
        saldo = entradas - saidas

        col1, col2, col3 = st.columns(3)
        col1.metric("🟢 Entradas", f"R$ {entradas:.2f}")
        col2.metric("🔴 Saídas", f"R$ {saidas:.2f}")
        col3.metric("💰 Saldo", f"R$ {saldo:.2f}")

        st.subheader("Saídas por categoria")
        resumo = df_mes[df_mes["tipo"] == "SAIDA"].groupby("categoria")["valor"].sum()
        st.bar_chart(resumo)

# -----------------------------
# HISTÓRICO
# -----------------------------
if menu == "Histórico":
    st.subheader("📂 Histórico completo")

    df = pd.read_sql(
        "SELECT mes, descricao, tipo, categoria, valor, observacao FROM movimentacoes ORDER BY mes DESC",
        conn
    )
    st.dataframe(df)
