FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY README.md .
COPY .env* .
COPY src/ /app/
COPY mock_hr_data.csv /app/

# Install dependencies
RUN pip install --no-cache-dir -e .

EXPOSE 5000

# Run the agent from the app root
CMD ["python", "__main__.py", "--host", "0.0.0.0", "--port", "5000"]
