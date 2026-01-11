from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from app.utils.bot_viaticos import run_graph_router
import logging

router = APIRouter()
security = HTTPBearer()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatRequest(BaseModel):
    mensaje: str
    token: str = None
    historial: list = []

@router.post("/chat", response_model=dict)
async def chat_endpoint(
    payload: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        logger.info(f"Mensaje recibido: {payload.mensaje[:100]}...")

        token = payload.token or credentials.credentials
        if not token:
            raise HTTPException(status_code=401, detail="Token no proporcionado")

        logger.info(f"Token recibido: {token!r}")

        respuesta, historial = await run_graph_router(payload.mensaje, token, payload.historial)

        logger.info(f"Respuesta final: {respuesta[:200]}")
        return {"respuesta": respuesta, "historial": historial, "status": "success"}

    except HTTPException as he:
        logger.error(f"Error HTTP: {he.detail}")
        raise he
    except Exception as e:
        logger.error(f"Error inesperado: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={"error": "Error al procesar el mensaje", "detalles": str(e)}
        )