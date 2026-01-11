from langgraph.graph import END, START, StateGraph
#from langgraph.store.memory import InMemoryStore
from langgraph.checkpoint.memory import InMemorySaver
from app.utils.langgraph_nodes import (
    State, nodo_crear, nodo_consultar, nodo_editar, nodo_add_presupuesto,
    nodo_edit_presupuesto, nodo_delete_presupuesto, nodo_delete_solicitud,
    nodo_ayuda, select_node, route_query, nodo_conversar, nodo_add_gasto,
    nodo_admin_estado, nodo_admin_consultar
)
import base64
import json

def get_user_info_from_token(token: str) -> dict:
    try:
        payload = token.split(".")[1]
        padding = '=' * (-len(payload) % 4)
        payload += padding
        decoded = base64.urlsafe_b64decode(payload)
        data = json.loads(decoded)
        return {
            "user_id": str(data.get("sub", "anon")),
            "admin": data.get("admin", False)
        }
    except Exception:
        return {"user_id": "anon", "admin": False}

#in_memory_store = InMemoryStore() posible uso como una base de datos en memoria para almacenar información estructurada (memorias) asociada a usuarios, contextos, etc.
checkpointer = InMemorySaver()

graph = StateGraph(State)
graph.add_node("route_query", route_query)  # select_node debe rutear a los nodos correctos
graph.add_node("nodo_crear", nodo_crear)
graph.add_node("nodo_consultar", nodo_consultar)
graph.add_node("nodo_editar", nodo_editar)
graph.add_node("nodo_add_presupuesto", nodo_add_presupuesto)
graph.add_node("nodo_edit_presupuesto", nodo_edit_presupuesto)
graph.add_node("nodo_delete_presupuesto", nodo_delete_presupuesto)
graph.add_node("nodo_delete_solicitud", nodo_delete_solicitud)
graph.add_node("nodo_ayuda", nodo_ayuda)
graph.add_node("nodo_conversar", nodo_conversar)
graph.add_node("nodo_add_gasto", nodo_add_gasto)
graph.add_node("nodo_admin_estado", nodo_admin_estado)
graph.add_node("nodo_admin_consultar", nodo_admin_consultar)

graph.add_edge(START, "route_query")
graph.add_conditional_edges("route_query", select_node)
graph.add_edge("nodo_crear", END)
graph.add_edge("nodo_consultar", END)
graph.add_edge("nodo_editar", END)
graph.add_edge("nodo_add_presupuesto", END)
graph.add_edge("nodo_edit_presupuesto", END)
graph.add_edge("nodo_delete_presupuesto", END)
graph.add_edge("nodo_delete_solicitud", END)
graph.add_edge("nodo_ayuda", END)
graph.add_edge("nodo_conversar", END)
graph.add_edge("nodo_add_gasto", END)
graph.add_edge("nodo_admin_estado", END)
graph.add_edge("nodo_admin_consultar", END)

app = graph.compile(checkpointer=checkpointer)

async def run_graph_router(user_query: str, token: str = "", messages: list = None):
    user_info = get_user_info_from_token(token)
    config = {"configurable": {"thread_id": user_info["user_id"], "user_id": user_info["user_id"], "admin": user_info["admin"]}}
    if messages is None:
        messages = []
    messages = messages + [{"role": "user", "content": user_query}]
    state = await app.ainvoke({"query": user_query, "token": token, "messages": messages}, config=config)
    respuesta = state.get("respuesta", "No se pudo obtener respuesta del bot.")
    historial = state.get("messages", messages)
    return respuesta, historial