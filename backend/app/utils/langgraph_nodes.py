import json
import re
from typing import TypedDict, List, Dict

from app.utils.prompts import (
    prompt_crear, prompt_consultar, prompt_editar,
    prompt_add_presupuesto, prompt_edit_presupuesto,
    prompt_delete_presupuesto, prompt_delete_solicitud, prompt_ayuda, prompt_conversar,
    prompt_add_gasto, prompt_admin_estado, prompt_admin_consultar
)
from app.utils.agent_tools import (
    crear_solicitud, obtener_solicitudes, editar_solicitud,
    add_presupuesto, edit_presupuesto, delete_presupuesto,
    delete_solicitud, buscar_presupuestos_por_solicitud_categoria,
    buscar_solicitud_por_contexto, add_gasto, admin_cambiar_estado, admin_get_all_solicitudes
)
from app.utils.llm_instance import llama_llm
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser

# LLM y chains
llm = llama_llm

prompt_crear_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_crear),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_consultar_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_consultar),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_editar_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_editar),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_conversar_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_conversar),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_add_presupuesto_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_add_presupuesto),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_edit_presupuesto_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_edit_presupuesto),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_delete_presupuesto_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_delete_presupuesto),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_delete_solicitud_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_delete_solicitud),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_ayuda_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_ayuda),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_add_gasto_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_add_gasto),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_admin_estado_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_admin_estado),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])
prompt_admin_consultar_chain = ChatPromptTemplate.from_messages([
    ("system", prompt_admin_consultar),
    MessagesPlaceholder("messages"),
    ("human", "{query}"),
])

chain_crear = prompt_crear_chain | llm | StrOutputParser()
chain_consultar = prompt_consultar_chain | llm | StrOutputParser()
chain_editar = prompt_editar_chain | llm | StrOutputParser()
chain_conversar = prompt_conversar_chain | llm | StrOutputParser()
chain_add_presupuesto = prompt_add_presupuesto_chain | llm | StrOutputParser()
chain_edit_presupuesto = prompt_edit_presupuesto_chain | llm | StrOutputParser()
chain_delete_presupuesto = prompt_delete_presupuesto_chain | llm | StrOutputParser()
chain_delete_solicitud = prompt_delete_solicitud_chain | llm | StrOutputParser()
chain_ayuda = prompt_ayuda_chain | llm | StrOutputParser()
chain_add_gasto = prompt_add_gasto_chain | llm | StrOutputParser()
chain_admin_estado = prompt_admin_estado_chain | llm | StrOutputParser()
chain_admin_consultar = prompt_admin_consultar_chain | llm | StrOutputParser()

# Estado y nodos
class State(TypedDict):
    query: str
    destino: str
    respuesta: str
    token: str
    messages: List[Dict] 

async def route_query(state: State, config):
    # Usa el historial para clasificar la intención
    route_prompt = ChatPromptTemplate.from_messages([
        ("system", """
    Eres un clasificador de intenciones para solicitudes de viáticos.
    Dado el historial de la conversación y el mensaje más reciente, responde SOLO con una de estas palabras: crear, consultar, editar, añadir_presupuesto, editar_presupuesto, eliminar_presupuesto, eliminar_solicitud, añadir_gasto, ayuda, conversar, admin_estado, admin_consultar.
    No expliques tu respuesta. No agregues texto adicional.
    Si el mensaje es solo un saludo o charla general, responde: conversar.
    Si el usuario pide ayuda, contexto, instrucciones o pregunta cómo hacer algo (por ejemplo, '¿Cómo elimino una solicitud?'), responde: ayuda.
    """),
        MessagesPlaceholder("messages"),
        ("human", "{query}"),
    ])
    route_chain = route_prompt | llm | StrOutputParser()
    destino = await route_chain.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    destino = destino.strip().lower()
    intenciones_validas = (
        "crear", "consultar", "editar", "añadir_presupuesto", "editar_presupuesto",
        "eliminar_presupuesto", "eliminar_solicitud", "añadir_gasto", "ayuda",
        "admin_estado", "admin_consultar"
    )
    if destino not in intenciones_validas:
        destino = "conversar"
    print("route_query recibió:", state["query"])
    print("route_query detectó intención:", destino)
    return {"destino": destino}

async def nodo_ayuda(state: State, config):
    respuesta = await chain_ayuda.ainvoke({
        "query": state["query"],
        "messages": state.get("messages", [])
    }, config)
    return {"respuesta": respuesta, "messages": state.get("messages", [])}

