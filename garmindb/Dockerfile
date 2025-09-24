FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install GarminDB version 3.6.4 (working version) and Flask
RUN pip install --no-cache-dir garmindb==3.6.4 flask

# Create app directory
WORKDIR /app

# Copy API and wrapper scripts
COPY api.py ./
COPY garmindb-wrapper.py ./
COPY entrypoint.sh ./

# Make scripts executable
RUN chmod +x entrypoint.sh

# Create GarminDB config directory
RUN mkdir -p /root/.GarminDb

# Set entrypoint
ENTRYPOINT ["./entrypoint.sh"]
CMD ["sleep", "infinity"]