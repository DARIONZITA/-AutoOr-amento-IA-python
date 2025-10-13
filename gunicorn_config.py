"""
Configuração do Gunicorn para produção (Render, Heroku, etc.)

Este arquivo define configurações otimizadas para operações de busca
com embeddings que podem levar tempo (conexão HuggingFace Space).
"""

import multiprocessing
import os

# Binding
bind = f"0.0.0.0:{os.environ.get('PORT', '5001')}"

# Workers
workers = int(os.environ.get('GUNICORN_WORKERS', '2'))
worker_class = 'sync'  # sync é melhor para operações com I/O bloqueante

# Timeouts (SEM LIMITES para operações longas)
# Configurado para permitir operações muito longas (embeddings, LLM, etc.)
timeout = int(os.environ.get('GUNICORN_TIMEOUT', '0'))  # 0 = INFINITO (sem timeout)
graceful_timeout = int(os.environ.get('GUNICORN_GRACEFUL_TIMEOUT', '120'))
keepalive = int(os.environ.get('GUNICORN_KEEPALIVE', '5'))

# Logging
accesslog = '-'  # STDOUT
errorlog = '-'   # STDERR
loglevel = os.environ.get('GUNICORN_LOG_LEVEL', 'info')
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Preload
preload_app = True  # Carrega app antes de forkar workers (economiza memória)

# Limite de requisições por worker (previne memory leaks)
max_requests = int(os.environ.get('GUNICORN_MAX_REQUESTS', '1000'))
max_requests_jitter = int(os.environ.get('GUNICORN_MAX_REQUESTS_JITTER', '50'))

# Configurações de desenvolvimento
if os.environ.get('FLASK_ENV') == 'development':
    reload = True
    workers = 1
else:
    reload = False

# Configurações de recursos
worker_tmp_dir = '/dev/shm'  # Use RAM para temporary files (se disponível)

# Hooks
def on_starting(server):
    """Chamado quando o servidor está iniciando"""
    server.log.info("🚀 Gunicorn está iniciando...")

def on_reload(server):
    """Chamado quando o servidor recarrega"""
    server.log.info("🔄 Gunicorn está recarregando...")

def when_ready(server):
    """Chamado quando o servidor está pronto"""
    server.log.info("✅ Gunicorn está pronto para receber requisições!")
    server.log.info(f"⚙️  Workers: {workers}")
    server.log.info(f"⏱️  Timeout: {timeout}s")
    server.log.info(f"🔗 Binding: {bind}")

def worker_exit(server, worker):
    """Chamado quando um worker morre"""
    server.log.warning(f"⚠️  Worker {worker.pid} saiu")

def worker_abort(worker):
    """Chamado quando um worker é abortado"""
    worker.log.error(f"❌ Worker {worker.pid} foi abortado (timeout ou erro crítico)")
