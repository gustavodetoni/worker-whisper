"""
Módulo para validar as variáveis de ambiente essenciais para a aplicação.
"""

from app.core import config
from app.utils.exceptions import EnvValidationError
from app.core.logger import logger


def validate_environment_variables():
    """
    Verifica se todas as variáveis de ambiente obrigatórias estão definidas.

    Lança:
        EnvValidationError: Se uma ou mais variáveis obrigatórias não estiverem definidas.
    """
    logger.info("Validando variáveis de ambiente...")
    missing_vars = []
    for var_name in config.REQUIRED_ENV_VARS:
        if not getattr(config, var_name):
            missing_vars.append(var_name)

    if missing_vars:
        error_message = f"As seguintes variáveis de ambiente obrigatórias não foram definidas: {', '.join(missing_vars)}"
        logger.error(error_message)
        raise EnvValidationError(error_message)

    logger.info("Variáveis de ambiente validadas com sucesso.")
