from pydantic import BaseModel
from typing import Optional
from app.models.user import CategoriaViatico
from datetime import datetime

class PresupuestoViaticoBase(BaseModel):
    categoria: CategoriaViatico
    monto_total: int
  
class PresupuestoViaticoResponse(PresupuestoViaticoBase):
    id: int
    solicitud_id: int

class GastoViaticoBase(BaseModel):
    descripcion: Optional[str] = None
    monto: int
    imagen_base64: Optional[str] = None

class GastoViaticoResponse(GastoViaticoBase):
    id: int
    presupuesto_id: int
    fecha: datetime
    user_id: int