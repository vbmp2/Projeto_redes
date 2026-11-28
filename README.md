# Projeto de Redes — Servidor de Nomes + Serviços TCP/UDP

Sistema cliente-servidor com **sockets** (Python, biblioteca padrão), composto por:

| Componente | Arquivo | Protocolo | Endereço |
|---|---|---|---|
| Servidor de nomes | `src/nameserver.py` | TCP | `127.0.0.1:5000` |
| Serviço calculadora TCP | `src/tcp_server.py` | TCP | `127.0.0.1:6000` (nome `calc-tcp`) |
| Serviço calculadora UDP | `src/udp_server.py` | UDP | `127.0.0.1:6001` (nome `calc-udp`) |
| Cliente TCP | `src/tcp_client.py` | — | resolve no NS e conecta |
| Cliente UDP | `src/udp_client.py` | — | resolve no NS e envia datagrama |
| Cliente serviço inexistente | `src/client_inexistente.py` | — | prova de tratamento de erro |
| Benchmark TCP × UDP | `src/benchmark.py` | — | gera `resultados/` |

Requisitos: Python 3.8+ e `make`. O gráfico do benchmark usa `matplotlib` (opcional).

## Ordem de execução

```
1) nameserver.py   (primeiro, sempre)
2) tcp_server.py e udp_server.py   (registram-se no NS ao iniciar)
3) clientes
```

Os servidores de aplicação tentam registrar-se por até 10 s, então subir fora de ordem não quebra o sistema.

## Como executar

**Automático (Makefile):**
```bash
make up                  # sobe NS -> TCP -> UDP em background
make clientes            # roda cliente TCP e cliente UDP
make teste-inexistente   # cliente pedindo serviço não registrado
make bench               # 200 requisições TCP e UDP + estatísticas + gráfico
make logs                # mostra logs dos servidores
make down                # encerra tudo
```

**Manual (3 terminais + clientes):**
```bash
make ns      # terminal 1
make tcp     # terminal 2
make udp     # terminal 3
cd src && python3 tcp_client.py "(12 + 8) * 3"
cd src && python3 udp_client.py "2 ** 10 + 5"
cd src && python3 client_inexistente.py servico-fantasma
```

Teste de concorrência (com servidores no ar): `python3 tests/teste_concorrencia.py`

## Protocolo (texto, uma mensagem por linha terminada em `\n`)

```
Servidor de nomes:  REGISTER <nome> <ip> <porta>  -> OK | ERRO <motivo>
                    LOOKUP <nome>                 -> OK <ip> <porta> | ERRO <motivo>
Aplicação:          CALC <expressao>              -> RESULT <valor> | ERRO <motivo>
```

## Wireshark

Interface: **Loopback** (`lo` no Linux, *Npcap Loopback Adapter* no Windows). Filtros úteis:

| Objetivo | Filtro |
|---|---|
| Registro/resolução no servidor de nomes | `tcp.port == 5000` |
| Aplicação TCP | `tcp.port == 6000` |
| Aplicação UDP | `udp.port == 6001` |
| Tudo do projeto | `tcp.port == 5000 \|\| tcp.port == 6000 \|\| udp.port == 6001` |
| Ver o conteúdo das mensagens | botão direito → *Follow → TCP Stream* |

## Estrutura
```
src/        código-fonte
tests/      teste de concorrência
resultados/ saídas reais do benchmark (CSV, gráfico, logs)
docs/       relatório
Makefile
```
