"""
Módulo de segurança para validação de tokens.
"""

from app.core import config
from app.core.logger import logger
from app.utils.exceptions import SecurityTokenError


def validate_security_token(token: str):
    """
    Valida se o token fornecido na mensagem corresponde ao token de segurança da aplicação.

    Args:
        token: O token recebido na mensagem SQS.

    Lança:
        SecurityTokenError: Se o token for inválido ou não corresponder.
    """
    if not token or token != config.SECURITY_TOKEN:
        logger.warning("Falha na validação de segurança: token inválido ou ausente.")
        raise SecurityTokenError("Token de segurança inválido.")

    logger.debug("Token de segurança validado com sucesso.")
