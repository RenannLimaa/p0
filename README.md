# Webpage Summarizer (P0)

Aplicação CLI em Python para resumir o conteúdo de páginas web em português utilizando um LLM local via Ollama.

## Requisitos

- **Python:** `>= 3.11`
- **Ollama:** instalado e em execução localmente (ou acessível via rede)
- **Principais bibliotecas:**
  - `httpx>=0.27.2` — requisições HTTP para buscar páginas e chamar a API do Ollama
  - `beautifulsoup4>=4.12.3` — extração e limpeza de texto HTML
  - `python-dotenv>=1.0.1` — carregamento de variáveis de ambiente a partir de `.env`
  - `pytest>=8.3.3` (opcional/dev) — execução da suíte de testes automatizados

## Instalação

### Usando `uv` (recomendado)

```bash
uv sync --extra dev
```

### Usando `pip`

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Configuração

Copie o arquivo de exemplo `.env.example` para `.env` e ajuste conforme seu ambiente:

```bash
cp .env.example .env
```

Variáveis disponíveis:

| Variável | Descrição | Padrão |
| --- | --- | --- |
| `OLLAMA_HOST` | URL do servidor Ollama | `http://localhost:11434` |
| `OLLAMA_MODEL` | Modelo instalado no Ollama (ex.: `llama3.2:3b`) | `llama3.2` |
| `REQUEST_TIMEOUT` | Timeout das requisições HTTP em segundos | `30` |
| `MAX_CHARS` | Máximo de caracteres extraídos da página | `12000` |
| `TEMPERATURE` | Temperatura de geração do modelo | `0.2` |
| `NUM_PREDICT` | Limite máximo de tokens gerados pelo Ollama | `300` |
| `OLLAMA_API_KEY` | Chave Bearer opcional (para endpoints protegidos) | *(vazio)* |
| `OLLAMA_REQUIRE_AUTH` | Se `true`, exige `OLLAMA_API_KEY` configurada | `false` |
| `LOG_LEVEL` | Nível de log (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | `INFO` |
| `LOG_FILE` | Arquivo local de log (vazio desabilita gravação em arquivo) | `summarizer.log` |
| `VERBOSE` | Se `true`, também exibe logs no `stderr` | `false` |

> **Nota:** Certifique-se de que o modelo configurado esteja disponível no Ollama (`ollama pull llama3.2:3b`).

## Execução

### Modo interativo

```bash
uv run main.py
```

### Via argumentos de linha de comando (CLI)

Todos os parâmetros podem ser sobrescritos pela CLI (com precedência sobre `.env`):

```bash
uv run main.py \
  --url https://cp-algorithms.com/data_structures/disjoint_set_union.html \
  --model llama3.2:3b \
  --num-predict 300 \
  --temperature 0.2 \
  --verbose
```

Para listar todas as opções disponíveis (incluindo `--log-level` e `--log-file`):

```bash
uv run main.py --help
```

## Registros de execução (Logs)

A aplicação registra metadados básicos de execução (modelo, host, timeout, quantidade de caracteres extraídos, tempo de resposta e erros tratados) em `summarizer.log` (ignorado pelo Git) e opcionalmente no `stderr` via `--verbose` ou `LOG_LEVEL=DEBUG`. Chaves, tokens, credenciais e conteúdos completos de páginas ou prompts **nunca** são registrados.

## Exemplo de entrada e saída

**Entrada:**

```text
uv run main.py --url https://cp-algorithms.com/data_structures/disjoint_set_union.html --num-predict 300
```

**Saída:**

```text
=== Resumo da página ===
URL: https://cp-algorithms.com/data_structures/disjoint_set_union.html

**Resumo**

O Disjoint Set Union (DSU) é uma estrutura de dados que permite combinar conjuntos de elementos e determinar se dois elementos pertencem ao mesmo conjunto, utilizando operações de criação, união e busca de representante.

**Pontos-chave**

* Otimizações como path compression e union by size/rank reduzem a complexidade amortizada para $O(\alpha(n))$.
* Aplicações comuns incluem componentes conectados em grafos e algoritmo de Kruskal.
```

## Testes (reais vs. simulados)

- **Teste real com o LLM:** executado manualmente via `uv run main.py` com o Ollama ativo, validando a comunicação real com o modelo e a extração de páginas web.
- **Testes simulados (offline):** implementados com `pytest` em `tests/` usando `httpx.MockTransport` e `monkeypatch`, sem depender de rede ou de um servidor Ollama em execução. Incluem:
  - Validação de entrada (`read_url`) e argumentos de CLI (`parse_args`).
  - Precedência e validação de configurações (`load_settings`), incluindo valores numéricos inválidos.
  - Demonstração de **credencial ausente** (`OLLAMA_REQUIRE_AUTH=true` sem `OLLAMA_API_KEY`) e **credencial inválida** (HTTP `401`/`403`) sem exposição de segredos nas mensagens de erro.
  - Tratamento de timeout, erro de conexão, modelo inexistente (`404`), JSON inválido e resposta vazia.

Para rodar a suíte offline:

```bash
uv run pytest
```
