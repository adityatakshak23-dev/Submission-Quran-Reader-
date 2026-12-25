FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY reading_layers.py bot.py source.py study.py search.py translations.py introduction.py introduction.pdf reading.pdf locations.json quran_text.json ./
COPY translations ./translations
COPY appendices ./appendices
COPY arabic.txt translit.txt ./reading_sources/
# Download the embedding model and index the supplied edition during build.
# At runtime, searches run locally using these cached files.
RUN python reading_layers.py
RUN python search.py
CMD ["python","-u","bot.py"]

