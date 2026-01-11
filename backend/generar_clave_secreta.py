import os
from cryptography.fernet import Fernet

# Generar una clave secreta
secret_key = Fernet.generate_key().decode()

# Especificar el archivo .env
env_file = ".env"

# Leer el contenido actual del archivo .env
if os.path.exists(env_file):
    with open(env_file, 'r') as f:
        lines = f.readlines()
else:
    lines = []

# Añadir o actualizar la clave secreta en el archivo .env
with open(env_file, 'w') as f:
    key_found = False
    for line in lines:
        if line.startswith("SECRET_KEY="):
            f.write(f'SECRET_KEY={secret_key}\n')
            key_found = True
        else:
            f.write(line)
    if not key_found:
        f.write(f'SECRET_KEY={secret_key}\n')

print(f"Clave secreta generada y guardada en {env_file}: {secret_key}")