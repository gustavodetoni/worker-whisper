"""
Utilitários para manipulação de tempo e data.
"""

import time
from contextlib import contextmanager


@contextmanager
def timer(logger, description: str):
    """
    Um gerenciador de contexto para medir e logar o tempo de execução de um bloco de código.

    Args:
        logger: A instância do logger a ser usada.
        description: Descrição da operação sendo cronometrada.
    """
    start_time = time.time()
    yield
    end_time = time.time()
    duration = end_time - start_time
    logger.info(f"{description} em {duration:.2f}s")
