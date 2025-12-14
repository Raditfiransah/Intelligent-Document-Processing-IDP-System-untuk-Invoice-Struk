import torch
from transformers import DonutProcessor, VisionEncoderDecoderModel
from PIL import Image
import re
import os
from typing import IO
from .models import PredictionResponse

class DonutModel:
    def __init__(self, model_path: str):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model directory not found at {model_path}")

        self.processor = DonutProcessor.from_pretrained(model_path)
        self.model = VisionEncoderDecoderModel.from_pretrained(model_path)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)

    def process_invoice(self, image_stream: IO[bytes]) -> PredictionResponse:
        try:
            image = Image.open(image_stream).convert("RGB")
        except Exception as e:
            raise ValueError(f"Invalid image file provided. Error: {e}")

        pixel_values = self.processor(image, return_tensors="pt").pixel_values
        
        task_prompt = "<s_cord-v2>"
        decoder_input_ids = self.processor.tokenizer(task_prompt, add_special_tokens=False, return_tensors="pt").input_ids
        
        outputs = self.model.generate(
            pixel_values.to(self.device),
            decoder_input_ids=decoder_input_ids.to(self.device),
            max_length=self.model.config.decoder.max_position_embeddings,
            pad_token_id=self.processor.tokenizer.pad_token_id,
            eos_token_id=self.processor.tokenizer.eos_token_id,
            use_cache=True,
            bad_words_ids=[[self.processor.tokenizer.unk_token_id]],
            return_dict_in_generate=True,
        )

        sequence = self.processor.batch_decode(outputs.sequences)[0]
        sequence = sequence.replace(self.processor.tokenizer.eos_token, "").replace(self.processor.tokenizer.pad_token, "")
        content = re.sub(r"<.*?>", "", sequence, count=1).strip()
        
        # The Donut model returns a JSON-like structure.
        # We parse it and then create a Pydantic model for a clean, validated output.
        raw_json = self.processor.token2json(content)
        
        # The model sometimes nests items under a 'line_items' key.
        # We handle that by looking for it and renaming.
        if 'line_items' in raw_json:
            raw_json['items'] = raw_json.pop('line_items')
            
        return PredictionResponse.parse_obj(raw_json)
