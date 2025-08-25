# Use an official Python runtime as a parent image
FROM python:3.11-slim


RUN apt-get update && apt-get install -y \
    gcc \
    build-essential \
    python3-dev \
    libssl-dev \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY ./requirements.txt /app/requirements.txt

# Install any needed packages specified in requirements.txt
# Use --no-cache-dir to reduce image size
RUN pip install --no-cache-dir --upgrade -r /app/requirements.txt

# Copy the rest of the application's code into the container at /app
COPY . /app

# Command to run the application
# Uvicorn is an ASGI server, which is needed to run FastAPI
# --host 0.0.0.0 makes the server accessible from outside the container
# --port 80 is the standard HTTP port
CMD ["uvicorn", "app.zoody:app", "--host", "0.0.0.0", "--port", "80"]