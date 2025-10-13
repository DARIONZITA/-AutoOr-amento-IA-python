# 🔔 Keep-Alive para Hugging Face Space - Guia Rápido

## 🎯 O que é?

Sistema automático que mantém o Hugging Face Space acordado, evitando que ele durma após 2 dias de inatividade.

## 🚀 Como usar?

### 1. **Inicialização Automática**

O keep-alive é iniciado automaticamente quando o servidor Flask inicia:

```bash
# Inicia o servidor (keep-alive inicia automaticamente)
python app.py
```

Você verá nos logs:
```
✅ Keep-Alive do Hugging Face Space iniciado
🚀 Keep-Alive: Scheduler iniciado (ping a cada 12h)
🔥 Keep-Alive: Executando ping inicial...
✅ Keep-Alive: Ping #1 bem-sucedido em 3.12s
```

### 2. **Verificar Status**

```bash
# Via API
curl http://localhost:5001/keepalive/status

# Resposta exemplo:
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

### 3. **Forçar Ping Manual (Teste)**

```bash
# Via API
curl -X POST http://localhost:5001/keepalive/ping

# Resposta:
{
  "success": true,
  "message": "Ping executado com sucesso"
}
```

### 4. **Executar Testes**

```bash
# Testa todos os endpoints do keep-alive
python test_keepalive.py

# Ou especificar URL customizada
python test_keepalive.py http://seu-servidor.com
```

## ⚙️ Configuração

### Variáveis de Ambiente

```bash
# .env ou variáveis de ambiente

# Habilitar/desabilitar (padrão: true)
HF_KEEPALIVE_ENABLED=true

# Intervalo entre pings em horas (padrão: 12)
HF_KEEPALIVE_INTERVAL_HOURS=12
```

### Exemplos de Configuração

**Padrão (recomendado para produção):**
```bash
HF_KEEPALIVE_ENABLED=true
HF_KEEPALIVE_INTERVAL_HOURS=12
# 2 pings por dia (a cada 12 horas)
```

**Mais agressivo:**
```bash
HF_KEEPALIVE_ENABLED=true
HF_KEEPALIVE_INTERVAL_HOURS=6
# 4 pings por dia (a cada 6 horas)
```

**Desabilitado:**
```bash
HF_KEEPALIVE_ENABLED=false
# Keep-alive não será executado
```

## 📊 Endpoints da API

### GET /keepalive/status
Retorna status completo do keep-alive

### POST /keepalive/ping
Força um ping imediato (útil para testes)

### GET /health
Health check incluindo status do keep-alive

## 🔍 Monitoramento

### Logs a Observar

**Funcionamento normal:**
```
🏓 Keep-Alive: Enviando ping ao Hugging Face Space...
✅ Keep-Alive: Ping #5 bem-sucedido em 2.34s (Space está acordado)
```

**Problemas:**
```
❌ Keep-Alive: Ping falhou (falha #1): The read operation timed out
```

### Métricas Importantes

- **total_pings**: Quantidade total de pings executados
- **total_failures**: Quantidade de falhas
- **last_ping_success**: Se o último ping foi bem-sucedido
- **next_ping_in_seconds**: Quanto tempo até o próximo ping

## 🛠️ Troubleshooting

### Keep-alive não está rodando

**Verificar:**
1. Checar logs de inicialização
2. Verificar variável `HF_KEEPALIVE_ENABLED`
3. Testar endpoint `/keepalive/status`

### Pings estão falhando

**Possíveis causas:**
1. HF Space está fora do ar
2. Problemas de rede/conectividade
3. Limite de rate do Hugging Face

**Ações:**
1. Verificar status do Space no Hugging Face
2. Testar ping manual: `curl -X POST http://localhost:5001/keepalive/ping`
3. Revisar logs para detalhes do erro

## 📁 Arquivos Relacionados

- **`hf_keepalive.py`** - Implementação principal do keep-alive
- **`app.py`** - Integração com o servidor Flask
- **`test_keepalive.py`** - Script de testes
- **`KEEPALIVE_HUGGINGFACE.md`** - Documentação completa

## 🎉 Benefícios

✅ **Elimina cold starts** - Space sempre pronto  
✅ **Melhora performance** - Tempo de resposta consistente  
✅ **Reduz timeouts** - Usuários têm melhor experiência  
✅ **Automático** - Funciona sem intervenção manual  
✅ **Monitorável** - Endpoints para verificar status  

## 💡 Dicas

1. **Produção**: Use intervalo de 12h (padrão)
2. **Desenvolvimento**: Pode desabilitar se não precisar
3. **Monitoramento**: Configure alertas para falhas > 5
4. **Custos**: Keep-alive tem custo mínimo no HF (requisições leves)

---

**Data:** 13 de outubro de 2025  
**Autor:** GitHub Copilot + DARIONZITA
