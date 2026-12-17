# Projeto Final – NetSonda: Monitoramento Distribuído de Serviços com BitDogLab


- Sistema distribuído para monitoramento em tempo real de disponibilidade e latência de serviços de rede, desenvolvido na disciplina de **Programação para Redes**, ministrada pelo professor **Ivanilson Junior (Ninho)**. Utiliza placa **BitDogLab (Raspberry Pi Pico W)** para coletar métricas de rede (TCP, DNS e HTTP) e enviá-las a um servidor central em Python, que consolida os dados em SQLite e os disponibiliza via API REST.
---

## Arquitetura e Fluxo de Funcionamento

O sistema opera de forma desacoplada em três camadas principais: 

```text
+-----------------------+         TCP / JSON (Porta 5000)         +---------------------------------------+
|   placa BitDogLab     |  ====================================>  |           Servidor Central            |
|  (firmware/main.py)   |   1. Autenticação (sonda_id + token)    |        (Servidor/tcp_server.py)       |
|                       |   2. Envio contínuo de medições         |                                       |
|  • Testes: TCP, DNS,  |                                         |   • Validação de token e threads      |
|    HTTP               |                                         |   • Persistência e cálculo de         |
|  • Matriz LED 5x5     |                                         |     incidentes (Servidor/database.py) |
|  • LED RGB + Buzzer   |                                         +-------------------+-------------------+
|  • Botão A (silenciar)|                                                             |
+-----------------------+                                                             v
                                                                              [ netsonda.db ]
+-----------------------+                                                         (SQLite)
|   Simulador de Sonda  |  ------- TCP / JSON (Porta 5000) ---------------------------+
|    (simulador.py)     |                                                             |
+-----------------------+                                                             v
                                                                  +---------------------------------------+
                                                                  |         API REST (Porta 8000)         |
                                                                  |        (Servidor/api_rest.py)         |
                                                                  |                                       |
                                                                  |  • GET /api/status                    |
                                                                  |  • GET /api/incidentes                |
                                                                  |  • GET /api/disponibilidade?dias=N    |
                                                                  +---------------------------------------+
```
---
 Como funciona na prática:
---
Coleta e Sinalização Local (Sonda): A placa BitDogLab conecta-se ao Wi-Fi e executa ciclos periódicos de verificação (DNS, TCP e HTTP) nos alvos definidos em firmware/config.py. O estado de cada alvo é exibido individualmente na matriz de LEDs 5×5 (verde para OK, vermelho para FALHA), enquanto o LED RGB indica o estado geral e o buzzer emite alerta sonoro em caso de falha (podendo ser silenciado pelo Botão A).

Ingestão e Persistência (Servidor TCP + SQLite): A sonda abre um socket TCP com o servidor central (tcp_server.py), autentica-se via JSON com sonda_id e token, e transmite cada medição. O módulo database.py armazena o histórico no banco SQLite (netsonda.db) e abre ou encerra registros de incidentes automaticamente conforme a mudança de estado dos serviços, calculando o tempo total de indisponibilidade.

Consulta de Dados (API REST): O serviço Flask (api_rest.py) expõe os dados consolidados do banco em formato JSON para consumo externo, permitindo consultar o status em tempo real, o histórico de quedas e o percentual de disponibilidade por período.

---
 Como Executar:
---
1. Pré-requisitos (Servidor)
Instale a dependência da API REST no computador servidor:
pip install flask

2. Iniciar o Servidor Central e a API REST
Abra dois terminais dentro da pasta Servidor/:
Terminal 1 (Servidor TCP - Porta 5000):
python tcp_server.py
(Na primeira execução, o banco netsonda.db e as sondas padrão lab1 e lab2 são criados automaticamente).
Terminal 2 (API REST - Porta 8000):
python api_rest.py

3. Executar a Sonda (BitDogLab ou Simulador)
Na placa BitDogLab: Edite firmware/config.py com o SSID/senha da rede Wi-Fi e o IP da máquina servidora, envie config.py e main.py para a placa (via Thonny) e execute main.py.

Sem hardware (Simulador): Na raiz do projeto, execute:
python simulador.py

4. Endpoints Disponíveis na API
Com a API em execução, os dados podem ser acessados via navegador ou cliente HTTP:
GET http://127.0.0.1:8000/api/status — Estado atual, latência e última verificação de cada alvo por sonda.
GET http://127.0.0.1:8000/api/incidentes — Histórico das últimas 50 quedas registradas com início, fim e duração.
GET http://127.0.0.1:8000/api/disponibilidade?dias=7 — Percentual de disponibilidade (uptime) de cada alvo no período informado.















