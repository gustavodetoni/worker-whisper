"""
Utilitários para interações com a AWS.
"""

from urllib.parse import urlparse


def parse_s3_url(s3_url: str) -> tuple[str, str]:
    """
    Analisa uma URL S3 e extrai o nome do bucket e a chave do objeto.

    Args:
        s3_url: A URL S3 no formato 's3://bucket-name/key/to/object'.

    Returns:
        Uma tupla contendo (bucket_name, object_key).

    Lança:
        ValueError: Se a URL S3 for inválida.
    """
    parsed_url = urlparse(s3_url)
    if parsed_url.scheme != "s3":
        raise ValueError(f"URL S3 inválida: {s3_url}. Deve começar com 's3://'")

    bucket_name = parsed_url.netloc
    object_key = parsed_url.path.lstrip("/")

    if not bucket_name or not object_key:
        raise ValueError(f"URL S3 mal formatada: {s3_url}")

    return bucket_name, object_key
