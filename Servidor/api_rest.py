from flask import Flask, jsonify, request
from datetime import datetime, timedelta
from database import criar_conexao

app = Flask(__name__)

@app.route("/api/status", methods=["GET"])
def api_status():
    conn = criar_conexao()
    cur = conn.cursor()
    sondas = cur.execute("SELECT id, ultimo_contato FROM sondas").fetchall()
    resultado = []

    for s in sondas:
        alvos = cur.execute(
            "SELECT id, nome, protocolo, endereco FROM alvos WHERE sonda_id = ?",
            (s["id"],)
        ).fetchall()

        lista_alvos = []
        for a in alvos:
            ult = cur.execute(
                "SELECT status, latencia_ms, timestamp FROM medicoes WHERE alvo_id = ? ORDER BY id DESC LIMIT 1",
                (a["id"],)
            ).fetchone()

            lista_alvos.append({
                "alvo": a["nome"],
                "protocolo": a["protocolo"],
                "endereco": a["endereco"],
                "status": ult["status"] if ult else "sem_dados",
                "latencia_ms": ult["latencia_ms"] if ult else None,
                "atualizado_em": ult["timestamp"] if ult else None
            })

        resultado.append({
            "sonda_id": s["id"],
            "ultimo_contato": s["ultimo_contato"],
            "alvos": lista_alvos
        })

    conn.close()
    return jsonify(resultado)

@app.route("/api/incidentes", methods=["GET"])
def api_incidentes():
    conn = criar_conexao()
    cur = conn.cursor()
    linhas = cur.execute("""
        SELECT i.id, a.sonda_id, a.nome AS alvo, i.inicio, i.fim, i.duracao_seg
        FROM incidentes i
        JOIN alvos a ON i.alvo_id = a.id
        ORDER BY i.id DESC LIMIT 50
    """).fetchall()
    conn.close()
    return jsonify([dict(linha) for linha in linhas])

@app.route("/api/disponibilidade", methods=["GET"])
def api_disponibilidade():
    dias = int(request.args.get("dias", 7))
    limite = (datetime.now() - timedelta(days=dias)).isoformat(timespec="seconds")

    conn = criar_conexao()
    cur = conn.cursor()
    alvos = cur.execute("SELECT id, sonda_id, nome FROM alvos").fetchall()
    resultado = []

    for a in alvos:
        total = cur.execute(
            "SELECT COUNT(*) FROM medicoes WHERE alvo_id = ? AND timestamp >= ?",
            (a["id"], limite)
        ).fetchone()[0]

        oks = cur.execute(
            "SELECT COUNT(*) FROM medicoes WHERE alvo_id = ? AND timestamp >= ? AND status = 'ok'",
            (a["id"], limite)
        ).fetchone()[0]

        pct = round((oks / total) * 100, 2) if total > 0 else 0.0
        resultado.append({
            "sonda_id": a["sonda_id"],
            "alvo": a["nome"],
            "periodo_dias": dias,
            "total_medicoes": total,
            "disponibilidade_pct": pct
        })

    conn.close()
    return jsonify(resultado)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
