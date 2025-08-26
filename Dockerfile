# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Install system dependencies required for building some Python packages
# This includes gcc and build-essential for compilation, and python3-dev for Python headers.
# libssl-dev and libffi-dev are common for networking and cryptography related Python packages.
RUN apt-get update && apt-get install -y \
    gcc \
    build-essential \
    python3-dev \
    libssl-dev \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory in the container
WORKDIR /app

# Upgrade pip and setuptools globally to ensure the latest versions are used.
# This can sometimes resolve unexpected installation issues.
RUN pip install --upgrade pip setuptools

# Copy the requirements file into the container at /app
COPY ./requirements.txt /app/requirements.txt

# Install any needed packages specified in requirements.txt
# By removing --no-binary :all:, pip can now use pre-compiled wheels if available,
# which should bypass the libwapiti compilation error.
# Use --no-cache-dir to reduce image size.
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy the rest of the application's code into the container at /app
COPY . /app

# Command to run the application
# Uvicorn is an ASGI server, which is needed to run FastAPI
# --host 0.0.0.0 makes the server accessible from outside the container
# --port 80 is the standard HTTP port
CMD ["uvicorn", "app.zoody:app", "--host", "0.0.0.0", "--port", "80"]
