import os
from huggingface_hub import snapshot_download
import logging

# --- Configuration ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_ID = "mychen76/invoice-and-receipts_donut_v1"
# The target directory inside the Docker image will be /app/models/<model_name>
# We construct the path to be relative to the script's location.
TARGET_DIR = os.path.join(os.path.dirname(__file__), "models", MODEL_ID)

def download_model():
    """
    Downloads a model from the Hugging Face Hub to a specified local directory.
    """
    if os.path.exists(TARGET_DIR):
        logger.info(f"Model directory '{TARGET_DIR}' already exists. Skipping download.")
        return

    logger.info(f"Downloading model '{MODEL_ID}' to '{TARGET_DIR}'...")
    try:
        snapshot_download(
            repo_id=MODEL_ID,
            local_dir=TARGET_DIR,
            local_dir_use_symlinks=False, # Use False to copy files directly
            # You can add specific file patterns here if needed, e.g., allow_patterns=["*.json", "*.safetensors"]
        )
        logger.info("Model downloaded successfully.")
    except Exception as e:
        logger.error(f"Failed to download model. Error: {e}")
        # Exit with a non-zero status code to fail the Docker build if download fails
        exit(1)

if __name__ == "__main__":
    download_model()
