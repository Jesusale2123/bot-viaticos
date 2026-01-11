import os
import json
from datetime import datetime
import httpx
import unicodedata
import re
from app.utils.image_to_description import image_to_description


FASTAPI_URL = "http://localhost:8000"

def normaliza(texto):
    if not texto:
        return ""
    return unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('utf-8').lower().strip()


client = httpx.AsyncClient(timeout=10)

async def _do_request(method: str, endpoint: str, token: str, data: dict = None, params: dict = None) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    try:
        print("Token en _do_request:", token)
        response = await client.request(
            method,
            f"{FASTAPI_URL}{endpoint}",
            headers=headers,
            json=data,
            params=params,
        )
        if response.status_code == 204:
            return {"success": True, "message": "Operación exitosa."}
        if response.is_success:
            return response.json()
        return {"error": f"Error {response.status_code}: {response.text}"}
    except Exception as e:
        return {"error": f"Error en la API: {str(e)}"}

async def crear_solicitud(args: dict) -> dict:
    required_fields = ["destino", "motivo", "salida_fecha", "regreso_fecha", "medio_transporte"]
    if "data" not in args:
        return {"error": "Falta la clave 'data' en los argumentos."}
    if not all(field in args["data"] for field in required_fields):
        missing = [f for f in required_fields if f not in args["data"]]
        return {"error": f"Faltan campos obligatorios: {', '.join(missing)}"}
    try:
        salida = datetime.fromisoformat(args["data"]["salida_fecha"])
        regreso = datetime.fromisoformat(args["data"]["regreso_fecha"])
        if salida > regreso:
            return {"error": "La fecha de salida no puede ser posterior a la de regreso"}
        args["data"]["salida_fecha"] = salida.isoformat()
        args["data"]["regreso_fecha"] = regreso.isoformat()
    except Exception:
        return {"error": "Formato de fecha inválido, debe ser ISO 8601 (YYYY-MM-DD o YYYY-MM-DDTHH:MM:SS)"}

    return await _do_request("POST", "/solicitudes/", args.get("token", ""), args["data"])

async def editar_solicitud(args: dict) -> dict:
    """
    Edita una solicitud de viáticos.
    Espera:
        args = {
            "solicitud_id": 123,
            "data": { ... },
            "token": "..."
        }
    """
    if "solicitud_id" not in args:
        return {"error": "Se requiere el ID de la solicitud."}
    data = args.get("data", {})
    token = args.get("token", "")
    return await _do_request("PUT", f"/solicitudes/{args['solicitud_id']}", token, data)

async def obtener_solicitudes(args: dict) -> dict:
    """
    Consulta solicitudes de viáticos.
    Espera:
        args = {
            "filtros": { ... },  # puede estar vacío
            "token": "..."
        }
    """
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except Exception:
            return {"error": "Error: el input recibido no es un JSON válido."}
    filtros = args.get("filtros", {})
    params = {k: v for k, v in filtros.items() if k in ["salida_fecha", "regreso_fecha", "destino"] and v}
    token = args.get("token", "")
    return await _do_request("GET", "/solicitudes/", token, params=params)

async def add_presupuesto(args: dict) -> dict:
    if "solicitud_id" not in args or "categoria" not in args or "monto_total" not in args:
        return {"error": "Faltan campos obligatorios: solicitud_id, categoria, monto_total"}
    token = args.get("token", "")
    data = {
        "categoria": args["categoria"],
        "monto_total": args["monto_total"]
    }
    return await _do_request("POST", f"/solicitudes/{args['solicitud_id']}/presupuestos/", token, data)

async def edit_presupuesto(args: dict) -> dict:
    if "presupuesto_id" not in args or "solicitud_id" not in args or "categoria" not in args or "monto_total" not in args:
        return {"error": "Faltan campos obligatorios: presupuesto_id, solicitud_id, categoria, monto_total"}
    token = args.get("token", "")
    data = {
        "categoria": args["categoria"],
        "monto_total": args["monto_total"]
    }
    return await _do_request(
        "PUT",
        f"/presupuestos/{args['presupuesto_id']}",
        token,
        data
    )

async def delete_presupuesto(args: dict) -> dict:
    if "presupuesto_id" not in args:
        return {"error": "Falta el campo obligatorio: presupuesto_id"}
    token = args.get("token", "")
    return await _do_request("DELETE", f"/presupuestos/{args['presupuesto_id']}", token)

