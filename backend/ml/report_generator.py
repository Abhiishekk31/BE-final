import io
import base64
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.units import inch

def generate_patient_report(patient_data: dict, prediction_results: dict):
    """
    Generates a clinical PDF report for the patient assessment.
    
    Args:
        patient_data: Dict of input features (Age, BMI, etc.)
        prediction_results: Dict with risk_score, risk_label, shap_image (base64)
        
    Returns:
        BytesIO buffer containing the PDF data.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor("#ef4444"), # red-500
        spaceAfter=20,
        alignment=1 # Center
    )
    
    section_style = ParagraphStyle(
        'SectionStyle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor("#334155"), # slate-700
        spaceBefore=15,
        spaceAfter=10,
        borderPadding=5,
        thickness=1,
        borderWidth=0,
        borderStyle=None
    )
    
    normal_style = styles['Normal']
    
    elements = []
    
    # 1. Header
    elements.append(Paragraph("Clinical Decision Support System", title_style))
    elements.append(Paragraph("Heart Attack Risk Assessment Report (Indian Demographic)", styles['Heading3']))
    elements.append(Spacer(1, 0.2 * inch))
    
    # 2. Results Summary
    elements.append(Paragraph("Assessment Results", section_style))
    risk_score = prediction_results.get("risk_score", 0)
    risk_label = prediction_results.get("risk_label", "Unknown")
    
    risk_color = "#ef4444" if "High" in risk_label else "#f59e0b" if "Moderate" in risk_label else "#10b981"
    
    summary_data = [
        ["Risk Score", f"{risk_score}%"],
        ["Risk Category", risk_label]
    ]
    
    summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f8fafc")),
        ('TEXTCOLOR', (1,1), (1,1), colors.HexColor(risk_color)),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3 * inch))
    
    # 3. Patient Vitals
    elements.append(Paragraph("Patient Clinical Profile", section_style))
    vitals_data = [[k, v] for k, v in patient_data.items()]
    # Split into two columns for better layout
    mid = (len(vitals_data) + 1) // 2
    col1 = vitals_data[:mid]
    col2 = vitals_data[mid:]
    
    # Pad col2 if needed
    if len(col2) < len(col1):
        col2.append(["", ""])
        
    combined_vitals = []
    for i in range(len(col1)):
        combined_vitals.append([col1[i][0], col1[i][1], "|", col2[i][0], col2[i][1]])
        
    vitals_table = Table(combined_vitals, colWidths=[1.2*inch, 0.8*inch, 0.2*inch, 1.2*inch, 0.8*inch])
    vitals_table.setStyle(TableStyle([
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('TEXTCOLOR', (2,0), (2,-1), colors.lightgrey),
        ('ALIGN', (1,0), (1,-1), 'RIGHT'),
        ('ALIGN', (4,0), (4,-1), 'RIGHT'),
    ]))
    elements.append(vitals_table)
    elements.append(Spacer(1, 0.3 * inch))
    
    # 4. SHAP Analysis Visualization
    if "shap_image" in prediction_results:
        elements.append(Paragraph("Diagnostic Reasoning (SHAP Analysis)", section_style))
        elements.append(Paragraph("The chart below shows how each clinical factor influenced the risk score. Red bars increase risk, while blue bars decrease it.", normal_style))
        elements.append(Spacer(1, 0.1 * inch))
        
        # Decode base64 image
        img_data = base64.b64decode(prediction_results["shap_image"])
        img_buffer = io.BytesIO(img_data)
        
        # ReportLab Image
        img = Image(img_buffer)
        # Scale image to fit width
        aspect = img.imageHeight / img.imageWidth
        img.drawWidth = 5 * inch
        img.drawHeight = 5 * inch * aspect
        
        elements.append(img)
        elements.append(Spacer(1, 0.3 * inch))
    
    # 5. Top Contributing Factors
    if "feature_importances" in prediction_results:
        elements.append(Paragraph("Top Risk Drivers", section_style))
        fi = prediction_results["feature_importances"]
        sorted_fi = sorted(fi.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
        
        fi_list = []
        for feat, val in sorted_fi:
            impact = "Increases Risk" if val > 0 else "Decreases Risk"
            fi_list.append([feat, f"{val:+.3f}", impact])
            
        fi_table = Table(fi_list, colWidths=[2*inch, 1*inch, 2*inch])
        fi_table.setStyle(TableStyle([
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('GRID', (0,0), (-1,-1), 0.25, colors.lightgrey),
            ('BACKGROUND', (0,0), (-1,0), colors.whitesmoke),
        ]))
        elements.append(fi_table)

    # 6. Disclaimer
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph("-" * 100, normal_style))
    disclaimer = (
        "<b>Disclaimer:</b> This report is generated by an Artificial Intelligence system for Clinical Decision Support. "
        "It is NOT a definitive diagnosis. Measurements and risk levels are based on synthetic models trained on Indian demographic data. "
        "Citations are referenced from ICMR and CSI guidelines. Always consult a qualified cardiologist before making medical decisions."
    )
    elements.append(Paragraph(disclaimer, ParagraphStyle('Disclaimer', parent=normal_style, fontSize=8, textColor=colors.grey)))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer
