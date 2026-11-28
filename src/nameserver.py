"""Servidor de Nomes (TCP, porta fixa).

Mantém uma tabela em memória: nome do serviço -> (ip, porta).
Cada conexão é tratada em uma thread separada.
"""
import socket
import threading

from common import HOST, NS_PORT, ENCODING, recv_line

tabela = {}                 # nome -> (ip, porta)
tabela_lock = threading.Lock()


def processar(msg: str) -> str:
    partes = msg.split()
    if not partes:
        return "ERRO mensagem vazia"
    cmd = partes[0].upper()

    if cmd == "REGISTER":
        if len(partes) != 4:
            return "ERRO uso: REGISTER <nome> <ip> <porta>"
        _, nome, ip, porta = partes
        try:
            socket.inet_aton(ip)
            porta_i = int(porta)
            if not (1024 < porta_i < 65536):
                raise ValueError
        except (OSError, ValueError):
            return "ERRO ip ou porta invalidos"
        with tabela_lock:
            tabela[nome] = (ip, porta_i)       # armazena ou atualiza
        print(f"[NS] REGISTRADO  {nome} -> {ip}:{porta_i}", flush=True)
        return "OK"

    if cmd == "LOOKUP":
        if len(partes) != 2:
            return "ERRO uso: LOOKUP <nome>"
        with tabela_lock:
            entrada = tabela.get(partes[1])
        if entrada is None:
            print(f"[NS] LOOKUP falhou: '{partes[1]}' nao registrado", flush=True)
            return f"ERRO servico '{partes[1]}' nao registrado"
        print(f"[NS] LOOKUP      {partes[1]} -> {entrada[0]}:{entrada[1]}", flush=True)
        return f"OK {entrada[0]} {entrada[1]}"

    return "ERRO comando desconhecido"


def atender(conn: socket.socket, addr):
    with conn:
        try:
            conn.settimeout(5)
            msg = recv_line(conn)
            conn.sendall((processar(msg) + "\n").encode(ENCODING))
        except (socket.timeout, ConnectionError, UnicodeDecodeError) as exc:
            print(f"[NS] erro com {addr}: {exc}", flush=True)


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, NS_PORT))
    srv.listen()
    print(f"[NS] Servidor de nomes ouvindo em {HOST}:{NS_PORT}", flush=True)
    while True:
        conn, addr = srv.accept()
        threading.Thread(target=atender, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[NS] encerrado")
