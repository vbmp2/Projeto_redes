# Uso: make up | make clientes | make teste-inexistente | make bench | make down
PY      := python3
SRC     := src
PIDDIR  := .pids

.PHONY: up clientes teste-inexistente bench down logs ns tcp udp

# Primeiro plano (um terminal para cada, nesta ordem): make ns / make tcp / make udp
ns:  ; cd $(SRC) && $(PY) nameserver.py
tcp: ; cd $(SRC) && $(PY) tcp_server.py
udp: ; cd $(SRC) && $(PY) udp_server.py

# Sobe os 3 servidores em background, NA ORDEM CORRETA (nomes -> TCP -> UDP)
up:
	@mkdir -p $(PIDDIR) logs
	@cd $(SRC) && ($(PY) nameserver.py > ../logs/ns.log 2>&1 & echo $$! > ../$(PIDDIR)/ns.pid)
	@sleep 1
	@cd $(SRC) && ($(PY) tcp_server.py > ../logs/tcp.log 2>&1 & echo $$! > ../$(PIDDIR)/tcp.pid)
	@cd $(SRC) && ($(PY) udp_server.py > ../logs/udp.log 2>&1 & echo $$! > ../$(PIDDIR)/udp.pid)
	@sleep 1
	@echo "Servidores no ar. Logs em ./logs  (make clientes | make bench | make down)"

clientes:
	@echo "=== Cliente TCP ==="; cd $(SRC) && $(PY) tcp_client.py "(12 + 8) * 3"
	@echo ""; echo "=== Cliente UDP ==="; cd $(SRC) && $(PY) udp_client.py "(12 + 8) * 3"

teste-inexistente:
	@cd $(SRC) && $(PY) client_inexistente.py servico-fantasma

bench:
	@cd $(SRC) && $(PY) benchmark.py 200

down:
	@for f in $(PIDDIR)/*.pid; do [ -f $$f ] && kill `cat $$f` 2>/dev/null; rm -f $$f; done; echo "Servidores encerrados."

logs:
	@tail -n +1 logs/*.log
