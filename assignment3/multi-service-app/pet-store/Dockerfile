# Use a lightweight Python image
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Copy and install dependencies
COPY pet-store/app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY pet-store/app/ .

# Create images directory if it doesn't exist
RUN mkdir -p images

# Expose the port used by the Flask app
EXPOSE 5001

# Run the application
CMD ["python", "app.py"]
