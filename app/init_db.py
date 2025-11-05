import sqlite3

# Nombre del archivo de la base de datos
DB_NAME = "users.db"

# Conexión
conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

# Crear tabla de usuarios
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# Insertar usuario de prueba
try:
    cur.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                ("admin", "kevin.guzman@uabc.edu.mx", "1234"))
    print("Usuario de prueba creado: admin / 1234")
except sqlite3.IntegrityError:
    print("El usuario de prueba ya existe")

# Guardar cambios y cerrar
conn.commit()
conn.close()

print("Base de datos inicializada con éxito")
