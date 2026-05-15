# 1. Usamos una imagen oficial de Python ligera como base
FROM python:3.11-slim

# 2. Establecemos el directorio de trabajo dentro del contenedor
WORKDIR /app

# 3. Instalamos herramientas básicas del sistema (por si alguna librería compila en C)
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*

# 4. Copiamos la lista de requerimientos e instalamos todo
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5.Descargamos los modelos de NLTK y SpaCy dentro de la imagen
# Esto evita que la aplicación intente descargarlos cada vez que arranca
RUN python -m nltk.downloader punkt punkt_tab
RUN python -m spacy download en_core_web_sm
RUN python -m spacy download es_core_news_sm

# 6. Copiamos todo el código fuente del proyecto al contenedor
COPY . .

# 7. Creamos las carpetas de persistencia por si Git no las sube
RUN mkdir -p models uploads

# 8. Exponemos el puerto 8000 (el de Uvicorn)
EXPOSE 8000

# 9. Comando maestro para arrancar la API cuando el contenedor se inicie
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
