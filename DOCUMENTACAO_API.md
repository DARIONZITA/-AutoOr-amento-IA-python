# Documentação da API - Busca Local (smartQuote)

Este documento descreve todas as rotas expostas pela API Flask localizada em `busca_local/app.py`.
Contém descrições, parâmetros, exemplos de requests/responses e notas operacionais.

**Observação**: a API usa managers internos (`WeaviateManager`, `SupabaseManager`, `SolutionDecomposer`, `CotacaoManager`) e depende de variáveis de ambiente carregadas por `config.load_env()`.

**Variáveis importantes**:
- `GROQ_API_KEY`: chave usada pelo `SolutionDecomposer`.
- `PYTHON_API_PORT` / `PORT`: porta onde a API roda.
- `PYTHON_API_HOST`: host de bind (padrão `127.0.0.1`).
- `PYTHON_API_DEBUG`: `true`/`false` para debug.
- `LIMITE_PADRAO_RESULTADOS`, `LIMITE_MAXIMO_RESULTADOS`: limites usados pelas rotas.

**Uso geral**:
- Content-Type: `application/json` (quando enviar body JSON).
- Alguns endpoints esperam managers disponíveis (Weaviate / Supabase); caso não estejam disponíveis, o endpoint pode retornar erros 5xx ou mensagens específicas.

**Lista de rotas**

- **`GET /health`**
  - **Descrição**: Health check geral da API.
  - **Parâmetros**: nenhum.
  - **Retorna**: JSON com `status`, `timestamp` e campo `services` indicando disponibilidade de `weaviate`, `supabase`, `decomposer` e `hf_keepalive`.
  - **Códigos**: `200` (healthy), `500` (unhealthy / erro interno).
  - **Exemplo response (200)**:
    ```json
    {
      "status": "healthy",
      "timestamp": "2025-11-16T12:34:56.789",
      "services": {"weaviate": true, "supabase": true, "decomposer": true, "hf_keepalive": {}}
    }
    ```

- **`GET /`**
  - **Descrição**: Mesma função do `/health`. Health root.
  - **Parâmetros**: nenhum.
  - **Retorna**: mesmo formato de `/health`.

- **`GET /keepalive/status`**
  - **Descrição**: Retorna o status do mecanismo de keep-alive (Hugging Face Space ping, etc.).
  - **Parâmetros**: nenhum.
  - **Retorna**: JSON com informações do keepalive (implementação depende do `hf_keepalive`).
  - **Códigos**: `200` (ok), `404` (keep-alive não inicializado), `500` (erro interno).

- **`POST /keepalive/ping`**
  - **Descrição**: Força um ping imediato no serviço keep-alive.
  - **Headers**: `Content-Type: application/json` (opcional; body não é exigido).
  - **Retorna**: JSON com `success` (boolean), `message` e `status` atual do keepalive.
  - **Códigos**: `200` (ping bem-sucedido), `500` (falha no ping), `404` (keep-alive não inicializado).
  - **Exemplo request (curl)**:
    ```bash
    curl -X POST http://localhost:5001/keepalive/ping
    ```

- **`POST /process-interpretation`**
  - **Descrição**: Endpoint principal que recebe uma interpretação (ex.: interpretação de e-mail), decompondo-a em queries, executando busca em duas fases (local → cache), e retornando resumo/resultados e metadados.
  - **Headers**: `Content-Type: application/json`.
  - **Body (JSON)**:
    - `interpretation` (string ou objeto): campo obrigatório. Pode ser uma string ou um dicionário com campos extras como `id`, `emailId`, `tipo`, `prioridade`, `confianca`, `cliente`, `dados_bruto`.
    - `limite` (int, opcional): número máximo de resultados por query (padrão `LIMITE_PADRAO_RESULTADOS`). Se inválido, será substituído pelo padrão.
    - `usar_multilingue` (bool, opcional): se true, pesquisa também em índice multilíngue quando disponível (padrão `true`).
    - `criar_cotacao` (bool, opcional): se true, cria cotações automaticamente usando `CotacaoManager` (padrão `false`).
  - **Comportamento**:
    - Faz sincronização inicial com Supabase (quando disponível).
    - Usa `SolutionDecomposer` para gerar um `brief` (GROQ) e transforma em estrutura de queries com `gerar_estrutura_de_queries`.
    - Executa a busca em duas fases: primeiro origem `local`, depois `externo` (cache) apenas para queries faltantes.
    - Preserva relatórios LLM e gera itens faltantes / cotações se `criar_cotacao` estiver ativo.
  - **Retorna**: JSON com campos principais:
    - `status`: `success` ou `error`.
    - `processed_at`: timestamp.
    - `interpretation_id`, `email_id`, `tipo`, `prioridade`, `confianca` (quando presentes).
    - `dados_extraidos`: brief gerado pelo decomposer.
    - `faltantes`: lista de tarefas web sugeridas para queries sem resultado.
    - `resultado_resumo`: resumo compacto dos resultados por query (top N).
    - `metricas_busca`: métricas por fase (local/cache) e análises LLM preservadas.
  - **Códigos**: `200` (sucesso), `400` (bad request / validação), `500` (erro interno de processamento).
  - **Exemplo body**:
    ```json
    {
      "interpretation": {"id": "abc123", "solicitacao": "Preciso de 5 toners HP 85A"},
      "limite": 5,
      "usar_multilingue": true,
      "criar_cotacao": false
    }
    ```
  - **Exemplo response (sucesso simplificado)**:
    ```json
    {
      "status": "success",
      "processed_at": "2025-11-16T12:35:00",
      "interpretation_id": "abc123",
      "dados_extraidos": {"brief": "..."},
      "faltantes": [],
      "resultado_resumo": {"Q0": [{"nome":"Toner HP 85A","preco":120.0}]},
      "metricas_busca": {"fase_local": {...}, "fase_cache": {...}}
    }
    ```

