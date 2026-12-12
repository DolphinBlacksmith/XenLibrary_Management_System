FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py init_db.py schema.sql tests.py XenLibrary_ERD_Modeli.pdf ./

EXPOSE 8501

CMD ["sh", "-c", "python init_db.py && streamlit run app.py --server.address=0.0.0.0 --server.port=8501 --server.headless=true"]