async def nodo_crear(state: State, config):
    respuesta_llm = await chain_crear.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        if match:
            datos = json.loads(match.group())
            args = {"data": datos, "token": state.get("token", "")}
            resultado = await crear_solicitud(args)
            return {"respuesta": f"Solicitud creada: {resultado}", "messages": state.get("messages", [])}
        else:
            return {"respuesta": respuesta_llm, "messages": state.get("messages", [])}
    except Exception as e:
        return {"respuesta": f"Error al crear solicitud: {e}", "messages": state.get("messages", [])}

async def nodo_consultar(state: State, config):
    respuesta_llm = await chain_consultar.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        datos = json.loads(match.group()) if match else {}
        datos["token"] = state.get("token", "")
        resultado = await obtener_solicitudes(datos)
        if isinstance(resultado, dict) and "error" in resultado:
            return {"respuesta": f"Error al consultar solicitudes: {resultado['error']}", "messages": state.get("messages", [])}
        if isinstance(resultado, list) and resultado:
            resumen = "\n\n".join(
                f"ID: {s.get('id', '-')}\n"
                f"Destino: {s.get('destino', '-')}\n"
                f"Motivo: {s.get('motivo', '-')}\n"
                f"Salida: {s.get('salida_fecha', '-')}\n"
                f"Regreso: {s.get('regreso_fecha', '-')}\n"
                f"Presupuestos:\n" +
                (
                    "\n".join(
                        f"  - Categoría: {p.get('categoria', '-')}, Monto: {p.get('monto_total', '-')}"
                        for p in s.get('presupuestos', [])
                    ) if s.get('presupuestos') else "  - Sin presupuestos"
                )
                for s in resultado
            )
            return {"respuesta": f"Solicitudes encontradas:\n{resumen}", "messages": state.get("messages", [])}
        return {"respuesta": "No se encontraron solicitudes.", "messages": state.get("messages", [])}
    except Exception as e:
        return {"respuesta": f"Error al consultar solicitudes: {e}", "messages": state.get("messages", [])}

async def nodo_editar(state: State, config):
    respuesta_llm = await chain_editar.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        if not match:
            return {"respuesta": respuesta_llm, "messages": state.get("messages", [])}
        datos = json.loads(match.group())
        datos["token"] = state.get("token", "")
        if "solicitud_id" not in datos or not datos["solicitud_id"]:
            res = await buscar_solicitud_por_contexto(state)
            res["messages"] = state.get("messages", [])
            return res
        # Validar estado de la solicitud
        consulta = await obtener_solicitudes({"filtros": {"id": datos["solicitud_id"]}, "token": datos["token"]})
        if isinstance(consulta, list) and consulta:
            original = consulta[0]
            estado = original.get("estado", "")
            if estado in ["Aprobada", "Terminada"]:
                return {"respuesta": f"No se puede editar la solicitud porque está en estado '{estado}'. Solo se puede editar si está en estado 'Enviada' o 'Rechazada'.", "messages": state.get("messages", [])}
            campos_obligatorios = ["destino", "motivo", "medio_transporte", "viaja_en_avion", "salida_fecha", "regreso_fecha"]
            data_edit = datos.get("data", {})
            for campo in campos_obligatorios:
                if campo not in data_edit or not data_edit[campo]:
                    data_edit[campo] = original.get(campo)
            datos["data"] = data_edit
        else:
            return {"respuesta": "No se pudo obtener la solicitud original para completar los datos.", "messages": state.get("messages", [])}
        resultado = await editar_solicitud(datos)
        if isinstance(resultado, dict) and "error" in resultado:
            return {"respuesta": f"Error al editar solicitud: {resultado['error']}", "messages": state.get("messages", [])}
        return {"respuesta": f"Solicitud editada: {resultado}", "messages": state.get("messages", [])}
    except Exception as e:
        return {"respuesta": f"Error al editar solicitud: {e}", "messages": state.get("messages", [])}

async def nodo_delete_solicitud(state: State, config):
    respuesta_llm = await chain_delete_solicitud.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        if match:
            datos = json.loads(match.group())
            datos["token"] = state.get("token", "")
            if datos.get("solicitud_id") == 123 or not isinstance(datos.get("solicitud_id"), int):
                res = await buscar_solicitud_por_contexto(state)
                res["messages"] = state.get("messages", [])
                return res
            # Validar estado de la solicitud
            consulta = await obtener_solicitudes({"filtros": {"id": datos["solicitud_id"]}, "token": datos["token"]})
            if isinstance(consulta, list) and consulta:
                estado = consulta[0].get("estado", "")
                if estado in ["Aprobada", "Terminada"]:
                    return {"respuesta": f"No se puede eliminar la solicitud porque está en estado '{estado}'. Solo se puede eliminar si está en estado 'Enviada' o 'Rechazada'.", "messages": state.get("messages", [])}
            resultado = await delete_solicitud(datos)
            return {"respuesta": f"Solicitud eliminada: {resultado}", "messages": state.get("messages", [])}
        else:
            res = await buscar_solicitud_por_contexto(state)
            res["messages"] = state.get("messages", [])
            return res
    except Exception as e:
        return {"respuesta": f"Error al eliminar solicitud: {e}", "messages": state.get("messages", [])}

async def nodo_add_presupuesto(state: State, config):
    respuesta_llm = await chain_add_presupuesto.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        if match:
            datos = json.loads(match.group())
            datos["token"] = state.get("token", "")
            if (
                datos.get("solicitud_id")
                and isinstance(datos["solicitud_id"], int)
                and datos["solicitud_id"] > 0
                and datos["solicitud_id"] != 123
            ):
                # Validar estado de la solicitud
                consulta = await obtener_solicitudes({"filtros": {"id": datos["solicitud_id"]}, "token": datos["token"]})
                if isinstance(consulta, list) and consulta:
                    estado = consulta[0].get("estado", "")
                    if estado in ["Aprobada", "Terminada"]:
                        return {"respuesta": f"No se puede añadir presupuesto porque la solicitud está en estado '{estado}'. Solo se puede añadir si está en estado 'Enviada' o 'Rechazada'.", "messages": state.get("messages", [])}
                resultado = await add_presupuesto(datos)
                return {"respuesta": f"Presupuesto añadido: {resultado}", "messages": state.get("messages", [])}
        destino_match = re.search(r"destino\s*(?:a|es|de la solicitud es|de la solicitud sea|:)?\s*([a-zA-ZáéíóúÁÉÍÓÚñÑ ]+)", state["query"], re.IGNORECASE)
        categoria_match = re.search(r"(hospedaje|transporte|alimentaci[oó]n|miscel[aá]neos)", state["query"], re.IGNORECASE)
        monto_match = re.search(r"monto\s*(?:a|es|:)?\s*(\d+)", state["query"], re.IGNORECASE)
        destino = destino_match.group(1).strip() if destino_match else None
        categoria = categoria_match.group(1).capitalize() if categoria_match else None
        monto = int(monto_match.group(1)) if monto_match else None
        from app.utils.agent_tools import normaliza, obtener_solicitudes
        solicitudes = await obtener_solicitudes({"token": state.get("token", "")})
        destino_norm = normaliza(destino)
        coincidencias = [
            s for s in solicitudes
            if destino and destino_norm in normaliza(s.get("destino", ""))
        ]
        if coincidencias:
            if len(coincidencias) == 1:
                s = coincidencias[0]
                # Validar estado de la solicitud
                estado = s.get("estado", "")
                if estado in ["Aprobada", "Terminada"]:
                    return {"respuesta": f"No se puede añadir presupuesto porque la solicitud está en estado '{estado}'. Solo se puede añadir si está en estado 'Enviada' o 'Rechazada'.", "messages": state.get("messages", [])}
                if categoria and monto is not None:
                    datos = {
                        "token": state.get("token", ""),
                        "solicitud_id": s["id"],
                        "categoria": categoria,
                        "monto_total": monto
                    }
                    resultado = await add_presupuesto(datos)
                    return {"respuesta": f"Presupuesto añadido: {resultado}", "messages": state.get("messages", [])}
                else:
                    return {"respuesta": f"Para añadir el presupuesto a la solicitud con destino {s['destino']} (ID: {s['id']}), dime la categoría y el monto.", "messages": state.get("messages", [])}
            else:
                resumen = "\n".join(
                    f"ID: {s['id']} | Destino: {s['destino']} | Motivo: {s['motivo']} | Salida: {s['salida_fecha']} | Regreso: {s['regreso_fecha']}"
                    for s in coincidencias
                )
                return {"respuesta": f"Encontré estas solicitudes:\n{resumen}\nPor favor, dime el ID de la solicitud a la que quieres añadir el presupuesto, la categoría y el monto.", "messages": state.get("messages", [])}
        else:
            return {"respuesta": "No encontré ninguna solicitud que coincida con tu búsqueda para añadir el presupuesto.", "messages": state.get("messages", [])}
    except Exception as e:
        return {"respuesta": f"Error al añadir presupuesto: {e}", "messages": state.get("messages", [])}

async def nodo_edit_presupuesto(state: dict, config):
    respuesta_llm = await chain_edit_presupuesto.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        if match:
            datos = json.loads(match.group())
            datos["token"] = state.get("token", "")
            if (
                datos.get("presupuesto_id")
                and isinstance(datos["presupuesto_id"], int)
                and datos["presupuesto_id"] > 0
                and datos["presupuesto_id"] != 123
                and datos.get("solicitud_id")
                and isinstance(datos["solicitud_id"], int)
                and datos["solicitud_id"] > 0
                and datos["solicitud_id"] != 456
                and datos.get("categoria")
                and datos.get("monto_total") is not None
            ):
                # Validar estado de la solicitud
                consulta = await obtener_solicitudes({"filtros": {"id": datos["solicitud_id"]}, "token": datos["token"]})
                if isinstance(consulta, list) and consulta:
                    estado = consulta[0].get("estado", "")
                    if estado in ["Aprobada", "Terminada"]:
                        return {"respuesta": f"No se puede editar el presupuesto porque la solicitud está en estado '{estado}'. Solo se puede editar si está en estado 'Enviada' o 'Rechazada'.", "messages": state.get("messages", [])}
                resultado = await edit_presupuesto(datos)
                return {"respuesta": f"Presupuesto editado: {resultado}", "messages": state.get("messages", [])}
        destino_match = re.search(r"destino\s*(?:a|es|de la solicitud es|de la solicitud sea|:)?\s*([a-zA-ZáéíóúÁÉÍÓÚñÑ ]+)", state["query"], re.IGNORECASE)
        categoria_match = re.search(r"(hospedaje|transporte|alimentaci[oó]n|miscel[aá]neos)", state["query"], re.IGNORECASE)
        monto_match = re.search(r"monto\s*(?:a|es|:)?\s*(\d+)", state["query"], re.IGNORECASE)
        destino = destino_match.group(1).strip() if destino_match else None
        categoria = categoria_match.group(1).capitalize() if categoria_match else None
        monto = int(monto_match.group(1)) if monto_match else None
        from app.utils.agent_tools import normaliza, buscar_presupuestos_por_solicitud_categoria
        presupuestos = await buscar_presupuestos_por_solicitud_categoria(state.get("token", ""), destino, categoria)
        if presupuestos:
            if len(presupuestos) == 1:
                p = presupuestos[0]
                # Validar estado de la solicitud
                consulta = await obtener_solicitudes({"filtros": {"id": p["solicitud_id"]}, "token": state.get("token", "")})
                if isinstance(consulta, list) and consulta:
                    estado = consulta[0].get("estado", "")
                    if estado in ["Aprobada", "Terminada"]:
                        return {"respuesta": f"No se puede editar el presupuesto porque la solicitud está en estado '{estado}'. Solo se puede editar si está en estado 'Enviada' o 'Rechazada'.", "messages": state.get("messages", [])}
                if monto is not None:
                    datos = {
                        "token": state.get("token", ""),
                        "presupuesto_id": p["presupuesto_id"],
                        "solicitud_id": p["solicitud_id"],
                        "categoria": p["categoria"],
                        "monto_total": monto
                    }
                    resultado = await edit_presupuesto(datos)
                    return {"respuesta": f"Presupuesto editado: {resultado}", "messages": state.get("messages", [])}
                else:
                    return {"respuesta": f"Para editar el presupuesto de {p['categoria']} en {p['destino']} (ID: {p['presupuesto_id']}), dime el nuevo monto.", "messages": state.get("messages", [])}
            else:
                resumen = "\n".join(
                    f"ID: {p['presupuesto_id']} | Solicitud: {p['solicitud_id']} ({p['destino']}) | Categoría: {p['categoria']} | Monto: {p['monto_total']}"
                    for p in presupuestos
                )
                return {"respuesta": f"Encontré estos presupuestos:\n{resumen}\nPor favor, dime el ID del presupuesto que quieres editar y el nuevo monto."}
        else:
            return {"respuesta": "No encontré presupuestos que coincidan con tu búsqueda para editar."}
    except Exception as e:
        return {"respuesta": f"Error al editar presupuesto: {e}", "messages": state.get("messages", [])}

