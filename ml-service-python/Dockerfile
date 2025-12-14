# Use a specific version of the Python slim base image for reproducibility
FROM python:3.9.18-slim

# Set the working directory in the container
WORKDIR /app

# Upgrade pip to the latest version to ensure compatibility with modern packages
RUN pip install --no-cache-dir --upgrade pip

# Copy the requirements file first to leverage Docker caching
# This layer is only invalidated if the requirements file changes
COPY requirements.txt .

# Install Python dependencies
# Using --no-cache-dir to reduce image size
RUN pip install --no-cache-dir -r requirements.txt

# Copy the model download script and run it
# This allows for caching of the downloaded model if the script doesn't change
COPY download_model.py .
RUN python download_model.py

# Copy the application code into the container
COPY ./app /app/app

# Expose the port the application runs on
EXPOSE 8000

# Define the command to run the application
# Use a list format for the CMD instruction for clarity and to avoid shell processing
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
