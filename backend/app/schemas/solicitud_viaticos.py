from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import Optional, List
from app.schemas.presupuesto_viaticos import PresupuestoViaticoResponse
from app.models.user import EstadoSolicitud

class SolicitudViaticoBase(BaseModel):
    destino: str
    motivo: str
    medio_transporte: str
    viaja_en_avion: bool
    aerolinea: Optional[str] = None
    numero_vuelo: Optional[str] = None
    salida_fecha: datetime
    regreso_fecha: datetime
    clima: Optional[str] = None
    comentarios: Optional[str] = None
    estado: EstadoSolicitud = EstadoSolicitud.ENVIADA

class SolicitudViaticoCreate(BaseModel):
    destino: str
    motivo: str
    medio_transporte: str
    viaja_en_avion: bool
    aerolinea: Optional[str] = None
    numero_vuelo: Optional[str] = None
    salida_fecha: datetime
    regreso_fecha: datetime
    comentarios: Optional[str] = None

    @model_validator(mode="after")
    def check_avion_fields(self):
        # Si viaja_en_avion es True, validar que los campos estén llenos
        if self.viaja_en_avion:
            if not self.aerolinea or not self.numero_vuelo:
                raise ValueError("Si viaja en avión, debe proporcionar aerolínea y número de vuelo.")
        else:
            # Si es False, limpiar los campos aunque el usuario mande algo
            self.aerolinea = None
            self.numero_vuelo = None
        return self

class SolicitudViaticoResponse(SolicitudViaticoBase):
    id: int
    user_id: int
    creado_en: datetime
    presupuestos: List[PresupuestoViaticoResponse] = []
    username: Optional[str] = None

class EstadoUpdate(BaseModel):
    estado: EstadoSolicitud