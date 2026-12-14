import sqlite3
import os



cam_dir = os.path.dirname(os.path.abspath(__file__))
cam_db =os.path.join(cam_dir, "netsonda.db")

def criar_conexao():
    conn = sqlite3.connect(cam_db, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def criando_tabelas():
    conn = criar_conexao()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sondas (
        id TEXT PRIMARY KEY,
        token TEXT NOT NULL,
        ultimo_contato TEXT
    )
    """)
    cur.execute("""CREATE TABLE IF NOT EXISTS alvos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sonda_id TEXT NOT NULL,
        nome TEXT NOT NULL,
        protocolo TEXT NOT NULL,
        endereco TEXT NOT NULL,
        FOREIGN KEY (sonda_id) REFERENCES sondas(id)
    )
    """)
    cur.execute("""CREATE TABLE IF NOT EXISTS medicoes (
       id INTEGER PRIMARY KEY AUTOINCREMENT,
       alvo_id INTEGER NOT NULL,
       timestamp TEXT NOT NULL,
       status TEXT NOT NULL,
       latencia_ms REAL,
       FOREIGN KEY (alvo_id) REFERENCES alvos(id)

    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS incidentes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alvo_id INTEGER NOT NULL,
        inicio TEXT NOT NULL,
        fim TEXT,
        duracao_seg INTEGER,
        FOREIGN KEY (alvo_id) REFERENCES alvos(id)
    )
    """)
    print("Salvando as tabelas")
    conn.commit()
    cur.execute("INSERT OR IGNORE INTO sondas (id, token) VALUES (?, ?)", ("lab1", "token_lab1"))
    cur.execute("INSERT OR IGNORE INTO sondas (id, token) VALUES (?, ?)", ("lab2", "token_lab2"))
    print("Salvando as tabelas")
    conn.commit()
    conn.close()
    print("Tabelas criadas com sucesso!")

criando_tabelas()
