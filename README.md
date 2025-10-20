# Whisper Transcriber Service

Este é um microsserviço em Python para transcrição de áudio assíncrona usando `faster-whisper`, AWS SQS e S3.

O serviço foi projetado para ser robusto, escalável e seguro, processando uma fila de trabalhos de transcrição, publicando os resultados e tratando os dados de acordo com a LGPD.

## Funcionalidades

- **Processamento Assíncrono**: Consome mensagens de uma fila SQS de entrada.
- **Transcrição com IA**: Utiliza `faster-whisper` para transcrições rápidas e precisas, com suporte a GPU.
- **Integração com AWS**: Baixa áudios do S3 e publica resultados em outra fila SQS.
- **Conformidade com LGPD**: Deleta o áudio original do S3 após o processamento bem-sucedido.
- **Segurança**: Valida um token de segurança interno para cada mensagem.
- **Monitoramento**: Logs estruturados e detalhados com `loguru`.
- **Configuração Flexível**: Todas as configurações são gerenciadas via variáveis de ambiente (`.env`).
- **Containerizado**: Pronto para deploy com Docker.

## Estrutura do Projeto

O projeto segue uma estrutura modular para facilitar a manutenção e o desenvolvimento:

```
whisper-transcriber-service/
│
├── app/
│   ├── core/         # Configurações, logs, segurança
│   ├── aws/          # Clientes para S3 e SQS
│   ├── services/     # Lógica de negócio (processador, transcritor)
│   ├── models/       # Modelos de dados (Pydantic)
│   ├── utils/        # Utilitários (áudio, exceções)
│   └── tests/        # Testes unitários
│
├── Dockerfile
├── requirements.txt
├── .env
├── .env.example
├── docker-compose.yml
└── README.md
```

## Pré-requisitos

- Docker
- Docker Compose
- Conta na AWS com credenciais configuradas

## Como Executar

1.  **Clone o repositório:**
    ```bash
    git clone <url-do-repositorio>
    cd whisper-transcriber-service
    ```

2.  **Configure as variáveis de ambiente:**
    - Renomeie o arquivo `.env.example` para `.env`.
    - Preencha todas as variáveis com suas credenciais e URLs da AWS.

    ```ini
    AWS_REGION=us-east-1
    INPUT_SQS_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/XXXX/sua-fila-de-entrada
    OUTPUT_SQS_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/XXXX/sua-fila-de-saida
    AWS_ACCESS_KEY_ID=SUA_ACCESS_KEY
    AWS_SECRET_ACCESS_KEY=SUA_SECRET_KEY
    AWS_BUCKET_NAME=seu-bucket-de-audios
    SECURITY_TOKEN=uma-chave-secreta-forte
    WHISPER_MODEL=small # ou base, medium, large-v2, etc.
    ```

3.  **Construa e execute o container Docker:**

    - **Usando Docker Compose (recomendado):**
      ```bash
      docker-compose up --build
      ```

    - **Usando Docker:**
      ```bash
      # Construa a imagem
      docker build -t whisper-transcriber .

      # Execute o container
      docker run --env-file .env whisper-transcriber
      ```

4.  **Envie uma mensagem para a fila de entrada (INPUT_SQS_QUEUE_URL):**

    A mensagem deve ter o seguinte formato JSON:

    ```json
    {
      "userId": "user-123",
      "squadId": "squad-456",
      "transcriptionId": "transcription-abc",
      "categories": ["atendimento", "suporte"],
      "audioUrl": "s3://seu-bucket-de-audios/caminho/para/audio.mp3",
      "language": "pt",
      "token": "uma-chave-secreta-forte"
    }
    ```

5.  **Monitore os Logs:**

    O serviço exibirá logs detalhados no console, informando cada etapa do processo.

    ```
    [2025-10-15 12:00:00] [INFO] Configuração validada com sucesso.
    [2025-10-15 12:00:01] [INFO] 🚀 Aguardando mensagens na fila...
    [2025-10-15 12:00:05] [INFO] ⬇️ Baixando áudio: s3://seu-bucket-de-audios/caminho/para/audio.mp3
    [2025-10-15 12:00:06] [INFO] 🎙️ Iniciando transcrição com modelo small (GPU)
    [2025-10-15 12:00:09] [INFO] ✅ Transcrição concluída em 3.12s
    [2025-10-15 12:00:09] [INFO] 🗑️ Deletando áudio do bucket (LGPD)
    [2025-10-15 12:00:10] [INFO] 📤 Publicando resultado na fila de saída
    [2025-10-15 12:00:10] [INFO] ✅ Mensagem processada com sucesso
    ```

## Fluxo de Processamento

1.  O serviço escuta a fila `INPUT_SQS_QUEUE_URL`.
2.  Ao receber uma mensagem, valida o `token` de segurança.
3.  Baixa o áudio do S3 especificado em `audioUrl`.
4.  Transcreve o áudio usando `faster-whisper`.
5.  Calcula a duração do áudio.
6.  Cria uma nova mensagem com a transcrição e a duração.
7.  Publica o resultado na fila `OUTPUT_SQS_QUEUE_URL`.
8.  Deleta o áudio original do bucket S3.
9.  Deleta a mensagem da fila de entrada.
10. Em caso de erro, a mensagem não é deletada e pode ser reprocessada.
