import requests
from datetime import datetime

def obtener_coordenadas(destino: str):
    url = f"https://nominatim.openstreetmap.org/search"
    params = {
        "q": destino,
        "format": "json",
        "limit": 1
    }
    resp = requests.get(url, params=params, headers={"User-Agent": "viaticos-app"})
    data = resp.json()
    if not data:
        return None, None
    return float(data[0]["lat"]), float(data[0]["lon"])

def obtener_resumen_clima(destino: str, fecha_inicio: datetime, fecha_fin: datetime) -> str:
    lat, lon = obtener_coordenadas(destino)
    if lat is None or lon is None:
        return "No se pudo obtener las coordenadas del destino."

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&"
        f"start_date={fecha_inicio.date()}&end_date={fecha_fin.date()}&"
        f"daily=temperature_2m_max,temperature_2m_min,weathercode&timezone=auto"
    )
    resp = requests.get(url)
    data = resp.json()
    if "daily" not in data:
        return "No se pudo obtener el clima."
    tmaxs = data["daily"]["temperature_2m_max"]
    tmins = data["daily"]["temperature_2m_min"]
    avg_max = sum(tmaxs) / len(tmaxs)
    avg_min = sum(tmins) / len(tmins)
    return (
        f"🌤️ Clima promedio del viaje:\n"
        f"Máxima: {avg_max:.1f}°C\n"
        f"Mínima: {avg_min:.1f}°C\n"
        f"({len(tmaxs)} días)"
    )