# 🚀 Guia de Deploy no Render - com Keep-Alive

## 📋 Configuração no Render

### 1. **Build Command**

```bash
pip install -r requirements.txt
```

### 2. **Start Command** (Escolha uma opção)

#### ⭐ **Opção A: Gunicorn com Arquivo de Configuração (RECOMENDADO)**
```bash
gunicorn wsgi:app --config gunicorn_config.py
```

**Vantagens:**
- ✅ **Timeout otimizado**: 180s para operações de embedding do HuggingFace
- ✅ **Configuração centralizada**: Todos os parâmetros em `gunicorn_config.py`
- ✅ **Produção-ready**: Otimizado para ambientes de produção
- ✅ **Múltiplos workers**: Melhor performance
- ✅ **Keep-alive funciona**: Inicializado automaticamente
- ✅ **Fácil ajuste**: Modifique parâmetros via variáveis de ambiente

**Configurações incluídas:**
- `timeout = 180` - 3 minutos para operações longas
- `workers = 2` - 2 processos workers
- `preload_app = True` - Economiza memória
- `max_requests = 1000` - Previne memory leaks

---

#### **Opção B: Gunicorn com Parâmetros Inline**
```bash
gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 180
```

**Vantagens:**
- ✅ Servidor WSGI robusto para produção
- ✅ Múltiplos workers para melhor performance
- ✅ Keep-alive funciona automaticamente

**Explicação dos parâmetros:**
- `wsgi:app` - Aponta para o objeto `app` em `wsgi.py`
- `--bind 0.0.0.0:$PORT` - Liga em todas as interfaces
- `--workers 2` - 2 processos workers
- `--timeout 180` - Timeout de 180s (3 minutos)

---

#### **Opção C: Flask Run (Desenvolvimento/Teste)**
```bash
python -m flask run --host=0.0.0.0 --port=$PORT
```

**Vantagens:**
- ✅ Simples e rápido
- ✅ Keep-alive funciona automaticamente

**Desvantagens:**
- ⚠️ Menos robusto que Gunicorn
- ⚠️ Single-threaded (pode ser mais lento)

---

## ⚙️ Variáveis de Ambiente no Render

Adicione estas variáveis na seção **Environment** do Render:

### **Obrigatórias:**

```bash
# Weaviate
WEAVIATE_HOST=https://seu-cluster.weaviate.network
API_KEY_WEAVIATE=sua-chave-api-weaviate

# Supabase
SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_KEY=sua-chave-supabase

# GROQ (LLM)
GROQ_API_KEY=sua-chave-groq

# Hugging Face (Embeddings)
HUGGINGFACE_SPACE=dnzita/smartquote
# HUGGINGFACE_TOKEN=seu-token  # Opcional, apenas se Space for privado
```

### **Gunicorn (Opcionais - para ajustar performance):**

```bash
# Timeout de workers em segundos (padrão: 180)
GUNICORN_TIMEOUT=240  # 4 minutos se HF Space for muito lento

# Número de workers (padrão: 2)
GUNICORN_WORKERS=3  # Mais workers = mais paralelismo

# Reiniciar worker após N requisições (padrão: 1000)
GUNICORN_MAX_REQUESTS=500  # Previne memory leaks

# Nível de log (padrão: info)
GUNICORN_LOG_LEVEL=debug  # Para debugging
```

### **Keep-Alive (Opcionais):**

```bash
# Habilitar/desabilitar keep-alive (padrão: true)
HF_KEEPALIVE_ENABLED=true

# Intervalo entre pings em horas (padrão: 12)
HF_KEEPALIVE_INTERVAL_HOURS=12
```

### **Outras (Opcionais):**

```bash
# Configurações de timeout para embeddings
EMBEDDING_TIMEOUT=180
EMBEDDING_MAX_RETRIES=7
EMBEDDING_RETRY_BACKOFF=2.0

# Porta (Render define automaticamente)
# PORT=10000  # NÃO definir manualmente no Render
```

---

## 🔍 Como Verificar se o Keep-Alive Está Funcionando

### **1. Via Logs do Render**

Após o deploy, procure nos logs:

