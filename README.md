# Data Pilot

Painel de vendas em Python que também conversa. O Python calcula, a IA só explica.

## Dados
`sales.csv`: 500 pedidos de uma loja (ficheiro fornecido no desafio da DIO). A limpeza converte datas, padroniza o status, remove duplicados e cria a coluna `receita`.

## Instalar e correr
```bash
pip install -r requirements.txt
cp .env.example .env   # preencher a chave do OpenRouter
streamlit run app.py
```
No Windows usa `copy` em vez de `cp`.

## Ferramentas do chat
Todas aceitam categoria e período (data de início e fim):
`receita_total`, `total_pedidos`, `ticket_medio`, `clientes_unicos`, `receita_por_cliente`, `taxa_cancelamento`, `receita_por_mes`, `top_cidades`.

## Melhorias
- Métrica nova: receita média por cliente.
- Gráfico novo: cinco cidades que mais vendem.
- Intenção nova: perguntas por período de datas.

## Prints
![Painel](prints/painel.png)
![Painel](prints/painel2.png)
![Conversa](prints/chat.png)
