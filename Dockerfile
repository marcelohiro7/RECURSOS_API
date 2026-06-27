# ─── Estágio 1: Build ───────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /app

# Instala dependências em um ambiente virtual isolado
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ─── Estágio 2: Runtime ─────────────────────────────────────────────
FROM python:3.12-slim

WORKDIR /app

# Copia os pacotes instalados do estágio anterior
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copia o código-fonte e os dados
COPY main.py .
COPY dados/ ./dados/

# Expõe a porta padrão do Uvicorn
EXPOSE 8000

# Comando para iniciar a API em modo produção
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
