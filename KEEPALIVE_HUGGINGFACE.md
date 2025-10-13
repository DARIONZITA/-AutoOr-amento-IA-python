# Sistema de Keep-Alive para Hugging Face Space

## 📋 Visão Geral

Sistema automático que mantém o Hugging Face Space acordado enviando pings periódicos, evitando que ele durma após 2 dias de inatividade.

## 🎯 Problema Resolvido

**Antes:**
- Após ~48h de inatividade, o HF Space entra em modo "sleep"
- Primeira requisição após sleep demora muito (cold start)
- Usuários experimentam timeouts frequentes

**Agora:**
- Pings automáticos a cada 12 horas mantêm o Space acordado
- Tempo de resposta consistente
- Sem cold starts inesperados

## 🚀 Como Funciona

### 1. **Thread em Background**
```python
# Roda em thread daemon separada
# Não bloqueia o servidor principal
threading.Thread(target=_run_scheduler, daemon=True)
```

### 2. **Scheduler Periódico**
- **Intervalo padrão:** 12 horas (2 pings por dia)
- **Primeiro ping:** Imediato ao iniciar
- **Pings subsequentes:** A cada 12h

### 3. **Ping Simples**
```python
# Gera embedding de teste curto
embedding = client.encode("ping", model_choice="mpnet")
# Mantém o Space ativo sem consumir muitos recursos
```

## ⚙️ Configuração

### Variáveis de Ambiente

```bash
# Habilitar/desabilitar keep-alive (padrão: true)
HF_KEEPALIVE_ENABLED=true

# Intervalo entre pings em horas (padrão: 12)
HF_KEEPALIVE_INTERVAL_HOURS=12
```

### Configuração no Código

```python
# Em initialize_services() no app.py
start_keepalive(
    embedding_client=weaviate_manager.embedding_client,
    interval_hours=12
)
```

## 📊 Monitoramento

### 1. **Endpoint de Status**

```bash
GET /keepalive/status
```

**Resposta:**
```json
{
  "enabled": true,
  "running": true,
  "interval_hours": 12,
  "last_ping_time": "2025-10-13T14:30:00",
  "last_ping_success": true,
  "total_pings": 5,
  "total_failures": 0,
  "next_ping_in_seconds": 21600
}
```

### 2. **Health Check Integrado**

```bash
GET /health
```

Inclui status do keep-alive:
```json
{
  "status": "healthy",
  "services": {
    "weaviate": true,
    "supabase": true,
    "decomposer": true,
    "hf_keepalive": {
      "enabled": true,
      "running": true,
      "total_pings": 5,
      ...
    }
  }
}
```

### 3. **Forçar Ping Manual**

```bash
POST /keepalive/ping
```

**Resposta:**
```json
{
  "success": true,
  "message": "Ping executado com sucesso",
  "status": { ... }
}
```

## 📝 Logs

### Ping Bem-Sucedido
```
🏓 Keep-Alive: Enviando ping ao Hugging Face Space...
✅ Keep-Alive: Ping #5 bem-sucedido em 2.34s (Space está acordado)
```

### Ping com Falha
```
🏓 Keep-Alive: Enviando ping ao Hugging Face Space...
❌ Keep-Alive: Ping falhou (falha #1): The read operation timed out
```

### Ciclo de Vida
```
🔔 HuggingFace Keep-Alive configurado: enabled=true, interval=12h
🚀 Keep-Alive: Scheduler iniciado (ping a cada 12h)
🔥 Keep-Alive: Executando ping inicial...
✅ Keep-Alive: Ping #1 bem-sucedido em 3.12s (Space está acordado)
```

## 🎛️ Controle Programático

### Inicializar e Iniciar
```python
from hf_keepalive import start_keepalive

start_keepalive(
    embedding_client=client,
    interval_hours=12
)
```