- **`POST /hybrid-search`**
  - **Descrição**: Executa uma busca híbrida ponderada diretamente (sem passar pelo decomposer). Útil para consultas ad-hoc.
  - **Headers**: `Content-Type: application/json`.
  - **Body (JSON)**:
    - `pesquisa` (string, obrigatório): termo ou frase para pesquisa.
    - `filtros` (objeto, opcional): filtros aplicáveis à busca (como `categoria`, `origem`, `preco_min`, etc.). O formato de filtros depende de `buscar_hibrido_ponderado`.
    - `limite` (int, opcional): máximo resultados por espaço (padrão `LIMITE_PADRAO_RESULTADOS`).
    - `usar_multilingue` (bool, opcional): se true, busca em `vetor_multilingue` quando disponível.
  - **Retorna**: JSON com `status`, `resultados` (lista de produtos agregados), `total_encontrados`, `espacos_pesquisados`, `query`, `filtros`, `timestamp`.
  - **Códigos**: `200` (sucesso), `400` (campo `pesquisa` ausente), `500` (erro interno).
  - **Exemplo body**:
    ```json
    {"pesquisa": "toner 85A", "limite": 10, "filtros": {"categoria": "impressoras"}}
    ```

- **`POST /sync-products`**
  - **Descrição**: Solicita sincronização completa entre Supabase e Weaviate (inclui remoção de órfãos e indexação de novos produtos).
  - **Headers**: `Content-Type: application/json` (opcional).
  - **Parâmetros**: nenhum no endpoint (chama `supabase_manager.refresh()` internamente).
  - **Retorna**: JSON com métricas: `produtos_total_supabase`, `produtos_novos_indexados`, `produtos_removidos`, `falhas`, `timestamp`.
  - **Códigos**: `200` (sucesso), `503` (Supabase não disponível), `500` (erro interno).

- **`GET /sync-status`**
  - **Descrição**: Retorna informações sobre a disponibilidade de Supabase e Weaviate, contagens de produtos e se estão sincronizados.
  - **Parâmetros**: nenhum.
  - **Retorna**: JSON com:
    - `timestamp`, `supabase_available`, `weaviate_available`, `produtos_supabase`, `produtos_weaviate`, `sincronizado`.
  - **Códigos**: `200` (ok), `500` (erro interno).

**Exemplos de uso (curl)**

- Health:
  ```bash
  curl http://localhost:5001/health
  ```

- Hybrid search (curl):
  ```bash
  curl -X POST http://localhost:5001/hybrid-search \
    -H "Content-Type: application/json" \
    -d '{"pesquisa":"toner 85A","limite":5}'
  ```

- Process interpretation (curl):
  ```bash
  curl -X POST http://localhost:5001/process-interpretation \
    -H "Content-Type: application/json" \
    -d '{"interpretation":{"id":"abc","solicitacao":"Preciso de 2 toners"}}'
  ```

**Exemplo em Python (requests)**

```python
import requests

BASE = 'http://localhost:5001'

resp = requests.post(f"{BASE}/hybrid-search", json={"pesquisa":"toner 85A","limite":5})
print(resp.status_code, resp.json())
```

**Notas operacionais e observações**
- A API tenta inicializar `WeaviateManager`, `SupabaseManager` e `SolutionDecomposer` ao importar o módulo (`initialize_services()`), portanto a primeira carga do módulo executa conexões e indexações. Em ambientes de produção (Gunicorn), essa inicialização ocorre no processo de worker.
- Se deseja rodar localmente, exporte as variáveis de ambiente e execute `python app.py` dentro de `busca_local` (ou use Gunicorn configurado no repositório).
- Logs: a API escreve logs em `api-python.log` (além do stdout).
- Timeouts e limitações: algumas operações (sincronização, chamadas a LLM) podem ser demoradas; ver `FIX_WORKER_TIMEOUT.md` e `KEEPALIVE_README.md` para estratégias de implantação.

Se quiser, eu posso:
- adicionar exemplos adicionais (ex.: payloads reais retornados por `process-interpretation`),
- colocar este arquivo em outro local ou nome (ex.: `API_USO.md`),
- adicionar um section com exemplos para erro e troubleshooting.

---
Arquivo gerado automaticamente a partir do código em `busca_local/app.py`.