async def nodo_delete_presupuesto(state: State, config):
    respuesta_llm = await chain_delete_presupuesto.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        if match:
            datos = json.loads(match.group())
            datos["token"] = state.get("token", "")
            if datos.get("presupuesto_id") and isinstance(datos["presupuesto_id"], int) and datos["presupuesto_id"] != 123:
                # Buscar la solicitud asociada al presupuesto
                presupuestos = await buscar_presupuestos_por_solicitud_categoria(datos["token"], None, None)
                presupuesto = next((p for p in presupuestos if p["presupuesto_id"] == datos["presupuesto_id"]), None)
                if presupuesto:
                    consulta = await obtener_solicitudes({"filtros": {"id": presupuesto["solicitud_id"]}, "token": datos["token"]})
                    if isinstance(consulta, list) and consulta:
                        estado = consulta[0].get("estado", "")
                        if estado in ["Aprobada", "Terminada"]:
                            return {"respuesta": f"No se puede eliminar el presupuesto porque la solicitud está en estado '{estado}'. Solo se puede eliminar si está en estado 'Enviada' o 'Rechazada'.", "messages": state.get("messages", [])}
                resultado = await delete_presupuesto(datos)
                return {"respuesta": f"Presupuesto eliminado: {resultado}", "messages": state.get("messages", [])}
        destino_match = re.search(r"destino\s*(?:a|es|:|de la solicitud es|de la solicitud sea)?\s*([a-zA-ZáéíóúÁÉÍÓÚñÑ ]+)", state["query"], re.IGNORECASE)
        categoria_match = re.search(r"(hospedaje|transporte|alimentaci[oó]n|miscel[aá]neos)", state["query"], re.IGNORECASE)
        destino = destino_match.group(1).strip() if destino_match else None
        categoria = categoria_match.group(1).capitalize() if categoria_match else None
        presupuestos = await buscar_presupuestos_por_solicitud_categoria(state.get("token", ""), destino, categoria)
        if presupuestos:
            if len(presupuestos) == 1:
                p = presupuestos[0]
                # Validar estado de la solicitud
                consulta = await obtener_solicitudes({"filtros": {"id": p["solicitud_id"]}, "token": state.get("token", "")})
                if isinstance(consulta, list) and consulta:
                    estado = consulta[0].get("estado", "")
                    if estado in ["Aprobada", "Terminada"]:
                        return {"respuesta": f"No se puede eliminar el presupuesto porque la solicitud está en estado '{estado}'. Solo se puede eliminar si está en estado 'Enviada' o 'Rechazada'.", "messages": state.get("messages", [])}
                datos = {
                    "token": state.get("token", ""),
                    "presupuesto_id": p["presupuesto_id"]
                }
                resultado = await delete_presupuesto(datos)
                return {"respuesta": f"Presupuesto eliminado: {resultado}", "messages": state.get("messages", [])}
            else:
                resumen = "\n".join(
                    f"ID: {p['presupuesto_id']} | Solicitud: {p['solicitud_id']} ({p['destino']}) | Categoría: {p['categoria']} | Monto: {p['monto_total']}"
                    for p in presupuestos
                )
                return {"respuesta": f"Encontré estos presupuestos:\n{resumen}\nPor favor, dime el ID del presupuesto que quieres eliminar.", "messages": state.get("messages", [])}
        else:
            return {"respuesta": "No encontré presupuestos que coincidan con tu búsqueda.", "messages": state.get("messages", [])}
    except Exception as e:
        return {"respuesta": f"Error al eliminar presupuesto: {e}", "messages": state.get("messages", [])}

# Nodo conversar (opcional)
async def nodo_conversar(state: State, config):
    respuesta = await chain_conversar.ainvoke({
        "query": state["query"],
        "messages": state.get("messages", [])
    }, config)
    return {"respuesta": respuesta, "messages": state.get("messages", [])}

