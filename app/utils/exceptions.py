"""
Módulo para exceções customizadas da aplicação.
"""


class EnvValidationError(Exception):
    """Lançada quando uma variável de ambiente obrigatória não está definida."""

    def __init__(self, variable_name: str):
        self.variable_name = variable_name
        super().__init__(
            f"Variável de ambiente obrigatória não encontrada: {variable_name}"
        )


class TranscriptionError(Exception):
    """Lançada para erros durante o processo de transcrição."""

    pass


class S3DownloadError(Exception):
    """Lançada para erros ao baixar arquivos do S3."""

    pass


class OperationalError(Exception):
    """Lançada para erros operacionais que podem ser transitórios."""

    pass


class SecurityTokenError(Exception):
    """Lançada quando o token de segurança é inválido ou ausente."""

    pass
