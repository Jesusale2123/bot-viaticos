PRD - Bot para Gestión de Viáticos por Conversación

🧩 Descripción General

Este proyecto consiste en el desarrollo de un bot conversacional (frontend y backend en Python) que permita registrar, consultar y modificar solicitudes de viáticos a través de una conversación. Toda la información será almacenada en una base de datos MySQL. El despliegue debe realizarse mediante Docker para su implementación en Amazon Lightsail.

🎯 Objetivo

Permitir que un usuario autenticado registre sus viáticos, incluyendo información detallada del viaje, medios de transporte, fechas, presupuestos por categoría, y clima estimado en el destino.

🔐 Autenticación
	•	El usuario debe autenticarse con usuario y contraseña.
	•	El bot debe tener una sesión activa por token por tiempo definido (ej. 30 mins).
	•	Almacenamiento seguro de contraseñas (hash + salt).

✍️ Funcionalidades Conversacionales

Crear Solicitud de Viáticos
	1.	Destino del viaje
	2.	Motivo del viaje
	3.	Medio de transporte (avión, autobús, auto particular, etc.)
	4.	Fechas y horas de salida y regreso
	5.	Presupuesto estimado por categoría:
	•	Transporte
	•	Hospedaje
	•	Alimentación
	•	Misceláneos
	6.	¿Viaja en avión? Si sí:
	•	Aerolínea
	•	Número de vuelo
	•	Hora estimada de llegada/salida
	7.	Consulta automática del clima estimado del destino en las fechas de viaje (API de clima) - este es opcional


Consultar Solicitud de Viáticos
	•	Por ID
	•	Por fechas
	•	Por destino

Editar Solicitud
	•	Actualizar cualquiera de los campos anteriores.

Eliminar Solicitud
	•	Confirmación por parte del usuario.

🗃️ Estructura de Base de Datos (MySQL)

Tabla: usuarios
	•	id (INT, PK, AI)
	•	nombre (VARCHAR)
	•	email (VARCHAR, único)
	•	contraseña (VARCHAR, en hash)

Tabla: solicitudes_viaticos
	•	id (INT, PK, AI)
	•	usuario_id (INT, FK -> usuarios.id)
	•	destino (VARCHAR)
	•	motivo (TEXT)
	•	medio_transporte (VARCHAR)
	•	viaja_en_avion (BOOLEAN)
	•	aerolinea (VARCHAR)
	•	numero_vuelo (VARCHAR)
	•	salida_fecha (DATETIME)
	•	regreso_fecha (DATETIME)
	•	clima (TEXT)
	•	comentarios (TEXT)
	•	creado_en (TIMESTAMP)

Tabla: presupuestos
	•	id (INT, PK, AI)
	•	solicitud_id (INT, FK -> solicitudes_viaticos.id)
	•	categoria (ENUM: ‘transporte’, ‘hospedaje’, ‘alimentacion’, ‘miscelaneos’)
	•	monto (DECIMAL)

📦 Dockerización

Requisitos
	•	Python 3.11+
	•	MySQL 
	•	Docker + Docker Compose

Estructura del Proyecto

/viaticos_bot/
├── backend/
│   ├── app.py
│   ├── routes/
│   ├── services/
│   └── models/
├── frontend/
│   └── bot_ui.py (conversación CLI o web simple)
├── database/
│   └── init.sql
├── .env
├── docker-compose.yml
└── Dockerfile

docker-compose.yml

version: '3.9'
services:
  mysql:
    image: mysql:8.0
    restart: always
    environment:
      MYSQL_DATABASE: viaticos_db
      MYSQL_ROOT_PASSWORD: rootpass
      MYSQL_USER: viaticos_user
      MYSQL_PASSWORD: secretpass
    volumes:
      - ./database:/docker-entrypoint-initdb.d
    ports:
      - "3306:3306"

  bot_app:
    build: ./backend
    ports:
      - "5000:5000"
    env_file:
      - .env
    depends_on:
      - mysql

📅 Cronograma de Entrega (1 semana)

🗓️ Semana 1: Entrega Completa
	•	Diseño de esquema conversacional y de base de datos ✅
	•	Autenticación de usuario funcional ✅
	•	CRUD completo para solicitudes de viáticos ✅
	•	Integración con API de clima ✅
	•	Dockerización funcional en local ✅
	•	Despliegue en Lightsail vía Docker ✅

✅ Criterios de Aceptación
	•	Se puede iniciar y mantener una conversación para capturar todos los campos.
	•	Las solicitudes se almacenan correctamente en MySQL.
	•	Se puede listar, editar y eliminar solicitudes por usuario.
	•	Sistema desplegado en Lightsail y accesible desde puerto definido.
	•	Código claro, modular y bien documentado.
