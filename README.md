# Webpage Summarizer (P0)

CLI em Python para resumir páginas web em português via API OpenAI-compatível (`/chat/completions`), com suporte a **Gemini (Google AI Studio)** e **Ollama** local.

**[Link para vídeo](https://www.youtube.com/watch?v=5bDIjgzc55I)**

## Instalação

```bash
uv sync --extra dev
```

## Configuração

```bash
cp .env.example .env
```

- **Gemini:** gere uma chave no Google AI Studio e defina `LLM_API_KEY` no `.env` (`LLM_PROVIDER=gemini`).
- **Ollama:** defina `LLM_PROVIDER=ollama`, `LLM_BASE_URL=http://localhost:11434/v1`, `LLM_MODEL=llama3.2:3b` e `LLM_REQUIRE_AUTH=false`.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `LLM_PROVIDER` | `gemini` | Provedor (`gemini` ou `ollama`) |
| `LLM_BASE_URL` | conforme provedor | URL base `/v1` ou `/openai` |
| `LLM_MODEL` | `gemini-2.5-flash` / `llama3.2:3b` | Modelo utilizado |
| `LLM_API_KEY` | *(vazio)* | Chave Bearer (obrigatória no Gemini) |
| `LLM_REQUIRE_AUTH` | `true` / `false` | Exige `LLM_API_KEY` |
| `REQUEST_TIMEOUT` | `30` | Timeout HTTP (s) |
| `MAX_CHARS` | `12000` | Limite de caracteres extraídos da página |
| `TEMPERATURE` | `0.2` | Temperatura de geração |
| `LLM_MAX_TOKENS` | `300` | Máximo de tokens na resposta |
| `LOG_LEVEL` | `INFO` | Nível (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `LOG_FILE` | `summarizer.log` | Arquivo de log (vazio desabilita) |
| `VERBOSE` | `false` | Exibe logs no `stderr` |

## Execução

```bash
# Interativo
uv run main.py

# Gemini via CLI
uv run main.py --url https://cp-algorithms.com/data_structures/disjoint_set_union.html --max-tokens 800

# Ollama local via CLI
uv run main.py --url https://cp-algorithms.com/data_structures/disjoint_set_union.html --provider ollama --base-url http://localhost:11434/v1 --model llama3.2:3b

# Todas as opções
uv run main.py --help
```

## Exemplo

**Entrada:**
```text
uv run main.py --url https://cp-algorithms.com/data_structures/disjoint_set_union.html --max-tokens 800
```

**Saída:**
```text
=== Resumo da página ===
URL: https://cp-algorithms.com/data_structures/disjoint_set_union.html

O Disjoint Set Union (DSU) gerencia conjuntos disjuntos com operações de criação, união e busca de representante, alcançando complexidade amortizada quase constante $O(\alpha(n))$ com path compression e union by size/rank.
```

## Testes

```bash
uv run --extra dev pytest
```