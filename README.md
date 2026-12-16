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