async def nodo_add_gasto(state: State, config):
    respuesta_llm = await chain_add_gasto.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        if match:
            datos = json.loads(match.group())
            datos["token"] = state.get("token", "")
            # Si el usuario adjunta imagen, pásala aunque no haya descripción
            if "imagen_base64" in datos and datos["imagen_base64"]:
                # add_gasto ya se encarga de generar la descripción si falta
                pass
            # Validar que el ID no sea el placeholder 123
            if datos.get("presupuesto_id") == 123 or not isinstance(datos.get("presupuesto_id"), int):
                return {
                    "respuesta": "No pude identificar el presupuesto correcto. Por favor, dime el destino, motivo o la categoría para mostrarte las opciones y elegir el ID correcto.",
                    "messages": state.get("messages", [])
                }
            # Si ya tengo todos los datos, hago la request
            if (
                datos.get("presupuesto_id")
                and isinstance(datos["presupuesto_id"], int)
                and datos["presupuesto_id"] > 0
                and (datos.get("descripcion") or datos.get("imagen_base64"))
                and datos.get("monto") is not None
            ):
                # Buscar la solicitud asociada al presupuesto
                presupuestos = await buscar_presupuestos_por_solicitud_categoria(datos["token"], None, None)
                presupuesto = next((p for p in presupuestos if p["presupuesto_id"] == datos["presupuesto_id"]), None)
                if presupuesto:
                    consulta = await obtener_solicitudes({"filtros": {"id": presupuesto["solicitud_id"]}, "token": datos["token"]})
                    if isinstance(consulta, list) and consulta:
                        estado = consulta[0].get("estado", "")
                        if estado != "Aprobada":
                            return {"respuesta": f"Solo puedes añadir gastos si la solicitud está en estado 'Aprobada'. Estado actual: '{estado}'.", "messages": state.get("messages", [])}
                resultado = await add_gasto(datos)
                # --- MEJORA: Interpreta error de exceder presupuesto ---
                if isinstance(resultado, dict) and resultado.get("error"):
                    error_msg = resultado["error"].lower()
                    if (
                        "excede" in error_msg or "exced" in error_msg or "supera" in error_msg or "insuficiente" in error_msg
                    ) and ("presupuesto" in error_msg or "monto" in error_msg):
                        return {
                            "respuesta": "El monto del gasto excede el presupuesto disponible para esta categoría. Por favor, revisa el monto o consulta el saldo restante antes de intentarlo de nuevo.",
                            "messages": state.get("messages", [])
                        }
                    else:
                        return {"respuesta": f"Error al registrar gasto: {resultado['error']}", "messages": state.get("messages", [])}
                return {"respuesta": f"Gasto registrado: {resultado}", "messages": state.get("messages", [])}
            # Si falta el id del presupuesto, buscar por contexto
            destino_match = re.search(r"destino\s*(?:a|es|:)?\s*([a-zA-ZáéíóúÁÉÍÓÚñÑ ]+)", state["query"], re.IGNORECASE)
            motivo_match = re.search(r"motivo\s*(?:es|:)?\s*([a-zA-ZáéíóúÁÉÍÓÚñÑ ]+)", state["query"], re.IGNORECASE)
            categoria_match = re.search(r"(hospedaje|transporte|alimentaci[oó]n|miscel[aá]neos)", state["query"], re.IGNORECASE)
            destino = destino_match.group(1).strip() if destino_match else None
            motivo = motivo_match.group(1).strip() if motivo_match else None
            categoria = categoria_match.group(1).capitalize() if categoria_match else None
            # Buscar presupuestos por contexto usando destino, categoria y motivo combinados
            presupuestos = await buscar_presupuestos_por_solicitud_categoria(state.get("token", ""), destino, categoria)
            if motivo:
                solicitudes = await obtener_solicitudes({"token": state.get("token", "")})
                ids_motivo = [s["id"] for s in solicitudes if motivo.lower() in s.get("motivo", "").lower()]
                presupuestos = [p for p in presupuestos if p["solicitud_id"] in ids_motivo]
            # Filtrar por motivo si se proporciona
            if motivo:
                solicitudes = await obtener_solicitudes({"token": state.get("token", "")})
                ids_motivo = [s["id"] for s in solicitudes if motivo.lower() in s.get("motivo", "").lower()]
                presupuestos = [p for p in presupuestos if p["solicitud_id"] in ids_motivo]
            if presupuestos:
                if len(presupuestos) == 1:
                    p = presupuestos[0]
                    # Validar estado de la solicitud
                    consulta = await obtener_solicitudes({"filtros": {"id": p["solicitud_id"]}, "token": state.get("token", "")})
                    if isinstance(consulta, list) and consulta:
                        estado = consulta[0].get("estado", "")
                        if estado != "Aprobada":
                            return {"respuesta": f"Solo puedes añadir gastos si la solicitud está en estado 'Aprobada'. Estado actual: '{estado}'.", "messages": state.get("messages", [])}
                    # Si ya tengo descripción y monto, hago la request
                    if datos.get("descripcion") and datos.get("monto") is not None:
                        datos["presupuesto_id"] = p["presupuesto_id"]
                        resultado = await add_gasto(datos)
                        return {"respuesta": f"Gasto registrado: {resultado}", "messages": state.get("messages", [])}
                    else:
                        return {"respuesta": f"Para registrar el gasto en el presupuesto de {p['categoria']} para {p['destino']} (ID: {p['presupuesto_id']}), dime la descripción y el monto.", "messages": state.get("messages", [])}
                else:
                    resumen = "\n".join(
                        f"ID: {p['presupuesto_id']} | Solicitud: {p['solicitud_id']} | Destino: {p['destino']} | Motivo: {p.get('motivo', '-')[:30]} | Categoría: {p['categoria']} | Monto: {p['monto_total']}"
                        for p in presupuestos
                    )
                    return {"respuesta": f"Encontré estos presupuestos:\n{resumen}\nPor favor, dime el ID del presupuesto al que quieres agregar el gasto, la descripción y el monto.", "messages": state.get("messages", [])}
            else:
                return {"respuesta": "No encontré presupuestos que coincidan con tu búsqueda para registrar el gasto.", "messages": state.get("messages", [])}
        return {"respuesta": respuesta_llm, "messages": state.get("messages", [])}
    except Exception as e:
        return {"respuesta": f"Error al registrar gasto: {e}", "messages": state.get("messages", [])}

