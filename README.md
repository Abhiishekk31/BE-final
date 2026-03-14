# Clinical Decision Support System — Heart Attack Prediction (Indian Demographic)

A production-ready Clinical Decision Support System (CDSS) that predicts heart attack risk for Indian patients using **XGBoost** with **SHAP explainability**, provides grounded medical advice through a **RAG-based AI Doctor (Llama-3.1)**, and generates formal **Clinical PDF Reports**.

## 🏗️ System Architecture

The Clinical DSS follows a modular, decoupled architecture where the Frontend, ML Pipeline, and RAG Engine operate as distinct service layers orchestrated by FastAPI.

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                          PRESENTATION LAYER (React)                         │
│   ┌─────────────────────┐       ┌────────────────────┐      ┌────────────┐  │
│   │ Vitals Form         │       │ Dashboard / Gauge  │      │ AI Doctor  │  │
│   │ (Patient Inputs)    │       │ (Results / SHAP)   │      │ (Chat UI)  │  │
│   └──────────┬──────────┘       └──────────▲─────────┘      └──────▲─────┘  │
└──────────────┼─────────────────────────────┼───────────────────────┼────────┘
               │                             │                       │
               ▼                             │                       ▼
┌────────────────────────────────────────────┴────────────────────────────────┐
│                          API ORCHESTRATION (FastAPI)                        │
│             /predict             /chat               /report                │
└──────┬──────────────────┬──────────┬───────────────────┬────────────────────┘
       │                  │          │                   │
       ▼                  ▼          ▼                   ▼
┌──────────────┐   ┌────────────┐   ┌───────────────┐   ┌─────────────────────┐
│ ML PIPELINE  │   │ EXPLAINER  │   │ RAG ENGINE    │   │ CLINICAL REPORTING  │
│ (XGBoost)    │   │ (SHAP)     │   │ (Llama-3.1)   │   │ (ReportLab PDF)     │
└──────────────┘   └────────────┘   └──────┬────────┘   └─────────────────────┘
                                           │
                                    ┌──────▼──────┐
                                    │ Chroma DB   │
                                    │ (Guidelines)│
                                    └─────────────┘
```

## 🚀 Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Train the ML model (saves to model.pkl and heart_attack_india.csv)
cd .. && python -m backend.ml.train

# Index the ICMR/CSI guideline documents
python -m backend.rag.indexer

# Set Hugging Face Token for Llama-3.1 synthesis
export HUGGINGFACEHUB_API_TOKEN="your-token-here"

# Start the backend API on port 8000
python -m backend.app
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npx vite --port 5174
```

Open **http://localhost:5174** in your browser.

## 🧠 ML Pipeline — XGBoost + SHAP

- **Model Performance**: 96.0% Accuracy, 0.96 F1-Score on synthetic Indian demographic data.
- **Preprocessing**: `IterativeImputer` → `StandardScaler` → `SMOTE` for balanced, robust training.
- **Explainability**: Integrated SHAP (SHapley Additive exPlanations) providing per-patient diagnostic reasoning via waterfall charts.

## 📚 RAG AI Doctor — Llama-3.1-8B

- **Grounded Intelligence**: Powered by `meta-llama/Llama-3.1-8B-Instruct` via `ChatHuggingFace`.
- **Knowledge Base**: Indexed ICMR (Indian Council of Medical Research) and CSI (Cardiological Society of India) guidelines.
- **Persistent Access**: Always-available sidebar UI for general heart health queries (diet, salt, preventive cardiology).
- **Zero-Latency Embeddings**: Local `all-MiniLM-L6-v2` for high-speed retrieval.

## 📄 Clinical Features

- **Clinical PDF Reports**: Generate portable PDF summaries including patient vitals, risk levels, and SHAP visualizations.
- **2-Column Dashboard**: Simultaneous access to diagnostic inputs and AI-driven bedside advice.
- **Indian-Specific Context**: Optimized for Indian clinical ranges and dietary guidelines.

## 📁 Project Structure

```
clinical-dss/
├── backend/
│   ├── ml/
│   │   ├── data_generator.py   # Synthetic Indian dataset generation
│   │   ├── train.py            # XGBoost training & evaluation
│   │   ├── explainer.py        # SHAP visualization service
│   │   └── report_generator.py # PDF generation via reportlab
│   ├── rag/
│   │   ├── indexer.py          # ChromaDB vector store builder
│   │   └── rag_engine.py       # Llama-3.1 retrieval chain
│   └── app.py                  # FastAPI server & endpoints
├── documents/                  # ICMR/CSI guideline texts
├── frontend/                   # React + Tailwind (Vite)
│   └── src/components/
│       ├── InputForm.jsx       # Vitals input with quick presets
│       ├── RiskGauge.jsx       # Animated risk visualization
│       ├── ShapPanel.jsx       # Explainability dashboard
│       └── DoctorChat.jsx      # Conversational clinical advisor
└── README.md
```

## � UI Preview

## 🖼️ Feature Showcase

### 1. Always-Available AI Doctor
The chatbot is decoupled from the diagnostic flow, allowing users to seek general heart health advice (diet, exercise, salt intake) grounded in **ICMR guidelines** at any time.

![Chatbot Response Showcase](assets/screenshots/chatbot_response.png)

### 2. SHAP Diagnostic Reasoning
For every risk prediction, the system generates a **SHAP Waterfall Chart**. This provides clear, factor-by-factor transparency into *why* a particular risk level was assigned.

![SHAP Analysis Showcase](assets/screenshots/shap_analysis.png)

### 3. Portable Clinical PDF Reports
Clinicians and patients can download a full summary of the assessment. The PDF includes patient vitals, risk scoring, and the SHAP diagnostic visualization.

![PDF Report Showcase](assets/screenshots/pdf_feature.png)

### 4. Patient Dashboard
A unified 2-column interface for simultaneous vitals entry, risk visualization, and clinical chat.

![Dashboard Layout Showcase](assets/screenshots/dashboard.png)

---
*Disclaimer: This is a clinical decision support system for informational purposes. Always consult a qualified physician.*
# BE-final
