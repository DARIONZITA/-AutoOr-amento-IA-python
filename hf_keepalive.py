"""
Módulo de Keep-Alive para Hugging Face Space
Mantém o Space acordado enviando pings periódicos
"""
import threading
import time
import logging
from datetime import datetime, timedelta
from typing import Optional
import os

logger = logging.getLogger(__name__)

class HuggingFaceKeepAlive:
    """
    Gerenciador de keep-alive para Hugging Face Space.
    Envia pings periódicos para manter o Space acordado.
    """
    
    def __init__(
        self,
        embedding_client=None,
        interval_hours: int = 12,  # Ping a cada 12 horas (2x por dia)
        enabled: bool = True
    ):
        """
        Inicializa o keep-alive scheduler.
        
        Args:
            embedding_client: Cliente de embeddings do Hugging Face
            interval_hours: Intervalo entre pings em horas (padrão: 12h)
            enabled: Se o keep-alive está habilitado (padrão: True)
        """
        self.embedding_client = embedding_client
        self.interval_hours = int(os.environ.get('HF_KEEPALIVE_INTERVAL_HOURS', interval_hours))
        self.enabled = enabled and os.environ.get('HF_KEEPALIVE_ENABLED', 'true').lower() != 'false'
        self.interval_seconds = self.interval_hours * 3600
        
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._last_ping_time: Optional[datetime] = None
        self._last_ping_success: Optional[bool] = None
        self._ping_count = 0
        self._failure_count = 0
        
        logger.info(
            f"🔔 HuggingFace Keep-Alive configurado: "
            f"enabled={self.enabled}, interval={self.interval_hours}h"
        )
    
    def _do_ping(self) -> bool:
        """
        Executa um ping no Hugging Face Space.
        
        Returns:
            True se o ping foi bem-sucedido, False caso contrário
        """
        if not self.embedding_client:
            logger.warning("⚠️ Keep-Alive: Cliente de embeddings não configurado")
            return False
        
        try:
            logger.info("🏓 Keep-Alive: Enviando ping ao Hugging Face Space...")
            start_time = time.time()
            
            # Fazer uma chamada simples de teste usando o cliente
            # Usa texto curto para minimizar processamento
            test_text = "ping"
            
            # Tentar gerar embedding (isso mantém o Space ativo)
            result = self.embedding_client.encode(test_text, model_choice="mpnet")
            
            elapsed = time.time() - start_time
            
            if result and len(result) > 0:
                self._last_ping_success = True
                self._ping_count += 1
                logger.info(
                    f"✅ Keep-Alive: Ping #{self._ping_count} bem-sucedido em {elapsed:.2f}s "
                    f"(Space está acordado)"
                )
                return True
            else:
                raise Exception("Resposta vazia do Space")
                
        except Exception as e:
            self._last_ping_success = False
            self._failure_count += 1
            logger.error(
                f"❌ Keep-Alive: Ping falhou (falha #{self._failure_count}): {e}"
            )
            return False
        finally:
            self._last_ping_time = datetime.now()
    
    def _run_scheduler(self):
        """
        Loop principal do scheduler que executa pings periódicos.
        """
        logger.info(
            f"🚀 Keep-Alive: Scheduler iniciado (ping a cada {self.interval_hours}h)"
        )
        
        # Primeiro ping imediato ao iniciar
        logger.info("🔥 Keep-Alive: Executando ping inicial...")
        self._do_ping()
        
        while not self._stop_event.is_set():
            # Aguardar intervalo ou até receber sinal de parada
            if self._stop_event.wait(timeout=self.interval_seconds):
                # Stop event foi setado, sair do loop
                break
            
            # Executar ping
            self._do_ping()
        
        logger.info("🛑 Keep-Alive: Scheduler encerrado")
    
    def start(self):
        """
        Inicia o scheduler de keep-alive em background thread.
        """
        if not self.enabled:
            logger.info("⏸️ Keep-Alive: Desabilitado (não será iniciado)")
            return
        
        if self._thread and self._thread.is_alive():
            logger.warning("⚠️ Keep-Alive: Scheduler já está rodando")
            return
        
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run_scheduler,
            daemon=True,  # Thread daemon para não bloquear shutdown
            name="HF-KeepAlive"
        )
        self._thread.start()
        logger.info("✅ Keep-Alive: Thread iniciada com sucesso")
    
    def stop(self):
        """
        Para o scheduler de keep-alive.
        """
        if not self._thread or not self._thread.is_alive():
            logger.info("ℹ️ Keep-Alive: Scheduler não está rodando")
            return
        
        logger.info("🛑 Keep-Alive: Parando scheduler...")
        self._stop_event.set()
        
        # Aguardar thread terminar (timeout de 5s)
        self._thread.join(timeout=5)
        
        if self._thread.is_alive():
            logger.warning("⚠️ Keep-Alive: Thread não terminou a tempo")
        else:
            logger.info("✅ Keep-Alive: Scheduler parado com sucesso")
    
    def get_status(self) -> dict:
        """
        Retorna o status atual do keep-alive.
        
        Returns:
            Dicionário com informações de status
        """
        return {
            "enabled": self.enabled,
            "running": self._thread and self._thread.is_alive(),
            "interval_hours": self.interval_hours,
            "last_ping_time": self._last_ping_time.isoformat() if self._last_ping_time else None,
            "last_ping_success": self._last_ping_success,
            "total_pings": self._ping_count,
            "total_failures": self._failure_count,
            "next_ping_in_seconds": (
                self.interval_seconds - (datetime.now() - self._last_ping_time).total_seconds()
                if self._last_ping_time else 0
            )
        }
    
    def force_ping(self) -> bool:
        """
        Força um ping imediato (útil para testes).
        
        Returns:
            True se o ping foi bem-sucedido, False caso contrário
        """
        logger.info("🎯 Keep-Alive: Ping forçado manualmente")
        return self._do_ping()


# Instância global do keep-alive (será inicializada no app.py)
_keepalive_instance: Optional[HuggingFaceKeepAlive] = None


def init_keepalive(embedding_client, **kwargs) -> HuggingFaceKeepAlive:
    """
    Inicializa e retorna a instância global do keep-alive.
    
    Args:
        embedding_client: Cliente de embeddings do Hugging Face
        **kwargs: Argumentos adicionais para HuggingFaceKeepAlive
        
    Returns:
        Instância do HuggingFaceKeepAlive
    """
    global _keepalive_instance
    
    if _keepalive_instance is not None:
        logger.warning("⚠️ Keep-Alive: Instância já existe, retornando existente")
        return _keepalive_instance
    
    _keepalive_instance = HuggingFaceKeepAlive(embedding_client, **kwargs)
    return _keepalive_instance


def get_keepalive() -> Optional[HuggingFaceKeepAlive]:
    """
    Retorna a instância global do keep-alive.
    
    Returns:
        Instância do HuggingFaceKeepAlive ou None se não inicializado
    """
    return _keepalive_instance


def start_keepalive(embedding_client=None, **kwargs):
    """
    Inicializa e inicia o keep-alive em uma única chamada.
    
    Args:
        embedding_client: Cliente de embeddings (opcional se já existe instância)
        **kwargs: Argumentos adicionais para HuggingFaceKeepAlive
    """
    global _keepalive_instance
    
    if _keepalive_instance is None:
        if embedding_client is None:
            raise ValueError("embedding_client é obrigatório na primeira inicialização")
        _keepalive_instance = init_keepalive(embedding_client, **kwargs)
    
    _keepalive_instance.start()


def stop_keepalive():
    """
    Para o keep-alive global.
    """
    if _keepalive_instance:
        _keepalive_instance.stop()
