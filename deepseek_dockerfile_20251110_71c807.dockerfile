# Используем официальный Python образ
FROM python:3.9-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем зависимости
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY . .

# Создаем папку для базы данных
RUN mkdir -p /app/data

# Открываем порт
EXPOSE 5000

# Запускаем приложение
CMD ["python", "main.py"]