# Use the official lightweight Python image
FROM python:3.11-slim

# Allow statements and log messages to immediately appear in the Knative logs
ENV PYTHONUNBUFFERED True

# Set working directory
WORKDIR /app

# Copy requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the backend codebase
COPY . .

# Symlink memory folders to the GCS fuse mount
RUN rm -rf /app/Short_Term_Memory /app/Long_Term_Memory /app/Short_Information && \
    ln -s /app/gcs_memory/Short_Term_Memory /app/Short_Term_Memory && \
    ln -s /app/gcs_memory/Long_Term_Memory /app/Long_Term_Memory && \
    ln -s /app/gcs_memory/Short_Information /app/Short_Information

# Expose port 8080 as expected by Google Cloud Run
EXPOSE 8080

# Command to run the application using Uvicorn
# We bind to 0.0.0.0 to accept traffic from outside the container, and use the PORT environment variable if needed
CMD ["sh", "-c", "python -m uvicorn fastapi_server:app --host 0.0.0.0 --port ${PORT:-8080}"]
