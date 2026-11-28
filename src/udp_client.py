"""Cliente UDP: resolve o serviço no servidor de nomes e envia datagrama ao servidor de aplicação."""
import socket
import sys
import time

from common import UDP_SERVICE_NAME, ENCODING, BUFFER, NSError, ns_lookup

TIMEOUT = 2.0
TENTATIVAS = 3     # UDP não garante entrega: retransmitimos em caso de timeout


def requisitar(expr: str, nome: str = UDP_SERVICE_NAME):
    """Retorna (resposta, t_resolucao_ms, t_requisicao_ms, tentativas_usadas)."""
    t0 = time.perf_counter()
    ip, porta = ns_lookup(nome)
    t_res = (time.perf_counter() - t0) * 1000

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(TIMEOUT)
        for tentativa in range(1, TENTATIVAS + 1):
            t1 = time.perf_counter()
            s.sendto(f"CALC {expr}\n".encode(ENCODING), (ip, porta))
            try:
                dados, _ = s.recvfrom(BUFFER)
                t_req = (time.perf_counter() - t1) * 1000
                return dados.decode(ENCODING).strip(), t_res, t_req, tentativa
            except socket.timeout:
                print(f"[Cliente UDP] timeout na tentativa {tentativa}/{TENTATIVAS}")
    raise TimeoutError("sem resposta do servidor UDP")


def main():
    expr = " ".join(sys.argv[1:]) or "(12 + 8) * 3"
    try:
        resp, t_res, t_req, tent = requisitar(expr)
    except NSError as exc:
        print(f"[Cliente UDP] Falha ao resolver serviço: {exc}")
        sys.exit(1)
    except (OSError, TimeoutError) as exc:
        print(f"[Cliente UDP] Falha ao falar com o servidor de aplicação: {exc}")
        sys.exit(1)
    print(f"[Cliente UDP] Expressão : {expr}")
    print(f"[Cliente UDP] Resposta  : {resp}  (tentativa {tent})")
    print(f"[Cliente UDP] Tempo de resolução (servidor de nomes): {t_res:.3f} ms")
    print(f"[Cliente UDP] Tempo total da requisição (envio -> resposta): {t_req:.3f} ms")


if __name__ == "__main__":
    main()
