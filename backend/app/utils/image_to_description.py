from app.utils.llm_instance import gemma_llm
from langchain_core.messages import HumanMessage
import base64

def es_generica(descripcion):
    genericas = ["comida", "ticket", "factura", "recibo", "gasto", "compra", "pago", "servicio", "producto"]
    desc = descripcion.lower().strip()
    return desc in genericas or len(desc) < 10

def image_to_description(imagen_base64: str, descripcion_usuario: str = None) -> str:
    """
    Recibe una imagen en base64 y una descripción opcional del usuario.
    Devuelve una descripción clara y natural, combinando ambos insumos si es posible, sin encabezados ni frases genéricas.
    """
    if not imagen_base64:
        return descripcion_usuario or "No se proporcionó ninguna imagen."

    with open('temp_image.jpg', 'wb') as f:
        f.write(base64.b64decode(imagen_base64))

    try:
        if descripcion_usuario:
            prompt = (
                f"El usuario describe el comprobante así: '{descripcion_usuario}'. "
                "Analiza cuidadosamente la imagen adjunta y, si encuentras detalles relevantes que NO estén ya en la descripción del usuario, agrégalos de forma natural y breve. "
                "No repitas información, no uses encabezados ni frases como 'en la imagen', 'en resumen', etc. "
                "La respuesta debe ser una descripción final, clara y útil para justificar el gasto, combinando ambos insumos solo si aporta valor. "
                "Si la descripción del usuario ya es suficiente y no hay nada nuevo, responde exactamente la misma descripción."
            )
        else:
            prompt = (
                "Describe de forma clara y breve el comprobante de gasto que aparece en la imagen, resaltando los elementos principales (por ejemplo, tipo de comida, ingredientes, monto, etc.) "
                "No uses encabezados ni frases genéricas, solo la descripción final, útil para justificar el gasto."
            )
        msg = HumanMessage(content=[
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": "temp_image.jpg"}
        ])
        respuesta_llm = gemma_llm.invoke([msg])
        texto_llm = respuesta_llm.content.strip() if hasattr(respuesta_llm, 'content') else str(respuesta_llm).strip()
        if descripcion_usuario:
            if es_generica(descripcion_usuario) and texto_llm:
                return texto_llm
            if texto_llm and texto_llm.lower() != descripcion_usuario.lower():
                return texto_llm
            else:
                return descripcion_usuario.strip()
        else:
            return texto_llm or "No se pudo obtener descripción de la imagen."
    except Exception as e:
        return descripcion_usuario or f"Ocurrió un error al procesar la imagen: {str(e)}"
