import os
import plotly.express as px
import streamlit as st
import metricas
from chat import responder

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")

def reais(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

menu = st.sidebar.radio("Menu", ["Painel", "Conversa"])

if menu == "Painel":
    st.title("📊 Data Pilot")
    escolha = st.selectbox("Categoria", ["Todas", *metricas.CATEGORIAS])
    f = {} if escolha == "Todas" else {"categoria": escolha}

    c = st.columns(3)
    c[0].metric("Receita total", reais(metricas.receita_total(**f)))
    c[1].metric("Pedidos", metricas.total_pedidos(**f))
    c[2].metric("Ticket médio", reais(metricas.ticket_medio(**f)))
    c = st.columns(3)
    c[0].metric("Clientes únicos", metricas.clientes_unicos(**f))
    c[1].metric("Receita média por cliente", reais(metricas.receita_por_cliente(**f)))
    c[2].metric("Taxa de cancelamento", f"{metricas.taxa_cancelamento(**f):.2f}%".replace(".", ","))

    mes = metricas.receita_por_mes(**f)
    st.plotly_chart(px.bar(x=list(mes), y=list(mes.values()), title="Receita por mês",
                           labels={"x": "Mês", "y": "R$"}).update_xaxes(type="category"))
    cid = metricas.top_cidades(**f)
    st.plotly_chart(px.bar(x=list(cid), y=list(cid.values()), title="Top 5 cidades",
                           labels={"x": "Cidade", "y": "R$"}))
else:
    st.title("💬 Conversa com os dados")
    if not os.getenv("OPENROUTER_API_KEY"):
        st.warning("Falta a OPENROUTER_API_KEY no ficheiro .env")
        st.stop()
    historico = st.session_state.setdefault("historico", [])
    for m in historico:
        st.chat_message(m["role"]).write(m["content"].replace("$", "\\$"))
    if pergunta := st.chat_input("Qual foi a receita de Eletrônicos?"):
        st.chat_message("user").write(pergunta)
        try:
            with st.spinner("A consultar os dados..."):
                resposta = responder([*historico, {"role": "user", "content": pergunta}])
        except Exception as e:
            st.error(f"O modelo falhou, tenta de novo. Detalhe: {e}")
        else:
            st.chat_message("assistant").write(resposta.replace("$", "\\$"))
            historico += [{"role": "user", "content": pergunta},
                          {"role": "assistant", "content": resposta}]
