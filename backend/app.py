import os
import logging
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Initialize FastAPI
app = FastAPI(
    title="AI Sentiment Analysis API",
    description="FastAPI backend running a fine-tuned DistilBERT model for sentiment analysis.",
    version="1.0.0"
)

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Read API Key from environment
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    logger.warning("API_KEY environment variable is not set! API Key validation might be bypassable or fail.")

# Lazy-loaded model and tokenizer
tokenizer = None
model = None
MODEL_NAME = "distilbert-base-uncased-finetuned-sst-2-english"

class TextRequest(BaseModel):
    text: str

def load_model():
    """Loads tokenizer and model from Hugging Face."""
    global tokenizer, model
    try:
        logger.info(f"Loading tokenizer and model: '{MODEL_NAME}'...")
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
        logger.info("Model and tokenizer loaded successfully!")
    except Exception as e:
        logger.exception(f"Failed to load model or tokenizer: {e}")
        tokenizer = None
        model = None

@app.on_event("startup")
def on_startup():
    load_model()

@app.get("/health")
def health_check():
    """Health check endpoint to verify service and model status."""
    if tokenizer is None or model is None:
        return {"status": "unhealthy", "model_loaded": False}
    return {"status": "healthy", "model_loaded": True, "model_name": MODEL_NAME}

@app.post("/predict")
def predict(
    request: TextRequest,
    x_api_key: str = Header(...)
):
    """
    Predicts the sentiment of the input text.
    Expects API Key validation via the 'x-api-key' header.
    """
    # API Key validation
    if API_KEY and x_api_key != API_KEY:
        logger.warning("Unauthorized access attempt with invalid or missing API Key.")
        raise HTTPException(
            status_code=401,
            detail="Unauthorized: Invalid API Key"
        )

    # Check if model is loaded properly
    if tokenizer is None or model is None:
        logger.error("Predict endpoint called but model/tokenizer is not loaded.")
        raise HTTPException(
            status_code=503,
            detail="Model not loaded on the server. Please check the logs."
        )

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Input text cannot be empty."
        )

    try:
        # Tokenize and run inference
        inputs = tokenizer(
            request.text,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt"
        )
        
        with torch.no_grad():
            outputs = model(**inputs)
            # Apply softmax to logits to get probabilities
            probs = torch.softmax(outputs.logits, dim=1)
        
        # distilbert-base-uncased-finetuned-sst-2-english mapping:
        # Label 0: NEGATIVE, Label 1: POSITIVE
        negative_prob = float(probs[0][0])
        positive_prob = float(probs[0][1])

        return {
            "negative": negative_prob,
            "positive": positive_prob
        }
    except Exception as e:
        logger.exception(f"Error occurred during inference: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during sentiment analysis: {str(e)}"
        )