# Use a lightweight Python image as base
FROM python:3.9-slim-buster AS build

# Set the working directory
WORKDIR /app

# Copy only the necessary files
COPY requirements.txt .

# Install python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY . .

# Create a non-root user and switch to that user
RUN useradd -ms /bin/bash appuser
USER appuser

# Expose port
EXPOSE 5000