# Admin nodos
async def nodo_admin_estado(state: State, config):
    # Verifica si es admin
    if not config.get("configurable", {}).get("admin", False):
        return {"respuesta": "No tienes permisos para cambiar el estado de solicitudes.", "messages": state.get("messages", [])}
    respuesta_llm = await chain_admin_estado.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        match = re.search(r'\{[\s\S]*\}', respuesta_llm)
        if match:
            datos = json.loads(match.group())
            datos["token"] = state.get("token", "")
            resultado = await admin_cambiar_estado(datos)
            return {"respuesta": f"Estado actualizado: {resultado}", "messages": state.get("messages", [])}
        else:
            return {"respuesta": respuesta_llm, "messages": state.get("messages", [])}
    except Exception as e:
        return {"respuesta": f"Error al cambiar estado: {e}", "messages": state.get("messages", [])}

async def nodo_admin_consultar(state: State, config):
    if not config.get("configurable", {}).get("admin", False):
        return {"respuesta": "No tienes permisos para ver todas las solicitudes.", "messages": state.get("messages", [])}
    respuesta_llm = await chain_admin_consultar.ainvoke({"query": state["query"], "messages": state.get("messages", [])}, config)
    try:
        datos = {"token": state.get("token", "")}
        resultado = await admin_get_all_solicitudes(datos)
        return {"respuesta": f"Solicitudes admin: {resultado}", "messages": state.get("messages", [])}
    except Exception as e:
        return {"respuesta": f"Error al consultar solicitudes admin: {e}", "messages": state.get("messages", [])}

# Selector de nodo
def select_node(state: State):
    if state["destino"] == "crear":
        return "nodo_crear"
    elif state["destino"] == "consultar":
        return "nodo_consultar"
    elif state["destino"] == "editar":
        return "nodo_editar"
    elif state["destino"] == "añadir_presupuesto":
        return "nodo_add_presupuesto"
    elif state["destino"] == "editar_presupuesto":
        return "nodo_edit_presupuesto"
    elif state["destino"] == "eliminar_presupuesto":
        return "nodo_delete_presupuesto"
    elif state["destino"] == "eliminar_solicitud":
        return "nodo_delete_solicitud"
    elif state["destino"] == "añadir_gasto":
        return "nodo_add_gasto"
    elif state["destino"] == "ayuda":
        return "nodo_ayuda"
    elif state["destino"] == "admin_estado":
        return "nodo_admin_estado"
    elif state["destino"] == "admin_consultar":
        return "nodo_admin_consultar"
    else:
        return "nodo_conversar"
    # En select_node
    print("select_node recibió destino:", state.get("destino"))