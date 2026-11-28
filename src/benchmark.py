"""Benchmark TCP x UDP: N requisições de cada cliente, estatísticas, CSV e gráficos."""
import csv
import os
import statistics as st
import sys

import tcp_client
import udp_client

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
EXPR = "(12 + 8) * 3"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")


def coletar():
    tcp, udp, tcp_res, udp_res, retrans = [], [], [], [], 0
    for _ in range(N):
        _, tr, tq = tcp_client.requisitar(EXPR)
        tcp.append(tq); tcp_res.append(tr)
    for _ in range(N):
        _, tr, tq, tent = udp_client.requisitar(EXPR)
        udp.append(tq); udp_res.append(tr); retrans += tent - 1
    return tcp, udp, tcp_res, udp_res, retrans


def resumo(v):
    v = sorted(v)
    return dict(n=len(v), media=st.mean(v), mediana=st.median(v), desvio=st.stdev(v),
                minimo=v[0], p95=v[int(0.95 * (len(v) - 1))], maximo=v[-1])


def main():
    os.makedirs(OUT, exist_ok=True)
    for _ in range(10):  # aquecimento (descarta efeitos da primeira execução)
        tcp_client.requisitar(EXPR); udp_client.requisitar(EXPR)
    tcp, udp, tcp_res, udp_res, retrans = coletar()

    with open(f"{OUT}/tempos.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["i", "tcp_ms", "udp_ms", "tcp_resolucao_ms", "udp_resolucao_ms"])
        for i in range(N):
            w.writerow([i + 1, f"{tcp[i]:.4f}", f"{udp[i]:.4f}", f"{tcp_res[i]:.4f}", f"{udp_res[i]:.4f}"])

    linhas = [("TCP (requisição)", resumo(tcp)), ("UDP (requisição)", resumo(udp)),
              ("TCP (resolução NS)", resumo(tcp_res)), ("UDP (resolução NS)", resumo(udp_res))]
    print(f"\nN = {N} requisições por protocolo | expressão: {EXPR} | retransmissões UDP: {retrans}\n")
    print(f"{'Medida':<20}{'média':>9}{'mediana':>9}{'desvio':>9}{'mín':>9}{'p95':>9}{'máx':>9}  (ms)")
    for nome, r in linhas:
        print(f"{nome:<20}{r['media']:>9.3f}{r['mediana']:>9.3f}{r['desvio']:>9.3f}"
              f"{r['minimo']:>9.3f}{r['p95']:>9.3f}{r['maximo']:>9.3f}")
    with open(f"{OUT}/resumo.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["medida", "n", "media_ms", "mediana_ms", "desvio_ms", "min_ms", "p95_ms", "max_ms", "retransmissoes_udp"])
        for nome, r in linhas:
            w.writerow([nome, r["n"], *(f"{r[k]:.4f}" for k in ("media", "mediana", "desvio", "minimo", "p95", "maximo")), retrans])

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(11, 4))
        ax[0].plot(range(1, N + 1), tcp, label="TCP", lw=0.9)
        ax[0].plot(range(1, N + 1), udp, label="UDP", lw=0.9)
        ax[0].set(xlabel="requisição #", ylabel="tempo (ms)", title="Tempo por requisição")
        ax[0].legend(); ax[0].grid(alpha=.3)
        ax[1].boxplot([tcp, udp], tick_labels=["TCP", "UDP"], showfliers=False)
        ax[1].set(ylabel="tempo (ms)", title="Distribuição (sem outliers)")
        ax[1].grid(alpha=.3)
        fig.tight_layout(); fig.savefig(f"{OUT}/grafico_tempos.png", dpi=150)
        print(f"\nGráfico salvo em resultados/grafico_tempos.png")
    except Exception as exc:
        print(f"(gráfico não gerado: {exc})")


if __name__ == "__main__":
    main()
