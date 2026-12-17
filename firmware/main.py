import network
import config
import socket
import time
import json
from machine import Pin, PWM
import neopixel


np = neopixel.NeoPixel(Pin(7), 25)

# LED RGB Principal
led_r = Pin(13, Pin.OUT)
led_g = Pin(11, Pin.OUT)
led_b = Pin(12, Pin.OUT)

# Buzzer configurado (inicia mudo)
buzzer = PWM(Pin(21))
buzzer.freq(1000)
buzzer.duty_u16(0)

# Botão A para silenciar alerta
botao_a = Pin(5, Pin.IN, Pin.PULL_UP)

def set_rgb(r, g, b):
    led_r.value(r)
    led_g.value(g)
    led_b.value(b)

def limpar_matriz():
    for i in range(25):
        np[i] = (0, 0, 0)
    np.write()

def tocar_bipe_curto():
    buzzer.duty_u16(2000)
    time.sleep(0.15)
    buzzer.duty_u16(0)

# CONEXÃO NA REDE
def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Conectando ao Wi-Fi:", config.WIFI_SSID)
        set_rgb(0, 0, 1)  # Azul = conectando
        wlan.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        tentativas = 0
        while not wlan.isconnected() and tentativas < 20:
            time.sleep(0.5)
            tentativas += 1
    if wlan.isconnected():
        print("Wi-Fi conectado! IP da placa:", wlan.ifconfig()[0])
        return True
    print("Falha ao conectar no Wi-Fi.")
    set_rgb(1, 0, 0)
    return False

# TESTES DE REDE (TCP, DNS, HTTP)
def testar_tcp(host, porta):
    s = socket.socket()
    s.settimeout(3.0)
    inicio = time.ticks_ms()
    try:
        s.connect((host, porta))
        latencia = time.ticks_diff(time.ticks_ms(), inicio)
        s.close()
        return True, latencia
    except Exception:
        s.close()
        return False, None

def testar_dns(host):
    inicio = time.ticks_ms()
    try:
        res = socket.getaddrinfo(host, 80)
        latencia = time.ticks_diff(time.ticks_ms(), inicio)
        return (len(res) > 0), latencia
    except Exception:
        return False, None

def testar_http(url):
    sem_proto = url.replace("http://", "").replace("https://", "")
    partes = sem_proto.split("/", 1)
    host_porta = partes[0]
    caminho = "/" + partes[1] if len(partes) > 1 else "/"
    if ":" in host_porta:
        host, porta_str = host_porta.split(":")
        porta = int(porta_str)
    else:
        host, porta = host_porta, 80

    s = socket.socket()
    s.settimeout(3.0)
    inicio = time.ticks_ms()
    try:
        addr = socket.getaddrinfo(host, porta)[0][-1]
        s.connect(addr)
        req = "GET {} HTTP/1.0\r\nHost: {}\r\n\r\n".format(caminho, host)
        s.send(req.encode())
        resposta = s.recv(64).decode()
        latencia = time.ticks_diff(time.ticks_ms(), inicio)
        s.close()
        ok = (" 200 " in resposta) or (" 301 " in resposta) or (" 302 " in resposta)
        return ok, latencia
    except Exception:
        s.close()
        return False, None

sock_srv = None

def enviar_servidor(mensagem_dict):
    global sock_srv
    linha = json.dumps(mensagem_dict) + "\n"
    for _ in range(2):
        try:
            if sock_srv is None:
                sock_srv = socket.socket()
                sock_srv.settimeout(2.0)
                # 1. Nomes corrigidos para bater com config.py
                sock_srv.connect((config.SERVIDOR_IP, config.SERVIDOR_PORTA))
                # 2. Chave 'sonda_id' corrigida para bater com server.py
                auth = json.dumps({
                    "tipo": "auth",
                    "sonda_id": config.SONDA_ID,
                    "token": config.SONDA_TOKEN
                }) + "\n"
                sock_srv.send(auth.encode())
                sock_srv.recv(128)  # Lê a confirmação {"status": "ok"} do servidor
            sock_srv.send(linha.encode())
            sock_srv.recv(128)  # Lê a confirmação da medição
            return True
        except Exception:
            if sock_srv:
                try:
                    sock_srv.close()
                except Exception:
                    pass
            sock_srv = None
    return False

# LOOP PRINCIPAL
limpar_matriz()
while not conectar_wifi():
    time.sleep(5)

print("Iniciando monitoramento NetSonda...")
for alvo in config.ALVOS:
    destino = alvo.get("url") or alvo.get("host")
    print(f"- {alvo['nome']} ({alvo['tipo'].upper()}): {destino}")

ultimo_ciclo = 0
silenciado = False

while True:
    # 4. Leitura imediata do Botão A para silenciar o alarme
    if botao_a.value() == 0 and not silenciado:
        silenciado = True
        buzzer.duty_u16(0)
        print("[BOTAO A] Alarme sonoro silenciado!")
        time.sleep(0.2)

    agora = time.time()
    if agora - ultimo_ciclo >= config.INTERVALO:
        ultimo_ciclo = agora
        print("\n--- Nova rodada de testes ---")
        todos_ok = True

        for idx, alvo in enumerate(config.ALVOS):
            nome = alvo["nome"]
            tipo = alvo["tipo"]

            if tipo == "tcp":
                ok, lat = testar_tcp(alvo["host"], alvo["porta"])
                destino = f"{alvo['host']}:{alvo['porta']}"
            elif tipo == "dns":
                ok, lat = testar_dns(alvo["host"])
                destino = alvo["host"]
            elif tipo == "http":
                ok, lat = testar_http(alvo["url"])
                destino = alvo["url"]
            else:
                ok, lat = False, None
                destino = "desconhecido"

            if not ok:
                todos_ok = False

            if ok:
                print(f"[{tipo.upper()}] {nome}: OK ({lat} ms)")
            else:
                print(f"[{tipo.upper()}] FALHA NO {nome}")

            if idx < 25:
                np[idx] = (0, 20, 0) if ok else (20, 0, 0)

            # 3. Campos 'protocolo' e 'endereco' adicionados para o server.py
            enviado = enviar_servidor({
                "tipo": "medicao",
                "sonda_id": config.SONDA_ID,
                "alvo": nome,
                "protocolo": tipo,
                "endereco": destino,
                "status": "ok" if ok else "falha",
                "latencia_ms": lat
            })
            if not enviado:
                print("  (Servidor central offline - rodando em modo local)")

        np.write()

        if todos_ok:
            set_rgb(0, 1, 0)
            silenciado = False  # Rearma o alarme quando tudo voltar ao normal
        else:
            set_rgb(1, 0, 0)
            if not silenciado:
                tocar_bipe_curto()

    time.sleep(0.1)
