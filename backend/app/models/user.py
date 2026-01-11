from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime
from enum import Enum
from sqlalchemy import Text

class CategoriaViatico(str, Enum):
    TRASPORTE = "Transporte"
    HOSPEDAJE = "Hospedaje"
    ALIMENTACION = "Alimentación"
    MISCELANEOS = "Misceláneos"

class EstadoSolicitud(str, Enum):
    BORRADOR = "Borrador" 
    ENVIADA = "Enviada para aprobación"
    APROBADA = "Aprobada"
    RECHAZADA = "Rechazada"
    TERMINADA = "Terminada"

class User(SQLModel, table=True):
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, nullable=False, unique=True, max_length=30)
    email: str = Field(index=True, nullable=False, unique=True, max_length=60) 
    full_name: str = Field(nullable=False, max_length=60)
    hashed_password: str = Field(nullable=False, max_length=100)
    disabled: bool = Field(default=False)
    admin: bool = Field(default=False, nullable=False)

class SolicitudesViaticos(SQLModel, table=True):
    __tablename__ = "solicitudes_viaticos"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    destino: str = Field(nullable=False, max_length=100)
    motivo: str = Field(nullable=False, sa_type=Text) 
    medio_transporte: str = Field(nullable=False, max_length=50)
    viaja_en_avion: bool = Field(nullable=False, default=False)
    aerolinea: Optional[str] = Field(default=None, max_length=50)
    numero_vuelo: Optional[str] = Field(default=None, max_length=20)
    salida_fecha: datetime = Field(nullable=False)
    regreso_fecha: datetime = Field(nullable=False)
    clima: Optional[str] = Field(default=None, sa_type=Text) 
    comentarios: Optional[str] = Field(default=None, sa_type=Text) 
    creado_en: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    estado: EstadoSolicitud = Field(default=EstadoSolicitud.ENVIADA, nullable=False)

class PresupuestosViaticos(SQLModel, table=True):
    __tablename__ = "presupuestos_viaticos"
    id: Optional[int] = Field(default=None, primary_key=True)
    solicitud_id: int = Field(foreign_key="solicitudes_viaticos.id")
    categoria: CategoriaViatico = Field(nullable=False)
    monto_total: int = Field(nullable=False)

class GastosViaticos(SQLModel, table=True):
    __tablename__ = "gastos_viaticos"
    id: Optional[int] = Field(default=None, primary_key=True)
    presupuesto_id: int = Field(foreign_key="presupuestos_viaticos.id")
    descripcion: str = Field(nullable=False, max_length=200)
    monto: int = Field(nullable=False)
    fecha: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    user_id: int = Field(foreign_key="users.id")
