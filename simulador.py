import socket, json, time

SONDA_ID = "lab2"
porta = 5000
host = "127.0.0.1"
TOKEN = "token_lab2"


def enviar(sock, dados):
    linha = json.dumps(dados) + "\n"
    sock.sendall(linha.encode("utf-8")) #aqui irei codificar 
    resposta = sock.recv(1024).decode("utf-8").strip()
    print(f"Enviado: {dados.get('tipo')} -> Resposta: {resposta}")

#Abrindo uma conexão
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((host, porta))
    enviar(s, {"tipo": "auth", "sonda_id": SONDA_ID, "token": TOKEN})
    enviar(s, {"tipo": "medicao", "alvo": "Web_Simulado", "protocolo": "http", "endereco": "http://localhost:8080", "status": "ok", "latencia_ms": 15.2})
    time.sleep(2)
    # simular falha
    enviar(s, {"tipo": "medicao", "alvo": "Web_Simulado", "protocolo": "http", "endereco": "http://localhost:8080", "status": "falha", "latencia_ms": None})
    time.sleep(5)
    #simular retorno 
    enviar(s, {"tipo": "medicao", "alvo": "Web_Simulado", "protocolo": "http", "endereco": "http://localhost:8080", "status": "ok", "latencia_ms": 18.4})
    

