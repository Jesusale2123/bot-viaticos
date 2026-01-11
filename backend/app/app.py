from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
import mimetypes
from app.routes import auth, crud_viaticos, chat_bot
from app.database.database import create_all_tables
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(lifespan=create_all_tables)

origins = [
    "http://localhost",
    "http://localhost:8080",
    "https://localhost",
    "https://localhost:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth.router)
app.include_router(crud_viaticos.router)
app.include_router(chat_bot.router)

# CARGA LOS ARCHIVOS ESTÁTICOS DEL FRONTEND Y EL ARCHIVO HTML PRINCIPAL

# Define el tipo MIME para archivos CSS
mimetypes.add_type("text/css", ".css")

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # .../bot-viaticos/
frontend_path = os.path.join(project_root, "frontend")

if not os.path.exists(frontend_path):
    raise RuntimeError(f"No se encontró el frontend en: {frontend_path}")

app.mount("/static", StaticFiles(directory=os.path.join(frontend_path, "static")), name="static")

@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(os.path.join(frontend_path, "index.html"))
