"""Cliente que pede ao servidor de nomes um serviço NÃO registrado (prova de tratamento de erros)."""
import sys

from common import NSError, ns_lookup


def main():
    nome = sys.argv[1] if len(sys.argv) > 1 else "servico-fantasma"
    print(f"[Cliente] Solicitando resolução do serviço '{nome}' ...")
    try:
        ip, porta = ns_lookup(nome)
        print(f"[Cliente] Encontrado em {ip}:{porta}")
    except NSError as exc:
        print(f"[Cliente] Não foi possível localizar o serviço: {exc}")
        print("[Cliente] Nenhuma conexão com servidor de aplicação foi tentada. Encerrando normalmente.")


if __name__ == "__main__":
    main()