```
🚀 Inicializando serviços...
✅ Weaviate conectado
✅ Supabase conectado - 150 produtos indexados
✅ Decomposer (GROQ) inicializado
✅ Keep-Alive do Hugging Face Space iniciado
🔔 HuggingFace Keep-Alive configurado: enabled=true, interval=12h
🚀 Keep-Alive: Scheduler iniciado (ping a cada 12h)
🔥 Keep-Alive: Executando ping inicial...
🏓 Keep-Alive: Enviando ping ao Hugging Face Space...
✅ Keep-Alive: Ping #1 bem-sucedido em 2.87s (Space está acordado)
🎉 Todos os serviços inicializados com sucesso!
```

### **2. Via Endpoint de Status**

```bash
# Verificar status do keep-alive
curl https://seu-app.onrender.com/keepalive/status

# Resposta esperada:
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

### **3. Via Health Check**

```bash
# Health check inclui status do keep-alive
curl https://seu-app.onrender.com/health

# Ou simplesmente
curl https://seu-app.onrender.com/
```

---

## 🎯 Configuração Completa do Render Web Service

### **Web Service Settings:**

| Campo | Valor |
|-------|-------|
| **Name** | smartquote-python |
| **Environment** | Python 3 |
| **Region** | Frankfurt (ou mais próximo) |
| **Branch** | main |
| **Root Directory** | `busca_local` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn wsgi:app --config gunicorn_config.py` ⭐ |
| **Plan** | Free (ou Starter/Standard) |

**Alternativas para Start Command:**
- `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 180`
- `python -m flask run --host=0.0.0.0 --port=$PORT` (apenas teste)

---

## 📊 Monitoramento do Keep-Alive no Render

### **Logs em Tempo Real**

1. Acesse o dashboard do Render
2. Clique no seu serviço
3. Vá em **Logs**
4. Procure por mensagens do keep-alive:

```
✅ Keep-Alive: Ping #X bem-sucedido em X.XXs
```

### **Endpoints de Monitoramento**

```bash
# Status detalhado
GET https://seu-app.onrender.com/keepalive/status

# Forçar ping manual (teste)
POST https://seu-app.onrender.com/keepalive/ping

# Health check completo
GET https://seu-app.onrender.com/health
```

---

## 🛠️ Troubleshooting

### **Problema: Keep-alive não está iniciando**

**Verificar:**
1. Logs do Render procurando por erros
2. Se `HF_KEEPALIVE_ENABLED=true` está configurado
3. Se `HUGGINGFACE_SPACE` está correto

**Solução:**
```bash
# Verificar via endpoint
curl https://seu-app.onrender.com/keepalive/status

# Se retornar 404, keep-alive não iniciou
# Verificar logs de erro na inicialização
```

---

## 🆘 Troubleshooting

### **Problema: Worker Timeout (WORKER TIMEOUT)**

**Sintomas nos logs:**
```
[CRITICAL] WORKER TIMEOUT (pid:76)
Worker (pid:76) was sent SIGKILL! Perhaps out of memory?
```

**Causa:** Operações de embedding do HuggingFace demorando mais que o timeout do Gunicorn (padrão: 30s).

**Solução IMEDIATA:**

1. **Usar arquivo de configuração (RECOMENDADO):**
   - Altere Start Command para: `gunicorn wsgi:app --config gunicorn_config.py`
   - Já está configurado com `timeout=180s` (3 minutos)

2. **Ou aumentar timeout inline:**
   ```bash
   gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 180
   ```

3. **Ou via variável de ambiente:**
   - No Render: Settings → Environment → Add
   - `GUNICORN_TIMEOUT=240` (4 minutos)

**Timeouts recomendados:**
- **Mínimo:** 120s (2 minutos)
- **Recomendado:** 180s (3 minutos) - já configurado em `gunicorn_config.py`
- **Se HF Space muito lento:** 240-300s (4-5 minutos)

---

### **Problema: Out of Memory (RAM insuficiente)**

**Sintomas:**
```
Worker was sent SIGKILL! Perhaps out of memory?
```

**Solução:**
1. Reduza workers:
   ```bash
   GUNICORN_WORKERS=1
   ```
2. Upgrade do plano Render (mais RAM)
3. Otimize cache de embeddings

---

### **Problema: Pings estão falhando**

**Sintomas nos logs:**
```
❌ Keep-Alive: Ping falhou (falha #1): The read operation timed out
```

