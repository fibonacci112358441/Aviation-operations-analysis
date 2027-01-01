# 1. Base Image:
# Define a standard Python runtime environment
FROM python:3.13-slim

# 2. Environment Configuration:
# Improve Python logging and module discovery
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

# 3. Working Directory:
# Define the application directory inside the container
WORKDIR /app

# 4. Dependency Management:
# Copy dependency specifications first
COPY requirements.txt .

# 5. Dependency Installation:
# Install Python libraries inside the container
RUN pip install --no-cache-dir -r requirements.txt

# 6. Application Packaging:
# Copy the required application source code
COPY dashboard.py fetch_aircraft.py ./
COPY pipelines/ ./pipelines/
COPY src/ ./src/
COPY sql/ ./sql/

# 7. Network Configuration:
# Document the dashboard service port
EXPOSE 8501

# 8. Application Entry Point:
# Start the Streamlit dashboard
CMD ["streamlit", "run", "dashboard.py", "--server.address=0.0.0.0"]