### Verificar Status
```python
from hf_keepalive import get_keepalive

keepalive = get_keepalive()
status = keepalive.get_status()
print(f"Total de pings: {status['total_pings']}")
```

### Forçar Ping
```python
keepalive = get_keepalive()
success = keepalive.force_ping()
```

### Parar Keep-Alive
```python
from hf_keepalive import stop_keepalive

stop_keepalive()
```

## 🔍 Análise de Impacto

### Consumo de Recursos

**Por Ping:**
- 1 requisição HTTP ao HF Space
- Embedding de texto curto ("ping")
- ~2-5 segundos de processamento
- Mínimo impacto no Space

**Por Dia (2 pings):**
- 2 requisições
- ~10 segundos total
- Custo desprezível vs benefício

### Benefícios

✅ **Disponibilidade:** Space sempre pronto  
✅ **Performance:** Sem cold starts  
✅ **Experiência:** Usuários não sofrem timeouts  
✅ **Confiabilidade:** Sistema mais robusto  

## 🛠️ Troubleshooting

### Keep-Alive não está rodando

**Verificar:**
```bash
# 1. Checar se está habilitado
GET /keepalive/status

# 2. Ver logs de inicialização
grep "Keep-Alive" api-python.log
```

**Possíveis causas:**
- `HF_KEEPALIVE_ENABLED=false` no ambiente
- Erro ao inicializar embedding_client
- Thread não iniciou (erro no log)

### Pings estão falhando

**Verificar:**
```bash
# Status detalhado
GET /keepalive/status

# Ver total_failures e last_ping_success
```

**Ações:**
1. Verificar conectividade com HF Space
2. Checar status do Space no Hugging Face
3. Verificar se há problemas de rede/firewall
4. Forçar ping manual para testar

### Desempenho do Space ainda ruim

**Possível problema:**
- Space pode estar em tier gratuito com recursos limitados
- Considerar upgrade do Space no Hugging Face
- Avaliar migração para API dedicada

## 🔄 Ciclo de Vida Completo

```
1. Servidor inicia
   └─> initialize_services()
       └─> start_keepalive()
           ├─> Cria HuggingFaceKeepAlive
           ├─> Inicia thread daemon
           └─> Executa ping inicial

2. Loop de execução
   └─> A cada 12h
       ├─> Executa ping
       ├─> Registra sucesso/falha
       └─> Aguarda próximo ciclo

3. Servidor encerra
   └─> finally block
       └─> stop_keepalive()
           ├─> Sinaliza thread para parar
           └─> Aguarda thread terminar (timeout 5s)
```

## 📈 Recomendações

### Produção
- **Intervalo:** 12h (padrão) é ideal
- **Monitorar:** Checar `/keepalive/status` diariamente
- **Alertas:** Configurar alerta se `total_failures` > 5

### Desenvolvimento
- **Intervalo:** Pode usar 1-2h para testes
- **Desabilitar:** Se não quiser keep-alive local
  ```bash
  export HF_KEEPALIVE_ENABLED=false
  ```

### Custos
- **HF Free Tier:** Keep-alive é gratuito
- **HF Pro:** Sem impacto significativo
- **Considerar:** Se Space ficar muito caro, avaliar alternativas

## 📅 Manutenção

### Diária
- ✅ Verificar se pings estão funcionando
- ✅ Checar total_failures

### Semanal
- ✅ Analisar logs de keep-alive
- ✅ Verificar tendências de falhas

### Mensal
- ✅ Revisar configuração de intervalo
- ✅ Avaliar necessidade de ajustes

## 🎉 Conclusão

O sistema de keep-alive é uma solução simples e eficaz para manter o Hugging Face Space sempre pronto, eliminando problemas de cold start e melhorando significativamente a experiência do usuário.

---

**Implementado em:** 13 de outubro de 2025  
**Arquivo principal:** `hf_keepalive.py`  
**Integração:** `app.py`  
**Autor:** GitHub Copilot + DARIONZITA
