# Relatório de Execução — Webpage Summarizer (P0)

Aplicação CLI em Python para resumir o conteúdo de páginas web em português usando LLMs via API OpenAI-compatível (/chat/completions).

## Evolução por nível

### Nível Básico (p0-basico)
- Estrutura inicial do projeto em Python (pyproject.toml, main.py e pacote src/summarizer/).
- Fluxo funcional completo pelo terminal: leitura de URL (input_reader.py), download do HTML (fetcher.py), extração de texto com beautifulsoup4 (extractor.py), montagem do prompt em português (prompt.py), chamada ao LLM local (llm_client.py) e exibição do resumo (presenter.py).
- Configurações e parâmetros externos mantidos fora do código-fonte via .env (python-dotenv), com .gitignore adequado.

### Nível Intermediário (p0-intermediario)
- Separação de responsabilidades por módulo e orquestração via CLI com argparse (cli.py), permitindo sobrescrever parâmetros de .env pela linha de comando.
- Validação de entrada (rejeição de entrada vazia e URLs sem esquema HTTP/HTTPS) e validação numérica/booleana das configurações (config.py).
- Tratamento controlado de erros com mensagens amigáveis para timeout, falha de conexão, modelo inexistente (404), JSON inválido, resposta vazia e cenários de credencial ausente e inválida (401/403) sem exposição de segredos.
- Inclusão de .env.example, README.md com instruções e exemplos, testes unitários offline com pytest (httpx.MockTransport e monkeypatch), commits incrementais e integração via Pull Request.

### Nível Avançado (p0-avancado)
- Registro de execução seguro (logger.py) gravado em summarizer.log e opcionalmente no stderr (--verbose / LOG_LEVEL=DEBUG), registrando apenas metadados (provedor, modelo, tamanhos e duração) sem armazenar chaves, tokens ou conteúdo das páginas.
- Generalização do cliente e da configuração para o padrão OpenAI-compatível (/chat/completions), permitindo alternar entre **Gemini (Google AI Studio)** e **Ollama** local via .env ou CLI sem alterar o núcleo, incluindo tratamento de limite de cota (429).
