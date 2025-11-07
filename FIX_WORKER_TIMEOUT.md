# ⚡ SOLUÇÃO RÁPIDA: Worker Timeout no Render

## 🚨 Problema
```
[CRITICAL] WORKER TIMEOUT (pid:76)
Worker (pid:76) was sent SIGKILL!
```

## ✅ Solução em 2 Passos

### **Passo 1: Commit do arquivo de configuração**

```powershell
cd "C:\Users\DELL\Downloads\smartquote-backend-main (1)\smartquote-backend-main\busca_local"
git add gunicorn_config.py DEPLOY_RENDER.md
git commit -m "Fix: Adicionar gunicorn_config.py com timeout de 180s para HF Space"
git push
```

### **Passo 2: Atualizar Start Command no Render**

1. Acesse: https://dashboard.render.com
2. Clique no seu serviço **smartquote-python**
3. Vá em **Settings** → **Build & Deploy**
4. Altere **Start Command** para:

```bash
gunicorn wsgi:app --config gunicorn_config.py
```

5. Clique em **Save Changes**
6. Aguarde o redeploy automático

---

## 📊 O que isso faz?

- ✅ Aumenta timeout de **30s** → **180s** (3 minutos)
- ✅ Aguarda operações longas do HuggingFace Space
- ✅ Evita worker timeout prematuros
- ✅ Mantém todas as outras configurações

---

## 🔍 Como verificar se funcionou?

Nos logs do Render, você deve ver:

```
✅ Gunicorn está pronto para receber requisições!
⚙️  Workers: 2
⏱️  Timeout: 180s
🔗 Binding: 0.0.0.0:10000
```

E **não deve mais aparecer**:
```
[CRITICAL] WORKER TIMEOUT (pid:X)  # ❌ Isso não deve mais aparecer
```

---

## 🎯 Alternativa SEM arquivo de configuração

Se preferir não usar `gunicorn_config.py`, use este Start Command:

```bash
gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 180
```

---

## 📈 Ajustes Avançados (Opcional)

Se ainda tiver problemas, adicione estas **variáveis de ambiente** no Render:

```bash
GUNICORN_TIMEOUT=240        # 4 minutos (se HF Space for muito lento)
GUNICORN_WORKERS=1          # 1 worker (se estiver com pouca RAM)
GUNICORN_LOG_LEVEL=debug    # Logs detalhados para debugging
```

---

## ✅ Checklist

- [ ] Commitar `gunicorn_config.py`
- [ ] Push para GitHub
- [ ] Alterar Start Command no Render
- [ ] Aguardar redeploy
- [ ] Verificar logs: procurar "Timeout: 180s"
- [ ] Testar requisição: `POST /process-interpretation`

---

## 🔗 Mais Informações

- [Guia Completo de Deploy](./DEPLOY_RENDER.md)
- [Configuração do Gunicorn](./gunicorn_config.py)
- [Keep-Alive Documentation](./KEEPALIVE_README.md)
