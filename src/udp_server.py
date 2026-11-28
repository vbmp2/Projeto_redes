"""Servidor de aplicação UDP (calculadora).

O registro no servidor de nomes é feito via TCP (decisão do grupo).
Cada datagrama recebido é tratado em uma thread própria.
"""
import socket
import threading
import time

from common import (HOST, UDP_SERVICE_PORT, UDP_SERVICE_NAME, ENCODING, BUFFER,
                    NSError, ns_register)
from calc import processar


def registrar_com_retentativas(nome, ip, porta, tentativas=10):
    for i in range(1, tentativas + 1):
        try:
            ns_register(nome, ip, porta)
            print(f"[UDP] Registrado no servidor de nomes: {nome} -> {ip}:{porta}", flush=True)
            return
        except NSError as exc:
            print(f"[UDP] tentativa {i}/{tentativas} de registro falhou: {exc}", flush=True)
            time.sleep(1)
    raise SystemExit("[UDP] Não foi possível registrar no servidor de nomes. Suba-o primeiro.")


def atender(sock: socket.socket, dados: bytes, addr):
    try:
        linha = dados.decode(ENCODING).strip()
        resp = processar(linha)
    except UnicodeDecodeError:
        linha, resp = "<bytes inválidos>", "ERRO mensagem nao e texto utf-8"
    print(f"[UDP] {addr} '{linha}' -> '{resp}'", flush=True)
    sock.sendto((resp + "\n").encode(ENCODING), addr)


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((HOST, UDP_SERVICE_PORT))
    registrar_com_retentativas(UDP_SERVICE_NAME, HOST, UDP_SERVICE_PORT)
    print(f"[UDP] Serviço calculadora ouvindo em {HOST}:{UDP_SERVICE_PORT}", flush=True)
    while True:
        dados, addr = sock.recvfrom(BUFFER)
        threading.Thread(target=atender, args=(sock, dados, addr), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[UDP] encerrado")
