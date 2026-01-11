# Bot Viáticos

Sistema de gestión de solicitudes y presupuestos de viáticos con FastAPI y frontend integrado.

---

## 🚀 Instrucciones de instalación y uso

### 1. Clona el repositorio

```sh
git clone https://github.com/tu-usuario/bot-viaticos.git
cd bot-viaticos
```

### 2. Crea y activa un entorno virtual

```sh
python -m venv venv
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate
```

### 3. Instala las dependencias

```sh
pip install -r requirements.txt
```

### 4. Genera la clave secreta para el archivo `.env`

```sh
cd backend
python generar_clave_secreta.py
cd ..
```

Esto agregará una línea `SECRET_KEY=...` al archivo `.env` en la raíz del proyecto.

### 5. Ejecuta el backend

```sh
cd backend
uvicorn app.app:app --reload
```

Usando FastAPI CLI:

```sh
cd backend
fastapi dev app/app.py
```

El backend estará disponible en [http://localhost:8000](http://localhost:8000).

---

## 📝 Resumen del Proyecto

Este proyecto es un sistema conversacional para la gestión de solicitudes de viáticos. Permite a los usuarios autenticados:

- Registrar, consultar, editar y eliminar solicitudes de viáticos.
- Especificar destino, motivo, transporte, fechas, presupuestos por categoría y datos de vuelo.
- Consultar el clima estimado del destino en las fechas del viaje (integración con API de clima).
- Toda la información se almacena en una base de datos MySQL, actualmente local.

El frontend permite interactuar con el bot de manera sencilla, facilitando la captura y consulta de información relevante para la gestión de viáticos.