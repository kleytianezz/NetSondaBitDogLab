import os
import sys
import csv
from datetime import datetime, timedelta

# Permite importar o database.py da pasta Servidor
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(BASE_DIR, "Servidor"))
from database import criar_conexao

def gerar_relatorio_24h():
    agora = datetime.now()
    limite = (agora - timedelta(hours=24)).isoformat(timespec="seconds")
    caminho_csv = os.path.join(os.path.dirname(__file__), "relatorio_24h.csv")

    conn = criar_conexao()
    cur = conn.cursor()
    alvos = cur.execute("SELECT id, sonda_id, nome, protocolo, endereco FROM alvos").fetchall()

    with open(caminho_csv, mode="w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow([
            "Gerado_em", "Sonda", "Alvo", "Protocolo", "Endereco",
            "Total_Testes", "Testes_OK", "Disponibilidade_%", "Latencia_Media_ms", "Incidentes_24h"
        ])

        for a in alvos:
            total = cur.execute(
                "SELECT COUNT(*) FROM medicoes WHERE alvo_id = ? AND timestamp >= ?",
                (a["id"], limite)
            ).fetchone()[0]

            oks = cur.execute(
                "SELECT COUNT(*) FROM medicoes WHERE alvo_id = ? AND timestamp >= ? AND status = 'ok'",
                (a["id"], limite)
            ).fetchone()[0]

            media_lat = cur.execute(
                "SELECT AVG(latencia_ms) FROM medicoes WHERE alvo_id = ? AND timestamp >= ? AND status = 'ok'",
                (a["id"], limite)
            ).fetchone()[0]

            qtd_inc = cur.execute(
                "SELECT COUNT(*) FROM incidentes WHERE alvo_id = ? AND inicio >= ?",
                (a["id"], limite)
            ).fetchone()[0]

            disp = round((oks / total) * 100, 2) if total > 0 else 0.0
            lat_fmt = round(media_lat, 2) if media_lat is not None else "-"

            escritor.writerow([
                agora.isoformat(timespec="seconds"),
                a["sonda_id"], a["nome"], a["protocolo"], a["endereco"],
                total, oks, disp, lat_fmt, qtd_inc
            ])

    conn.close()
    print(f"Relatório das últimas 24h gerado com sucesso em: {caminho_csv}")

if __name__ == "__main__":
    gerar_relatorio_24h()
