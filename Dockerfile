FROM python:3.12-slim

# Define diretório de trabalho
WORKDIR /app

# Copia apenas o requirements primeiro
COPY requirements.txt .

# Instala dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do projeto
COPY . .

# Expõe a porta da aplicação
EXPOSE 5000

# Comando para subir a aplicação
CMD ["python", "main.py"]