**Possíveis causas:**
1. Hugging Face Space está fora do ar
2. Problemas de rede do Render → HF
3. Space está muito lento

**Soluções:**
1. Verificar status do HF Space: https://huggingface.co/spaces/dnzita/smartquote
2. Aumentar timeout:
   ```bash
   EMBEDDING_TIMEOUT=240  # Aumentar para 240s
   ```
3. Forçar ping manual para teste:
   ```bash
   curl -X POST https://seu-app.onrender.com/keepalive/ping
   ```

---

### **Problema: Servidor não inicia**

**Possíveis causas:**
1. Erro no Start Command
2. Falta de variáveis de ambiente obrigatórias
3. Erro na importação do app

**Verificar nos logs:**
```bash
# Procurar por:
❌ Erro ao inicializar serviços
# ou
ImportError
# ou
ModuleNotFoundError
```

**Soluções:**
1. Verificar se todas variáveis obrigatórias estão definidas
2. Testar Start Command localmente primeiro
3. Verificar se `requirements.txt` está completo

---

## 🔒 Boas Práticas de Segurança

### **1. Variáveis de Ambiente**
- ✅ Nunca commitar `.env` no Git
- ✅ Usar variáveis de ambiente do Render
- ✅ Rotacionar chaves periodicamente

### **2. Chaves de API**
- ✅ Usar chaves separadas para dev/prod
- ✅ Revogar chaves antigas após mudança
- ✅ Limitar permissões ao mínimo necessário

---

## 📈 Otimizações para Produção

### **1. Workers do Gunicorn**

```bash
# Fórmula recomendada: (2 × CPU cores) + 1
# Render Free: 0.5 CPU = usar 2 workers
# Render Starter (1 CPU) = usar 3 workers
# Render Standard (2 CPU) = usar 5 workers

gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 3 --timeout 120
```

### **2. Timeout Adequado**

```bash
# Para HF Space (RECOMENDADO - use gunicorn_config.py):
gunicorn wsgi:app --config gunicorn_config.py  # timeout=180s

# Ou inline:
--timeout 180  # 3 minutos (recomendado para HF Space)

# Para requisições muito longas ou HF Space lento:
GUNICORN_TIMEOUT=240  # 4 minutos (via variável de ambiente)
```

### **3. Configurações de Keep-Alive**

```bash
# Produção (padrão):
HF_KEEPALIVE_INTERVAL_HOURS=12  # 2 pings/dia

# Alta disponibilidade:
HF_KEEPALIVE_INTERVAL_HOURS=6   # 4 pings/dia

# Economia (se HF Space raramente dorme):
HF_KEEPALIVE_INTERVAL_HOURS=24  # 1 ping/dia
```

---

## 🎉 Checklist de Deploy

Antes de fazer o deploy, verifique:

- [ ] Todas as variáveis de ambiente obrigatórias configuradas
- [ ] `requirements.txt` está completo e atualizado
- [ ] Start Command está correto (recomendado: Gunicorn)
- [ ] Root Directory configurado para `busca_local`
- [ ] Branch correto selecionado (`main`)
- [ ] `.env` **não** está commitado no Git
- [ ] Código testado localmente

Após o deploy:

- [ ] Verificar logs de inicialização
- [ ] Testar health check: `GET /health`
- [ ] Verificar keep-alive: `GET /keepalive/status`
- [ ] Testar busca: `POST /hybrid-search`
- [ ] Monitorar logs por alguns minutos

---

## 📚 Recursos Adicionais

- [Documentação do Render](https://render.com/docs)
- [Documentação do Gunicorn](https://docs.gunicorn.org/)
- [Documentação do Keep-Alive](./KEEPALIVE_README.md)
- [Troubleshooting Completo](./KEEPALIVE_HUGGINGFACE.md)

---

## 🆘 Suporte

Se encontrar problemas:

1. **Verificar logs do Render** primeiro
2. **Testar endpoints de status**: `/health`, `/keepalive/status`
3. **Verificar variáveis de ambiente**
4. **Consultar documentação** deste arquivo

---

**Última atualização:** 13 de outubro de 2025  
**Autor:** GitHub Copilot + DARIONZITA  
**Status:** ✅ Pronto para Deploy
