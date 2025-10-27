"""
Módulo de configuração para carregar e fornecer acesso às variáveis de ambiente.
"""

import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION")
INPUT_SQS_QUEUE_URL = os.getenv("INPUT_SQS_QUEUE_URL")
OUTPUT_SQS_QUEUE_URL = os.getenv("OUTPUT_SQS_QUEUE_URL")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")

SECURITY_TOKEN = os.getenv("SECURITY_TOKEN")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

REQUIRED_ENV_VARS = [
    "AWS_REGION",
    "INPUT_SQS_QUEUE_URL",
    "OUTPUT_SQS_QUEUE_URL",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "AWS_BUCKET_NAME",
    "SECURITY_TOKEN",
    "WHISPER_MODEL",
    "WEBHOOK_URL",
    "WEBHOOK_SECRET",
]
