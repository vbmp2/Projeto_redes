"""Dispara várias requisições simultâneas (threads) em TCP e UDP e confere os resultados.
Requer os servidores no ar (make up)."""
import os, sys, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import tcp_client, udp_client

N = 50
ok = {"tcp": 0, "udp": 0}
lock = threading.Lock()


def worker(i):
    esperado = f"RESULT {i * 2 + 1}"
    r, *_ = tcp_client.requisitar(f"{i} * 2 + 1")
    u, *_ = udp_client.requisitar(f"{i} * 2 + 1")
    with lock:
        ok["tcp"] += r == esperado
        ok["udp"] += u == esperado


ts = [threading.Thread(target=worker, args=(i,)) for i in range(N)]
[t.start() for t in ts]; [t.join() for t in ts]
print(f"Concorrência: {N} clientes simultâneos -> TCP corretos: {ok['tcp']}/{N} | UDP corretos: {ok['udp']}/{N}")
sys.exit(0 if ok["tcp"] == ok["udp"] == N else 1)
