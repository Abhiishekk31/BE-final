"""
FastAPI Application — Clinical Decision Support System
=======================================================
Exposes /predict, /chat, and /health endpoints.
"""

import os
import sys
import traceback
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

# Ensure project root is on path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from backend.ml.explainer import ShapExplainer
from backend.rag.rag_engine import get_rag_engine

# --- Pydantic Models ---

class PatientInput(BaseModel):
    age: float = Field(..., ge=18, le=100, description="Patient age in years")
    gender: int = Field(..., ge=0, le=1, description="0=Female, 1=Male")
    bmi: float = Field(..., ge=10, le=60, description="Body Mass Index")
    smoking: int = Field(..., ge=0, le=1, description="0=No, 1=Yes")
    alcohol: int = Field(..., ge=0, le=1, description="0=No, 1=Yes")
    physical_activity: int = Field(..., ge=0, le=2, description="0=Low, 1=Medium, 2=High")
    systolic_bp: float = Field(..., ge=70, le=250, description="Systolic blood pressure (mmHg)")
    diastolic_bp: float = Field(..., ge=40, le=160, description="Diastolic blood pressure (mmHg)")
    cholesterol: float = Field(..., ge=80, le=400, description="Total cholesterol (mg/dL)")
    diabetes: int = Field(..., ge=0, le=1, description="0=No, 1=Yes")


class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, description="User message")
    risk_data: dict | None = Field(None, description="Risk prediction context from /predict")


class ReportRequest(BaseModel):
    patient_data: dict = Field(..., description="Original inputs from patient")
    prediction_results: dict = Field(..., description="Results from /predict")


class PredictionResponse(BaseModel):
    risk_score: float
    risk_label: str
    shap_image: str
    feature_importances: dict


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]


# --- App lifecycle ---

explainer: ShapExplainer | None = None
rag_engine = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load models on startup."""
    global explainer, rag_engine
    print("🚀 Loading ML model and SHAP explainer...")
    try:
        explainer = ShapExplainer()
        print("✅ ML model loaded")
    except Exception as e:
        print(f"⚠️  ML model failed to load: {e}")
        print("   Run 'python -m backend.ml.train' first to train the model.")

    print("🚀 Loading RAG engine...")
    try:
        rag_engine = get_rag_engine()
        print("✅ RAG engine loaded")
    except Exception as e:
        print(f"⚠️  RAG engine failed to load: {e}")
        print("   Run 'python -m backend.rag.indexer' first to build the vector store.")

    yield
    print("👋 Shutting down Clinical DSS")


# --- FastAPI App ---

app = FastAPI(
    title="Clinical Decision Support System",
    description="Heart Attack Risk Prediction for Indian Demographics with SHAP Explainability and RAG-based AI Doctor",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "ml_model_loaded": explainer is not None,
        "rag_engine_loaded": rag_engine is not None,
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict(patient: PatientInput):
    """Predict heart attack risk with SHAP explanation."""
    if explainer is None:
        raise HTTPException(
            status_code=503,
            detail="ML model not loaded. Run 'python -m backend.ml.train' to train the model first.",
        )

    try:
        input_dict = patient.model_dump()
        result = explainer.explain(input_dict)
        return PredictionResponse(**result)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/chat", response_model=ChatResponse)
async def chat(msg: ChatMessage):
    """AI Doctor chat grounded in ICMR/CSI guidelines."""
    if rag_engine is None:
        raise HTTPException(
            status_code=503,
            detail="RAG engine not loaded. Run 'python -m backend.rag.indexer' to build the vector store first.",
        )

    try:
        result = rag_engine.ask(msg.message, msg.risk_data)
        return ChatResponse(**result)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@app.post("/report")
async def get_report(req: ReportRequest):
    """Generate and return a clinical PDF report."""
    try:
        from backend.ml.report_generator import generate_patient_report
        pdf_buffer = generate_patient_report(req.patient_data, req.prediction_results)
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=clinical_report.pdf"}
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)
