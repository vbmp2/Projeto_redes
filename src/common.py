"""Configuração e funções compartilhadas entre todos os componentes.

Protocolo de texto simples (uma mensagem por linha, terminada em '\\n'):

Servidor de nomes (TCP)
    REGISTER <nome> <ip> <porta>   ->  OK | ERRO <motivo>
    LOOKUP <nome>                  ->  OK <ip> <porta> | ERRO <motivo>

Serviço de aplicação (calculadora; TCP e UDP)
    CALC <expressao>               ->  RESULT <valor> | ERRO <motivo>
"""
import socket

# ---------- Endereços e portas fixos (todas > 1024, não reservadas) ----------
HOST = "127.0.0.1"
NS_PORT = 5000          # Servidor de nomes (TCP)
TCP_SERVICE_PORT = 6000  # Serviço de aplicação TCP
UDP_SERVICE_PORT = 6001  # Serviço de aplicação UDP (porta distinta da TCP)

TCP_SERVICE_NAME = "calc-tcp"
UDP_SERVICE_NAME = "calc-udp"

ENCODING = "utf-8"
BUFFER = 4096


class NSError(Exception):
    """Erro devolvido pelo servidor de nomes ou falha de comunicação com ele."""


def recv_line(conn: socket.socket) -> str:
    """Lê do socket TCP até encontrar '\\n' (ou até o peer fechar)."""
    data = b""
    while not data.endswith(b"\n"):
        chunk = conn.recv(BUFFER)
        if not chunk:
            break
        data += chunk
    return data.decode(ENCODING).strip()


def ns_request(message: str, timeout: float = 3.0) -> str:
    """Abre conexão TCP com o servidor de nomes, envia uma linha e devolve a resposta."""
    try:
        with socket.create_connection((HOST, NS_PORT), timeout=timeout) as s:
            s.sendall((message + "\n").encode(ENCODING))
            return recv_line(s)
    except (ConnectionRefusedError, socket.timeout, OSError) as exc:
        raise NSError(f"Servidor de nomes indisponível em {HOST}:{NS_PORT} ({exc})")


def ns_register(name: str, ip: str, port: int) -> None:
    resp = ns_request(f"REGISTER {name} {ip} {port}")
    if resp != "OK":
        raise NSError(f"Registro recusado: {resp}")


def ns_lookup(name: str):
    """Resolve um serviço. Retorna (ip, porta) ou levanta NSError."""
    resp = ns_request(f"LOOKUP {name}")
    parts = resp.split()
    if len(parts) == 3 and parts[0] == "OK":
        return parts[1], int(parts[2])
    raise NSError(resp.replace("ERRO ", "", 1) if resp.startswith("ERRO") else f"Resposta inesperada: {resp!r}")
