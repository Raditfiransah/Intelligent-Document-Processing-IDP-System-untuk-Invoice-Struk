import io
import re
import torch
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException
from PIL import Image
from transformers import DonutProcessor, VisionEncoderDecoderModel

# --- Global Variables for Model Caching ---
model = None
processor = None
device = "cuda" if torch.cuda.is_available() else "cpu"

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager to load the model at startup and clean up on shutdown.
    This prevents reloading the model for every request.
    """
    global model, processor
    model_id = "mychen76/invoice-and-receipts_donut_v1"
    
    print(f"INFO: Loading model '{model_id}' on {device}...")
    try:
        processor = DonutProcessor.from_pretrained(model_id)
        model = VisionEncoderDecoderModel.from_pretrained(model_id).to(device)
        model.eval() # Set to evaluation mode for inference
        print("INFO: Model loaded successfully.")
    except Exception as e:
        print(f"ERROR: Failed to load model. {e}")
        raise e
    
    yield
    
    # Cleanup (optional)
    print("INFO: Shutting down ML service.")
    model = None
    processor = None

app = FastAPI(title="Donut OCR Service", lifespan=lifespan)

@app.get("/health")
def health_check():
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not loaded yet.")
    return {"status": "healthy", "device": device}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Accepts an image file, processes it with Donut, and returns structured invoice data.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image (jpeg, png, etc.)")

    try:
        # 1. Read and Preprocess Image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")

        # 2. Prepare Inputs for Donut
        # <s_cord-v2> is the standard task start token for CORD-like datasets (receipts/invoices)
        task_prompt = "<s_cord-v2>"
        decoder_input_ids = processor.tokenizer(task_prompt, add_special_tokens=False, return_tensors="pt").input_ids.to(device)
        pixel_values = processor(image, return_tensors="pt").pixel_values.to(device)

        # 3. Generate Output
        with torch.no_grad():
            outputs = model.generate(
                pixel_values,
                decoder_input_ids=decoder_input_ids,
                max_length=768,
                early_stopping=True,
                pad_token_id=processor.tokenizer.pad_token_id,
                eos_token_id=processor.tokenizer.eos_token_id,
                use_cache=True,
                num_beams=1,
                bad_words_ids=[[processor.tokenizer.unk_token_id]],
                return_dict_in_generate=True,
            )

        # 4. Decode and Parse
        sequence = processor.batch_decode(outputs.sequences)[0]
        sequence = sequence.replace(processor.tokenizer.eos_token, "").replace(processor.tokenizer.pad_token, "")
        # Remove the task prompt to ensure clean JSON parsing
        sequence = sequence.replace(task_prompt, "")
        
        # DonutProcessor has a built-in method to convert the token sequence to JSON
        raw_json = processor.token2json(sequence)

        # 5. Normalize Data Structure
        # The raw_json keys depend on the training data (CORD). We map them to your requirements.
        response = {
            "invoice_number": raw_json.get("receipt_id", raw_json.get("invoice_id", None)),
            "vendor": extract_vendor(raw_json),
            "date": raw_json.get("date", None),
            "total": raw_json.get("total_price", raw_json.get("total", None)),
            "items": raw_json.get("menu", raw_json.get("items", [])),
            "raw_extraction": raw_json  # Included for debugging
        }

        return response

    except Exception as e:
        print(f"Inference Error: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

def extract_vendor(data):
    # Helper to find vendor name which might be nested in 'store_info'
    if "store_info" in data and isinstance(data["store_info"], dict):
        return data["store_info"].get("name")
    if "store_name" in data:
        return data["store_name"]
    return data.get("vendor", None)