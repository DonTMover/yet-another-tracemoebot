FROM python:3.13-slim

# Copy project app folder into the image. Use a relative path so the build context is correct.
COPY app/ /app/

WORKDIR /app

# Install dependencies (requirements.txt is in the repo root)
RUN pip install --no-cache-dir -r /app/../requirements.txt || pip install --no-cache-dir -r requirements.txt

# Run the bot entrypoint (bot.py in the app folder)
CMD ["python", "bot.py"]