import sqlite3
import os
from datetime import datetime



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

def registrar_medicoes(sonda_id, nome_alvo, protocolo, endereco, status, latencia_ms):
    conn = criar_conexao()
    cur = conn.cursor()
    agora = datetime.now().isoformat(timespec="seconds")
    cur.execute("UPDATE sondas SET ultimo_contato = ? WHERE id = ?", (agora, sonda_id))

    cur.execute("SELECT id FROM alvos WHERE sonda_id = ? AND nome = ?", (sonda_id, nome_alvo))
    linha = cur.fetchone()
    if linha:
        alvo_id = linha["id"]
    else:
        cur.execute("""
            INSERT INTO alvos (sonda_id, nome, protocolo, endereco)
            VALUES (?, ?, ?, ?)
        """, (sonda_id, nome_alvo, protocolo, endereco))
        alvo_id = cur.lastrowid

    cur.execute("""
        INSERT INTO medicoes (alvo_id, timestamp, status, latencia_ms)
        VALUES (?, ?, ?, ?)
    """, (alvo_id, agora, status, latencia_ms))

    cur.execute("SELECT id, inicio FROM incidentes WHERE alvo_id = ? AND fim IS NULL", (alvo_id,))
    incidente_aberto = cur.fetchone()

    if status == "falha" and not incidente_aberto:
        cur.execute("INSERT INTO incidentes (alvo_id, inicio) VALUES (?, ?)", (alvo_id, agora))
    elif status == "ok" and incidente_aberto:
        dt_inicio = datetime.fromisoformat(incidente_aberto["inicio"])
        dt_fim = datetime.fromisoformat(agora)
        duracao = int((dt_fim - dt_inicio).total_seconds())
        cur.execute("""
            UPDATE incidentes SET fim = ?, duracao_seg = ? WHERE id = ?
        """, (agora, duracao, incidente_aberto["id"]))

    conn.commit()
    conn.close()
if __name__ == "__main__":
    criando_tabelas()