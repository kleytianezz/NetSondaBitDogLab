import os
import sys
import time
import requests
from dotenv import load_dotenv

# Permite importar o database.py que está na pasta Servidor
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "Servidor"))
from database import criar_conexao

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
URL_BASE = "https://api." + "telegram.org/bot" + str(TOKEN)

def enviar_mensagem(chat_id, texto):
    requests.post(f"{URL_BASE}/sendMessage", json={"chat_id": chat_id, "text": texto})

def gerar_status():
    conn = criar_conexao()
    cur = conn.cursor()
    alvos = cur.execute("SELECT id, sonda_id, nome FROM alvos").fetchall()
    if not alvos:
        conn.close()
        return "Nenhum alvo monitorado ainda."

    linhas = ["📊 *Status Atual NetSonda:*"]
    for a in alvos:
        ult = cur.execute(
            "SELECT status, latencia_ms FROM medicoes WHERE alvo_id = ? ORDER BY id DESC LIMIT 1",
            (a["id"],)
        ).fetchone()
        if ult:
            icone = "✅" if ult["status"] == "ok" else "🚨"
            lat = f"{ult['latencia_ms']} ms" if ult["latencia_ms"] is not None else "-"
            linhas.append(f"{icone} [{a['sonda_id']}] {a['nome']}: {ult['status']} ({lat})")
    conn.close()
    return "\n".join(linhas)

def gerar_historico():
    conn = criar_conexao()
    cur = conn.cursor()
    incidentes = cur.execute("""
        SELECT a.sonda_id, a.nome, i.inicio, i.fim, i.duracao_seg
        FROM incidentes i
        JOIN alvos a ON i.alvo_id = a.id
        ORDER BY i.id DESC LIMIT 5
    """).fetchall()
    conn.close()

    if not incidentes:
        return "Nenhum incidente registrado até agora."

    linhas = ["📜 *Últimos Incidentes:*"]
    for inc in incidentes:
        if inc["fim"] is None:
            linhas.append(f"🚨 [{inc['sonda_id']}] {inc['nome']} — Caiu em {inc['inicio']} (EM ANDAMENTO)")
        else:
            linhas.append(f"✅ [{inc['sonda_id']}] {inc['nome']} — Caiu em {inc['inicio']} | Durou {inc['duracao_seg']}s")
    return "\n".join(linhas)
def iniciar_bot():
    print("Bot NetSonda iniciado! Aguardando comandos e monitorando incidentes...")
    conn = criar_conexao()
    row = conn.execute("SELECT MAX(id) FROM incidentes").fetchone()
    ultimo_id = row[0] if row and row[0] else 0
    abertos = {
        r["id"] for r in conn.execute("SELECT id FROM incidentes WHERE fim IS NULL").fetchall()
    }
    conn.close()

    offset = 0
    while True:
        # 1. Verifica novos incidentes ou quedas resolvidas no banco
        try:
            conn = criar_conexao()
            cur = conn.cursor()

            novos = cur.execute("""
                SELECT i.id, a.sonda_id, a.nome, i.inicio, i.fim, i.duracao_seg
                FROM incidentes i JOIN alvos a ON i.alvo_id = a.id
                WHERE i.id > ? ORDER BY i.id ASC
            """, (ultimo_id,)).fetchall()

            for inc in novos:
                ultimo_id = inc["id"]
                if inc["fim"] is None:
                    abertos.add(inc["id"])
                    if CHAT_ID:
                        enviar_mensagem(CHAT_ID, f"🚨 ALERTA: [{inc['sonda_id']}] {inc['nome']} CAIU às {inc['inicio']}!")
                elif CHAT_ID:
                    enviar_mensagem(CHAT_ID, f"✅ [{inc['sonda_id']}] {inc['nome']} caiu e já voltou ({inc['duracao_seg']}s).")

            for inc_id in list(abertos):
                fechado = cur.execute("""
                    SELECT a.sonda_id, a.nome, i.fim, i.duracao_seg
                    FROM incidentes i JOIN alvos a ON i.alvo_id = a.id
                    WHERE i.id = ? AND i.fim IS NOT NULL
                """, (inc_id,)).fetchone()
                if fechado:
                    abertos.remove(inc_id)
                    if CHAT_ID:
                        enviar_mensagem(CHAT_ID, f"✅ RECUPERADO: [{fechado['sonda_id']}] {fechado['nome']} VOLTOU às {fechado['fim']} (Duração: {fechado['duracao_seg']}s).")

            conn.close()
        except Exception as e:
            print("Erro ao checar banco:", e)

        # 2. Escuta comandos (/status e /historico) no Telegram
        try:
            resp = requests.get(f"{URL_BASE}/getUpdates", params={"offset": offset, "timeout": 2}, timeout=5).json()
            for item in resp.get("result", []):
                offset = item["update_id"] + 1
                msg = item.get("message", {})
                texto = msg.get("text", "").strip()
                cid = msg.get("chat", {}).get("id")

                if cid and texto == "/status":
                    enviar_mensagem(cid, gerar_status())
                elif cid and texto == "/historico":
                    enviar_mensagem(cid, gerar_historico())
        except Exception:
            pass

        time.sleep(1)

if __name__ == "__main__":
    iniciar_bot()
