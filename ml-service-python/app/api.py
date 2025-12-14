from fastapi import FastAPI, UploadFile, File, HTTPException
from contextlib import asynccontextmanager
import logging
from .models import PredictionResponse
from .processing import DonutModel

# --- Globals ---
# This dictionary will hold our model instance.
ml_models = {}
MODEL_PATH = "./models/mychen76/invoice-and-receipts_donut_v1"

# --- Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Lifespan Management (Model Loading) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Context manager to load the ML model at startup and clean up at shutdown.
    """
    logger.info("Application startup: Loading Donut model...")
    try:
        # The model is loaded and placed into the global dictionary.
        ml_models["donut_model"] = DonutModel(model_path=MODEL_PATH)
        logger.info("Donut model loaded successfully. Service is ready.")
    except Exception as e:
        logger.error(f"FATAL: Failed to load model: {e}")
        # Store the exception to report it in the health check
        ml_models["donut_model_error"] = e
    
    yield
    
    # Clean up the ML models and release the resources
    logger.info("Application shutdown: Clearing ML models...")
    ml_models.clear()

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Invoice OCR Microservice",
    description="Serves a Donut model for document understanding.",
    lifespan=lifespan
)

# --- Endpoints ---
@app.get("/health", tags=["Health Check"])
def health_check():
    """
    Checks if the ML model is loaded and the service is ready to accept requests.
    Returns HTTP 200 if ready, and HTTP 503 if the model is not loaded yet.
    """
    if "donut_model" in ml_models and ml_models["donut_model"] is not None:
        return {"status": "healthy", "message": "Model is loaded and ready."}
    
    error_info = ml_models.get("donut_model_error")
    detail = f"Model is not ready. Error during loading: {error_info}" if error_info else "Model is not loaded yet."
    raise HTTPException(status_code=503, detail=detail)

@app.post("/predict", response_model=PredictionResponse, tags=["Machine Learning"])
async def predict(file: UploadFile = File(...)):
    """
    Accepts an invoice image, processes it, and returns structured data.
    """
    if "donut_model" not in ml_models or ml_models["donut_model"] is None:
        raise HTTPException(status_code=503, detail="Model is not available or failed to load.")

    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload an image.")

    try:
        logger.info(f"Received file: {file.filename}")
        # The file stream is passed directly to the processing function
        extracted_data = ml_models["donut_model"].process_invoice(file.file)
        return extracted_data
    except ValueError as e:
        # This catches invalid image format errors from the processing function
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"An unexpected error occurred during prediction: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An internal server error occurred.")
