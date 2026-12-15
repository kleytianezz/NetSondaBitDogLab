WIFI_SSID = "nome da rede"
WIFI_PASSWORD = "senha da rede"
SONDA_ID = "lab1"
SONDA_TOKEN = "token" 
INTERVALO = 30

ALVOS = [
    {"nome": "DNS_Google", "tipo": "dns", "host": "google.com"},
    {"nome": "HTTP_MeuPC", "tipo": "http", "url": "http://10.0.0.13:8080/"},  #Exemplo de ip
    {"nome": "TCP_MeuPC",  "tipo": "tcp", "host": "10.0.0.13", "porta": 8080},
    {"nome": "Portal_IFRN", "tipo": "http", "url": "http://portal.ifrn.edu.br" }
]
