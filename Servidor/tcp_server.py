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


def atender_cliente(conn, addr):
    print(f"Existe uma nova conexão no endereço: {addr}")
    sonda_id = None
    buffer = ""
    try:
        while True:
            dados = conn.recv(1024).decode("utf-8")
            if not dados:
                break
            buffer += dados
            while "\n" in buffer:
                linha, buffer = buffer.split("\n", 1)
                linha = linha.strip()
                if not linha:
                    continue
                msg = json.loads(linha)
                tipo = msg.get("tipo")


                if tipo == "auth":
                    sid = msg.get("sonda_id")
                    tok = msg.get("token")
                    if validar_token(sid, tok):
                        sonda_id = sid
                        conn.sendall(b'{"status": "ok"}\n')
                        print(f"[AUTH OK] Sonda '{sonda_id}' autenticada.")
                    else:
                        conn.sendall(b'{"status": "erro", "msg": "token invalido"}\n')
                        return


                elif tipo == "medicao":
                    if not sonda_id:
                        conn.sendall(b'{"status": "erro", "msg": "nao autenticado"}\n')
                        return
                    registrar_medicoes(
                        sonda_id,
                        msg["alvo"],
                        msg["protocolo"],
                        msg["endereco"],
                        msg["status"],
                        msg.get("latencia_ms")
                    )
                    conn.sendall(b'{"status": "ok"}\n')
                    print(f"[{sonda_id}] {msg['alvo']} -> {msg['status']}")


    except Exception as e:
        print(f"[ERRO] {addr}: {e}")
    finally:
        conn.close()
        print(f"[DESCONECTADO] {addr} (sonda={sonda_id})")


def iniciar_servidor():
    criando_tabelas()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, porta))
    server.listen()
    print(f'Servidor está na porta {porta}')
    while True:
        conn, addr = server.accept()
        t = threading.Thread(target=atender_cliente, args=(conn, addr), daemon=True)
        t.start()


if __name__ == "__main__":
    iniciar_servidor()