async def delete_solicitud(args: dict) -> dict:
    if "solicitud_id" not in args:
        return {"error": "Falta el campo obligatorio: solicitud_id"}
    token = args.get("token", "")
    return await _do_request("DELETE", f"/solicitudes/{args['solicitud_id']}", token)

async def buscar_presupuestos_por_solicitud_categoria(token: str, destino: str = None, categoria: str = None, motivo: str = None):
    solicitudes = await obtener_solicitudes({"token": token})
    if not isinstance(solicitudes, list) or not solicitudes:
        return []
    resultados = []
    def normaliza(texto):
        if not texto:
            return ""
        return unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('utf-8').lower().strip()
    destino_norm = normaliza(destino)
    categoria_norm = normaliza(categoria)
    motivo_norm = normaliza(motivo)
    for solicitud in solicitudes:
        dest_base = normaliza(solicitud.get("destino", ""))
        motivo_base = normaliza(solicitud.get("motivo", ""))
        if destino and destino_norm not in dest_base:
            continue
        if motivo and motivo_norm not in motivo_base:
            continue
        for p in solicitud.get("presupuestos", []):
            cat_base = normaliza(p.get("categoria", ""))
            if categoria and categoria_norm not in cat_base:
                continue
            resultados.append({
                "presupuesto_id": p["id"],
                "solicitud_id": solicitud["id"],
                "destino": solicitud.get("destino", ""),
                "motivo": solicitud.get("motivo", ""),
                "categoria": p.get("categoria", ""),
                "monto_total": p.get("monto_total", 0)
            })
    return resultados

async def buscar_solicitud_por_contexto(state):
    query = state["query"]
    token = state.get("token", "")
    # Expresión regular para detectar "destino a", "destino es", "destino:", etc.
    destino_match = re.search(r"destino\s*(?:a|es|:)?\s*([a-zA-ZáéíóúÁÉÍÓÚñÑ ]+)", query, re.IGNORECASE)
    motivo_match = re.search(r"motivo\s*(?:es|:)?\s*([a-zA-ZáéíóúÁÉÍÓÚñÑ ]+)", query, re.IGNORECASE)
    filtros = {}
    if destino_match:
        filtros["destino"] = destino_match.group(1).strip()
    if motivo_match:
        filtros["motivo"] = motivo_match.group(1).strip()

    if filtros:
        solicitudes = await obtener_solicitudes({"filtros": filtros, "token": token})
        if isinstance(solicitudes, list) and solicitudes:
            resumen = "\n".join(
                f"ID: {s['id']} | Destino: {s['destino']} | Motivo: {s['motivo']} | Salida: {s['salida_fecha']} | Regreso: {s['regreso_fecha']}"
                for s in solicitudes
            )
            return {"respuesta": f"Encontré estas solicitudes:\n{resumen}\nPor favor, dime el ID de la solicitud que quieres eliminar o editar."}
        else:
            return {"respuesta": "No encontré ninguna solicitud que coincida con tu búsqueda. ¿Quieres ver la lista completa de tus solicitudes?"}
    return {"respuesta": "Por favor, dime el ID o el destino de la solicitud que quieres eliminar, o pídeme que te muestre tus solicitudes para elegir."}

async def add_gasto(args: dict) -> dict:
    if "presupuesto_id" not in args or "monto" not in args:
        return {"error": "Faltan campos obligatorios: presupuesto_id, monto"}
    token = args.get("token", "")
    descripcion = args.get("descripcion")
    imagen_base64 = args.get("imagen_base64")
    if not descripcion and imagen_base64:
        descripcion = image_to_description(imagen_base64)
    if not descripcion:
        return {"error": "Se requiere una descripción del gasto (manual o generada por imagen)"}
    data = {
        "descripcion": descripcion,
        "monto": args["monto"]
    }
    if imagen_base64:
        data["imagen_base64"] = imagen_base64
    return await _do_request("POST", f"/presupuestos/{args['presupuesto_id']}/gastos/", token, data)

async def admin_cambiar_estado(args: dict) -> dict:
    if "solicitud_id" not in args or "estado" not in args:
        return {"error": "Faltan campos obligatorios: solicitud_id, estado"}
    token = args.get("token", "")
    data = {"estado": args["estado"]}
    return await _do_request("PUT", f"/solicitudes/{args['solicitud_id']}/estado", token, data)

async def admin_get_all_solicitudes(args: dict) -> dict:
    token = args.get("token", "")
    return await _do_request("GET", "/admin/solicitudes", token)
