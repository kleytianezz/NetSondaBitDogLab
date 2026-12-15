import socket
import threading
import json
from database import criar_conexao, registrar_medicoes, criando_tabelas 


host = "0.0.0.0"
porta = 5000

def validar_token(sonda_id, token):
    conn = criar_conexao()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM sondas WHERE id = ? AND token = ?", (sonda_id, token))
    resultado = cur.fetchone()
    conn.close()
    return resultado is not None
