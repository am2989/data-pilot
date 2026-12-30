"""Chat com chamada de ferramentas através do OpenRouter."""
import json, os
from dotenv import load_dotenv
from openai import OpenAI
import metricas

load_dotenv()

DESCRICOES = {
    "receita_total": "Receita (faturação, vendas em valor) dos pedidos concluídos.",
    "total_pedidos": "Número de pedidos concluídos.",
    "ticket_medio": "Valor médio por pedido concluído.",
    "clientes_unicos": "Número de clientes diferentes com pedidos concluídos.",
    "receita_por_cliente": "Receita média por cliente.",
    "taxa_cancelamento": "Percentagem de pedidos cancelados.",
    "receita_por_mes": "Receita mês a mês. Usar para evolução ou melhor/pior mês.",
    "top_cidades": "As cinco cidades com maior receita.",
}
PARAMETROS = {"type": "object", "properties": {
    "categoria": {"type": "string", "enum": metricas.CATEGORIAS},
    "data_inicio": {"type": "string", "description": "AAAA-MM-DD"},
    "data_fim": {"type": "string", "description": "AAAA-MM-DD"},
}}
FERRAMENTAS = [{"type": "function", "function": {
    "name": n, "description": d, "parameters": PARAMETROS}} for n, d in DESCRICOES.items()]

SISTEMA = (f"És um analista de vendas. Responde em português. Os dados vão de "
           f"{metricas.DF['data'].min():%Y-%m-%d} a {metricas.DF['data'].max():%Y-%m-%d}; "
           "valores em reais (R$). Usa sempre as ferramentas para obter números e nunca "
           "os inventes nem calcules. Se nenhuma ferramenta responder, di-lo.")

def executar(nome, argumentos):
    if nome not in DESCRICOES:
        return {"erro": "ferramenta desconhecida"}
    try:
        args = {k: v for k, v in json.loads(argumentos or "{}").items() if v}
        return {"resultado": getattr(metricas, nome)(**args), "filtros": args}
    except (ValueError, TypeError, AttributeError) as e:
        return {"erro": str(e)}

def responder(historico, cliente=None):
    cliente = cliente or OpenAI(base_url="https://openrouter.ai/api/v1",
                                api_key=os.getenv("OPENROUTER_API_KEY"))
    mensagens = [{"role": "system", "content": SISTEMA}, *historico]
    usou = False
    for _ in range(5):
        msg = cliente.chat.completions.create(
            model=os.getenv("OPENROUTER_MODEL", "openrouter/free"),
            messages=mensagens, tools=FERRAMENTAS).choices[0].message
        if not msg.tool_calls:
            if not usou:
                return (msg.content or "") + "\n\n*Aviso: resposta sem consulta aos dados.*"
            return msg.content or "O modelo não devolveu texto. Tenta de novo."
        usou = True
        mensagens.append(msg.model_dump(exclude_none=True))
        for c in msg.tool_calls:
            r = executar(c.function.name, c.function.arguments)
            mensagens.append({"role": "tool", "tool_call_id": c.id,
                              "content": json.dumps(r, ensure_ascii=False)})
    return "Não consegui concluir a resposta. Reformula a pergunta."
