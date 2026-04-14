FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY nvidia-nim-proxy.py .

# Expose port
EXPOSE 5000

# Set default environment variables
ENV NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
ENV DEFAULT_MODEL=meta/llama-3.1-405b-instruct

# Run the application
CMD ["python", "nvidia-nim-proxy.py"]
