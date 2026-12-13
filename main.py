from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from functools import lru_cache
from pathlib import Path
import json
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import joblib
import pandas as pd
from contextlib import asynccontextmanager
from train_model import FEATURE_COLS, is_peak_hour as peak_flag
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_model()
    yield


app = FastAPI(title="Train Delay Predictor API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, set to your Vercel URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model at startup
MODEL_PATH = "model/train_delay_model.pkl"
model = None

def load_model():
    global model
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print("Model loaded successfully.")
    else:
        model = None
        print("WARNING: No model file found. Run train_model.py first.")


class DelayRequest(BaseModel):
    scheduled_hour: int = Field(..., ge=0, le=23, description="Scheduled departure hour (0-23)")
    day_of_week: int = Field(..., ge=0, le=6, description="Day of week (0=Mon, 6=Sun)")
    distance_km: float = Field(..., gt=0, allow_inf_nan=False, description="Route distance in km")
    previous_delay_min: float = Field(..., ge=0, allow_inf_nan=False, description="Previous train's delay in minutes")


class DelayResponse(BaseModel):
    predicted_delay_min: float
    is_peak_hour: bool
    confidence_note: str


def is_peak_hour(hour: int) -> bool:
    return bool(peak_flag(hour))


def engineer_features(req: DelayRequest) -> pd.DataFrame:
    row = req.model_dump()
    row["is_peak_hour"] = peak_flag(req.scheduled_hour)
    row["is_weekend"] = int(req.day_of_week >= 5)
    return pd.DataFrame([row], columns=FEATURE_COLS)


@lru_cache(maxsize=1)
def demo_html():
    # Package the same browser model and evaluation code as the Vite interface.
    base = Path(__file__).resolve().parent
    template = (base / "demo.html").read_text(encoding="utf-8")
    module = (base / "src" / "preview.mjs").read_text(encoding="utf-8")
    forest = json.loads((base / "src" / "preview-model.json").read_text(encoding="utf-8"))
    data = json.dumps(forest, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace("/* PREVIEW_MODULE */", module).replace("/* PREVIEW_MODEL */", data)


@app.get("/", responses={200: {"content": {"text/html": {}}}})
def root(request: Request, response: Response):
    # Keep JSON for existing API clients, including clients sending */*.
    if "text/html" in request.headers.get("accept", "").lower():
        return HTMLResponse(demo_html(), headers={"Vary": "Accept"})
    response.headers["Vary"] = "Accept"
    return {"message": "Train Delay Predictor API is running."}


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.post("/predict-delay", response_model=DelayResponse)
def predict_delay(req: DelayRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Please train the model first.")

    features = engineer_features(req)
    prediction = model.predict(features)[0]
    predicted_delay = max(0.0, round(float(prediction), 1))

    peak = is_peak_hour(req.scheduled_hour)
    note = "Model estimate · uncertainty not calibrated"

    return DelayResponse(
        predicted_delay_min=predicted_delay,
        is_peak_hour=peak,
        confidence_note=note,
    )
