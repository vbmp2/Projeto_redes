"""Servidor de aplicação TCP (calculadora). Registra-se no servidor de nomes ao iniciar."""
import socket
import threading
import time

from common import (HOST, TCP_SERVICE_PORT, TCP_SERVICE_NAME, ENCODING,
                    NSError, ns_register, recv_line)
from calc import processar


def registrar_com_retentativas(nome, ip, porta, tentativas=10):
    for i in range(1, tentativas + 1):
        try:
            ns_register(nome, ip, porta)
            print(f"[TCP] Registrado no servidor de nomes: {nome} -> {ip}:{porta}", flush=True)
            return
        except NSError as exc:
            print(f"[TCP] tentativa {i}/{tentativas} de registro falhou: {exc}", flush=True)
            time.sleep(1)
    raise SystemExit("[TCP] Não foi possível registrar no servidor de nomes. Suba-o primeiro.")


def atender(conn: socket.socket, addr):
    with conn:
        conn.settimeout(10)
        try:
            while True:                      # várias requisições por conexão
                linha = recv_line(conn)
                if not linha:
                    break
                resp = processar(linha)
                print(f"[TCP] {addr} '{linha}' -> '{resp}'", flush=True)
                conn.sendall((resp + "\n").encode(ENCODING))
        except (socket.timeout, ConnectionError):
            pass


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, TCP_SERVICE_PORT))
    srv.listen()
    registrar_com_retentativas(TCP_SERVICE_NAME, HOST, TCP_SERVICE_PORT)
    print(f"[TCP] Serviço calculadora ouvindo em {HOST}:{TCP_SERVICE_PORT}", flush=True)
    while True:
        conn, addr = srv.accept()
        threading.Thread(target=atender, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[TCP] encerrado")
