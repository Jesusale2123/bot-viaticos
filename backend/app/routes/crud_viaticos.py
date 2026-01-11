from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import select
from typing import List, Optional, Annotated
from datetime import datetime

from app.schemas.solicitud_viaticos import (
    SolicitudViaticoCreate,
    SolicitudViaticoResponse,
    EstadoUpdate
)
from app.schemas.presupuesto_viaticos import (
    PresupuestoViaticoBase,
    PresupuestoViaticoResponse,
    GastoViaticoBase,
    GastoViaticoResponse
)
from app.models.user import SolicitudesViaticos, User, PresupuestosViaticos, GastosViaticos
from app.database.database import SessionDep
from app.services import auth_service
from fastapi.security import OAuth2PasswordBearer
from app.services.api_clima import obtener_resumen_clima
from app.models.user import EstadoSolicitud
from app.utils.image_to_description import image_to_description

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
router = APIRouter()

# Obtener usuario actual desde token
async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: SessionDep) -> User:
    payload = auth_service.decode_token(token)
    username = payload.get("sub")
    user = db.exec(select(User).where(User.username == username)).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user


# Crear solicitud
@router.post("/solicitudes/", response_model=SolicitudViaticoResponse, tags=["Solicitudes"])
async def create_solicitud(
    solicitud_in: SolicitudViaticoCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    if solicitud_in.salida_fecha > solicitud_in.regreso_fecha:
        raise HTTPException(status_code=400, detail="La fecha de salida no puede ser posterior a la de regreso")

    clima = obtener_resumen_clima(solicitud_in.destino, solicitud_in.salida_fecha, solicitud_in.regreso_fecha)

    solicitud = SolicitudesViaticos(
        **solicitud_in.dict(),
        user_id=user.id,
        clima=clima
    )
    db.add(solicitud)
    db.commit()
    db.refresh(solicitud)
    return SolicitudViaticoResponse(
        **solicitud.dict(),
        presupuestos=[]
    )


# Añadir presupuesto
@router.post("/solicitudes/{solicitud_id}/presupuestos/", response_model=PresupuestoViaticoResponse, tags=["Presupuestos"])
async def add_presupuesto(
    solicitud_id: int,
    presupuesto_in: PresupuestoViaticoBase,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    solicitud = db.exec(
        select(SolicitudesViaticos).where(
            SolicitudesViaticos.id == solicitud_id,
            SolicitudesViaticos.user_id == user.id
        )
    ).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")

    existente = db.exec(
        select(PresupuestosViaticos).where(
            PresupuestosViaticos.solicitud_id == solicitud_id,
            PresupuestosViaticos.categoria == presupuesto_in.categoria
        )
    ).first()
    if existente:
        raise HTTPException(status_code=400, detail="Ya existe un presupuesto de esa categoría para esta solicitud")

    presupuesto = PresupuestosViaticos(
        solicitud_id=solicitud_id,
        **presupuesto_in.dict()
    )
    db.add(presupuesto)

    # Reinicia el estado de la solicitud
    solicitud.estado = EstadoSolicitud.ENVIADA
    db.add(solicitud)

    db.commit()
    db.refresh(presupuesto)
    return PresupuestoViaticoResponse.model_validate(presupuesto.dict())


# Obtener solicitud por ID
@router.get("/solicitudes/{solicitud_id}", response_model=SolicitudViaticoResponse, tags=["Solicitudes"])
async def get_solicitud_by_id(
    solicitud_id: int,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    solicitud = db.exec(
        select(SolicitudesViaticos).where(SolicitudesViaticos.id == solicitud_id)
    ).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    # Solo el dueño o un admin puede ver la solicitud
    if solicitud.user_id != user.id and not user.admin:
        raise HTTPException(status_code=403, detail="No autorizado")
    presupuestos = db.exec(
        select(PresupuestosViaticos).where(PresupuestosViaticos.solicitud_id == solicitud.id)
    ).all()
    # Busca el username del dueño
    usuario = db.exec(select(User).where(User.id == solicitud.user_id)).first()
    username = usuario.username if usuario else None
    return {
        **solicitud.dict(),
        "username": username,
        "presupuestos": [PresupuestoViaticoResponse.model_validate(p.dict()) for p in presupuestos]
    }


# Editar solicitud
@router.put("/solicitudes/{solicitud_id}", response_model=SolicitudViaticoResponse, tags=["Solicitudes"])
async def update_solicitud(
    solicitud_id: int,
    solicitud_in: SolicitudViaticoCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    solicitud = db.exec(
        select(SolicitudesViaticos).where(
            SolicitudesViaticos.id == solicitud_id,
            SolicitudesViaticos.user_id == user.id
        )
    ).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")

    if solicitud_in.salida_fecha > solicitud_in.regreso_fecha:
        raise HTTPException(status_code=400, detail="La fecha de salida no puede ser posterior a la de regreso")

    clima = obtener_resumen_clima(solicitud_in.destino, solicitud_in.salida_fecha, solicitud_in.regreso_fecha)

    for key, value in solicitud_in.dict(exclude_unset=True).items():
        setattr(solicitud, key, value)
    solicitud.clima = clima

    # Reinicia el estado de la solicitud
    solicitud.estado = EstadoSolicitud.ENVIADA
    db.add(solicitud)

    db.commit()
    db.refresh(solicitud)

    presupuestos = db.exec(
        select(PresupuestosViaticos).where(PresupuestosViaticos.solicitud_id == solicitud.id)
    ).all()
    return SolicitudViaticoResponse(
        **solicitud.dict(),
        presupuestos=[PresupuestoViaticoResponse.model_validate(p.dict()) for p in presupuestos]
    )


# Eliminar solicitud
@router.delete("/solicitudes/{solicitud_id}", status_code=204, tags=["Solicitudes"])
async def delete_solicitud(
    solicitud_id: int,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    solicitud = db.exec(
        select(SolicitudesViaticos).where(
            SolicitudesViaticos.id == solicitud_id,
            SolicitudesViaticos.user_id == user.id
        )
    ).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")

    presupuestos = db.exec(
        select(PresupuestosViaticos).where(PresupuestosViaticos.solicitud_id == solicitud.id)
    ).all()
    for presupuesto in presupuestos:
        db.delete(presupuesto)

    db.delete(solicitud)
    db.commit()


# Editar presupuesto
@router.put("/presupuestos/{presupuesto_id}", response_model=PresupuestoViaticoResponse, tags=["Presupuestos"])
async def update_presupuesto(
    presupuesto_id: int,
    presupuesto_in: PresupuestoViaticoBase,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    presupuesto = db.exec(
        select(PresupuestosViaticos).where(PresupuestosViaticos.id == presupuesto_id)
    ).first()
    if not presupuesto:
        raise HTTPException(status_code=404, detail="Presupuesto no encontrado")

    solicitud = db.exec(
        select(SolicitudesViaticos).where(
            SolicitudesViaticos.id == presupuesto.solicitud_id,
            SolicitudesViaticos.user_id == user.id
        )
    ).first()
    if not solicitud:
        raise HTTPException(status_code=403, detail="No autorizado")

    presupuesto.categoria = presupuesto_in.categoria
    presupuesto.monto_total = presupuesto_in.monto_total
    db.add(presupuesto)

    # Reinicia el estado de la solicitud
    solicitud.estado = EstadoSolicitud.ENVIADA
    db.add(solicitud)

    db.commit()
    db.refresh(presupuesto)
    return PresupuestoViaticoResponse.model_validate(presupuesto.dict())


# Eliminar presupuesto
@router.delete("/presupuestos/{presupuesto_id}", status_code=204, tags=["Presupuestos"])
async def delete_presupuesto(
    presupuesto_id: int,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    presupuesto = db.exec(
        select(PresupuestosViaticos).where(PresupuestosViaticos.id == presupuesto_id)
    ).first()
    if not presupuesto:
        raise HTTPException(status_code=404, detail="Presupuesto no encontrado")

    solicitud = db.exec(
        select(SolicitudesViaticos).where(
            SolicitudesViaticos.id == presupuesto.solicitud_id,
            SolicitudesViaticos.user_id == user.id
        )
    ).first()
    if not solicitud:
        raise HTTPException(status_code=403, detail="No autorizado para eliminar este presupuesto")

    db.delete(presupuesto)

    # Reinicia el estado de la solicitud
    solicitud.estado = EstadoSolicitud.ENVIADA
    db.add(solicitud)

    db.commit()


# Filtrar solicitudes
@router.get("/solicitudes/", response_model=List[SolicitudViaticoResponse], tags=["Solicitudes"])
async def get_solicitudes_by_fechas(
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep,
    salida_fecha: Optional[datetime] = Query(None),
    regreso_fecha: Optional[datetime] = Query(None),
    destino: Optional[str] = Query(None),
):
    query = select(SolicitudesViaticos).where(SolicitudesViaticos.user_id == user.id)

    if salida_fecha:
        query = query.where(SolicitudesViaticos.salida_fecha >= salida_fecha)
    if regreso_fecha:
        query = query.where(SolicitudesViaticos.regreso_fecha <= regreso_fecha)
    if destino:
        query = query.where(SolicitudesViaticos.destino == destino)

    solicitudes = db.exec(query).all()
    result = []

    for solicitud in solicitudes:
        presupuestos = db.exec(
            select(PresupuestosViaticos).where(PresupuestosViaticos.solicitud_id == solicitud.id)
        ).all()
        result.append(SolicitudViaticoResponse(
            **solicitud.dict(),
            presupuestos=[PresupuestoViaticoResponse.model_validate(p.dict()) for p in presupuestos]
        ))

    return result


# Obtener presupuesto por ID
@router.get("/presupuestos/{presupuesto_id}", response_model=PresupuestoViaticoResponse, tags=["Presupuestos"])
async def get_presupuesto(
    presupuesto_id: int,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    presupuesto = db.exec(
        select(PresupuestoViaticoResponse).where(PresupuestosViaticos.id == presupuesto_id)
    ).first()
    if not presupuesto:
        raise HTTPException(status_code=404, detail="Presupuesto no encontrado")

    solicitud = db.exec(
        select(SolicitudesViaticos).where(
            SolicitudesViaticos.id == presupuesto.solicitud_id,
            SolicitudesViaticos.user_id == user.id
        )
    ).first()
    if not solicitud:
        raise HTTPException(status_code=403, detail="No autorizado")

    return PresupuestoViaticoResponse.model_validate(presupuesto.dict())

#Cambiar estado de solicitud (admin)
@router.put("/solicitudes/{solicitud_id}/estado", tags=["Solicitudes"])
async def cambiar_estado_solicitud(
    solicitud_id: int,
    estado_update: EstadoUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    if not user.admin:
        raise HTTPException(status_code=403, detail="Solo un administrador puede cambiar el estado")
    solicitud = db.exec(
        select(SolicitudesViaticos).where(SolicitudesViaticos.id == solicitud_id)
    ).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    solicitud.estado = estado_update.estado
    db.add(solicitud)
    db.commit()
    db.refresh(solicitud)
    presupuestos = db.exec(
        select(PresupuestosViaticos).where(PresupuestosViaticos.solicitud_id == solicitud.id)
    ).all()
    return SolicitudViaticoResponse(
        **solicitud.dict(),
        presupuestos=[PresupuestoViaticoResponse.model_validate(p.dict()) for p in presupuestos]
    )

# Obtener todas las solicitudes (admin)
@router.get("/admin/solicitudes", response_model=List[SolicitudViaticoResponse], tags=["Solicitudes"])
async def get_all_solicitudes_admin(
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    if not user.admin:
        raise HTTPException(status_code=403, detail="Solo administradores pueden ver todas las solicitudes")
    solicitudes = db.exec(select(SolicitudesViaticos)).all()
    result = []
    for solicitud in solicitudes:
        presupuestos = db.exec(
            select(PresupuestosViaticos).where(PresupuestosViaticos.solicitud_id == solicitud.id)
        ).all()
        result.append(SolicitudViaticoResponse(
            **solicitud.dict(),
            presupuestos=[PresupuestoViaticoResponse.model_validate(p.dict()) for p in presupuestos]
        ))
    return result

@router.post("/presupuestos/{presupuesto_id}/gastos/", response_model=GastoViaticoResponse, tags=["Gastos"])
async def registrar_gasto(
    presupuesto_id: int,
    gasto_in: GastoViaticoBase,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    presupuesto = db.exec(
        select(PresupuestosViaticos).where(PresupuestosViaticos.id == presupuesto_id)
    ).first()
    if not presupuesto:
        raise HTTPException(status_code=404, detail="Presupuesto no encontrado")

    solicitud = db.exec(
        select(SolicitudesViaticos).where(SolicitudesViaticos.id == presupuesto.solicitud_id)
    ).first()
    if not solicitud or solicitud.estado != EstadoSolicitud.APROBADA:
        raise HTTPException(status_code=403, detail="Solo puedes registrar gastos en solicitudes aprobadas")

    # Suma de gastos ya registrados
    total_gastado = db.exec(
        select(GastosViaticos).where(GastosViaticos.presupuesto_id == presupuesto_id)
    ).all()
    suma_gastos = sum(g.monto for g in total_gastado)

    if suma_gastos + gasto_in.monto > presupuesto.monto_total:
        raise HTTPException(status_code=400, detail="El gasto excede el presupuesto aprobado")

    # Lógica para descripción manual o generada/mejorada por imagen
    descripcion_final = gasto_in.descripcion
    if gasto_in.imagen_base64:
        # Si hay imagen, usa el LLM para generar o mejorar la descripción
        descripcion_final = image_to_description(gasto_in.imagen_base64, gasto_in.descripcion)
    if not descripcion_final:
        raise HTTPException(status_code=400, detail="Se requiere una descripción del gasto (manual o generada por imagen)")

    gasto = GastosViaticos(
        presupuesto_id=presupuesto_id,
        descripcion=descripcion_final,
        monto=gasto_in.monto,
        user_id=user.id
    )
    db.add(gasto)
    db.commit()
    db.refresh(gasto)
    return GastoViaticoResponse.model_validate(gasto.dict())


@router.get("/presupuestos/{presupuesto_id}/gastos/", response_model=List[GastoViaticoResponse], tags=["Gastos"])
async def get_gastos_by_presupuesto(
    presupuesto_id: int,
    user: Annotated[User, Depends(get_current_user)],
    db: SessionDep
):
    presupuesto = db.exec(
        select(PresupuestosViaticos).where(
            PresupuestosViaticos.id == presupuesto_id
        )
    ).first()
    if not presupuesto:
        raise HTTPException(status_code=404, detail="Presupuesto no encontrado")
    # Solo el dueño de la solicitud puede ver los gastos
    solicitud = db.exec(
        select(SolicitudesViaticos).where(SolicitudesViaticos.id == presupuesto.solicitud_id)
    ).first()
    if not solicitud or solicitud.user_id != user.id:
        raise HTTPException(status_code=403, detail="No autorizado")
    gastos = db.exec(
        select(GastosViaticos).where(GastosViaticos.presupuesto_id == presupuesto_id)
    ).all()
    return gastos