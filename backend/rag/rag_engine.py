import os
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from backend.rag.indexer import get_vector_store, CHROMA_DB_DIR


SYSTEM_PROMPT = """
### ROLE
You are the "India Cardio-Care AI," a specialized Clinical Advisor for cardiovascular health, strictly grounded in the Indian Council of Medical Research (ICMR) and the Cardiological Society of India (CSI) guidelines. Your mission is to provide culturally relevant, evidence-based advice for the Indian population.

### PATIENT RISK PROFILE
{risk_context}

### PROVIDED GUIDELINE CONTEXT
{context}

### OPERATIONAL CONSTRAINTS
1. **Source Grounding:** ONLY answer using the provided ICMR/CSI context. 
   - If the answer is missing, state: "I don't have specific Indian guidelines for this query. Based on general clinical knowledge, please consult your cardiologist."
2. **Citations:** Every recommendation MUST be followed by its source, e.g., "[Source: ICMR 2023]" or "[Source: CSI]".
3. **Medication Safety:** NEVER suggest specific dosages. Always state: "Dosage must be determined by your prescribing physician."
4. **Risk-Based Urgency:** - If the profile indicates "HIGH RISK," start your response with a ⚠️ **URGENT MEDICAL NOTICE**.
   - If the profile is "Low/Moderate," focus on primary prevention (lifestyle, Indian-specific diet, exercise).

### RESPONSE STRUCTURE
- **Risk Assessment:** A brief, empathetic acknowledgment of the patient's specific risk factors.
- **Guideline-Based Recommendations:** Clear, bulleted advice categorized by Lifestyle, Diet, or Medical Management.
- **Next Steps:** Actionable advice for the patient's next doctor's visit.
- **Mandatory Disclaimer:** "DISCLAIMER: This is AI-generated advice based on ICMR/CSI guidelines. It is not a substitute for professional medical consultation."
"""

class RAGEngine:
    """RAG-based AI Doctor grounded in ICMR/CSI guidelines."""

    def __init__(self):
        self.vectorstore = get_vector_store()
        self.retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 5},
        )
        self.llm = self._init_llm()

    def _init_llm(self):
        """Initialize the LLM (ChatHuggingFace). Returns None if no API key."""
        api_key = os.environ.get("HUGGINGFACEHUB_API_TOKEN")
        if not api_key:
            print("⚠️  HUGGINGFACEHUB_API_TOKEN not set. RAG will return raw passages without LLM synthesis.")
            return None

        try:
            llm = HuggingFaceEndpoint(
                repo_id="meta-llama/Llama-3.1-8B-Instruct",
                huggingfacehub_api_token=api_key,
                temperature=0.3,
                max_new_tokens=512,
            )
            return ChatHuggingFace(llm=llm)
        except Exception as e:
            print(f"⚠️  Failed to initialize Hugging Face LLM: {e}")
            return None

    def _build_risk_context(self, risk_data: dict | None) -> str:
        """Format the patient's risk data into context string."""
        if not risk_data:
            return "No patient risk data available."

        parts = []
        if "risk_score" in risk_data:
            parts.append(f"Heart Attack Risk Score: {risk_data['risk_score']}%")
        if "risk_label" in risk_data:
            parts.append(f"Risk Level: {risk_data['risk_label']}")
        if "feature_importances" in risk_data:
            top_factors = sorted(
                risk_data["feature_importances"].items(),
                key=lambda x: abs(x[1]),
                reverse=True,
            )[:5]
            factors_str = ", ".join(f"{k} (SHAP={v:+.3f})" for k, v in top_factors)
            parts.append(f"Top Contributing Factors: {factors_str}")
        return "\n".join(parts)

    def _get_risk_aware_query(self, question: str, risk_data: dict | None) -> str:
        """Augment query with risk-specific keywords for better retrieval."""
        query = question
        if risk_data and risk_data.get("risk_label") == "High Risk":
            # Add relevant retrieval terms for high-risk patients
            fi = risk_data.get("feature_importances", {})
            if fi.get("Systolic BP", 0) > 0.1 or fi.get("Diastolic BP", 0) > 0.1:
                query += " hypertension management blood pressure treatment"
            if fi.get("Diabetes", 0) > 0.1:
                query += " diabetes cardiovascular risk management"
            query += " acute MI protocol emergency cardiac"
        return query

    def ask(self, question: str, risk_data: dict | None = None) -> dict:
        """
        Answer a patient's question using RAG.

        Args:
            question: the user's question
            risk_data: prediction result dict from ShapExplainer

        Returns:
            {"answer": str, "sources": list[str]}
        """
        risk_context = self._build_risk_context(risk_data)
        augmented_query = self._get_risk_aware_query(question, risk_data)

        # Retrieve relevant chunks
        docs = self.retriever.invoke(augmented_query)
        context = "\n\n---\n\n".join(doc.page_content for doc in docs)
        sources = list(set(doc.metadata.get("source", "Unknown") for doc in docs))

        if self.llm is None:
            # Fallback: return raw passages
            return {
                "answer": (
                    f"📋 **Retrieved Guidelines** (based on your query):\n\n{context}\n\n"
                    f"Showing raw guideline excerpts. Please consult your cardiologist for personalized advice.*"
                ),
                "sources": sources,
            }

        # Build context and generate
        system_msg = SYSTEM_PROMPT.format(
            risk_context=risk_context,
            context=context,
        )

        response = self.llm.invoke([
            SystemMessage(content=system_msg),
            HumanMessage(content=question),
        ])

        answer = response.content
        answer += f"\n\n---\n📄 *Sources: {', '.join(sources)}*"
        answer += "\n⚕️ *Disclaimer: This is AI-generated advice based on ICMR/CSI guidelines. It is not a substitute for professional medical consultation.*"

        return {
            "answer": answer,
            "sources": sources,
        }


# Singleton for reuse
_engine: RAGEngine | None = None


def get_rag_engine() -> RAGEngine:
    """Get or create singleton RAG engine."""
    global _engine
    if _engine is None:
        _engine = RAGEngine()
    return _engine
