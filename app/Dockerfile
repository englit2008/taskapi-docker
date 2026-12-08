# 1. Start  image
FROM python:3.12-slim

# 2. Working Directory
WORKDIR /app

# 3. requirements.txt (layer caching-ისთვის)
COPY requirements.txt .

# 4. Install Library
RUN pip install --no-cache-dir -r requirements.txt

# 5. Code 
COPY . .

# 6. User of without Rot
RUN useradd -m appuser
USER appuser

# 7. Port
EXPOSE 8000

# 8. Run Command
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
