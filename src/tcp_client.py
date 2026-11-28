"""Cliente TCP: resolve o serviço no servidor de nomes e depois conecta direto ao servidor de aplicação."""
import socket
import sys
import time

from common import TCP_SERVICE_NAME, ENCODING, NSError, ns_lookup, recv_line


def requisitar(expr: str, nome: str = TCP_SERVICE_NAME):
    """Retorna (resposta, t_resolucao_ms, t_requisicao_ms).

    t_requisicao = do envio ao recebimento da resposta (inclui o handshake TCP
    com o servidor de aplicação, pois a conexão é aberta para cada requisição).
    """
    t0 = time.perf_counter()
    ip, porta = ns_lookup(nome)                       # 1) resolve no servidor de nomes
    t_res = (time.perf_counter() - t0) * 1000

    t1 = time.perf_counter()
    with socket.create_connection((ip, porta), timeout=3) as s:   # 2) conecta direto
        s.sendall(f"CALC {expr}\n".encode(ENCODING))
        resp = recv_line(s)
    t_req = (time.perf_counter() - t1) * 1000
    return resp, t_res, t_req


def main():
    expr = " ".join(sys.argv[1:]) or "(12 + 8) * 3"
    try:
        resp, t_res, t_req = requisitar(expr)
    except NSError as exc:
        print(f"[Cliente TCP] Falha ao resolver serviço: {exc}")
        sys.exit(1)
    except (OSError, socket.timeout) as exc:
        print(f"[Cliente TCP] Falha ao falar com o servidor de aplicação: {exc}")
        sys.exit(1)
    print(f"[Cliente TCP] Expressão : {expr}")
    print(f"[Cliente TCP] Resposta  : {resp}")
    print(f"[Cliente TCP] Tempo de resolução (servidor de nomes): {t_res:.3f} ms")
    print(f"[Cliente TCP] Tempo total da requisição (envio -> resposta): {t_req:.3f} ms")


if __name__ == "__main__":
    main()
