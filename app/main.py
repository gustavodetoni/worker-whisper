"""
Arquivo de entrada (entrypoint) da aplicação.

Este script inicializa os componentes essenciais e inicia o loop de processamento de mensagens.
"""

import sys
from app.core.logger import logger
from app.services.env_validator import validate_environment_variables
from app.services.message_processor import start_processing_loop
from app.utils.exceptions import EnvValidationError


def main():
    """
    Função principal que orquestra a inicialização e execução do serviço.
    """
    try:
        logger.info("Iniciando o Whisper Transcriber Service...")
        validate_environment_variables()

        start_processing_loop()

    except EnvValidationError as e:
        logger.critical(f"Falha na inicialização: {e}. O serviço não pode continuar.")
        sys.exit(1)
    except RuntimeError as e:
        logger.critical(f"Erro crítico durante a inicialização: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Serviço interrompido pelo usuário. Desligando...")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Um erro fatal e inesperado ocorreu: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
