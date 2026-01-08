import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.units import inch
import base64
from PIL import Image as PILImage

class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(
            name='Heading1',
            fontName='Helvetica-Bold',
            fontSize=16,
            spaceAfter=12
        ))
        self.styles.add(ParagraphStyle(
            name='Normal',
            fontName='Helvetica',
            fontSize=10,
            spaceAfter=6
        ))
        
    def _create_header(self, doc, title):
        elements = []
        # Add ByteForce logo or title
        elements.append(Paragraph(f"ByteForce: {title}", self.styles['Heading1']))
        elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", self.styles['Normal']))
        elements.append(Spacer(1, 0.25*inch))
        return elements
        
    def _create_disease_section(self, prediction_result):
        elements = []
        elements.append(Paragraph("Disease Detection Results", self.styles['Heading1']))
        
        # Create disease details table
        data = [
            ["Disease Name", prediction_result.get("disease_name", "N/A")],
            ["Confidence", f"{prediction_result.get('confidence', 0):.2f}%"],
            ["Crop Type", prediction_result.get("crop_type", "N/A")]
        ]
        
        t = Table(data, colWidths=[2*inch, 3*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('PADDING', (0, 0), (-1, -1), 6)
        ]))
        
        elements.append(t)
        elements.append(Spacer(1, 0.25*inch))
        return elements
        
    def _create_treatment_section(self, treatments):
        elements = []
        elements.append(Paragraph("Recommended Treatments", self.styles['Heading1']))
        
        if not treatments:
            elements.append(Paragraph("No specific treatments recommended.", self.styles['Normal']))
            return elements
            
        # Create treatments table
        data = [["Treatment", "Application", "Timing"]]
        for treatment in treatments:
            data.append([
                treatment.get("name", "N/A"),
                treatment.get("application", "N/A"),
                treatment.get("timing", "N/A")
            ])
            
        t = Table(data, colWidths=[2*inch, 2*inch, 2*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('PADDING', (0, 0), (-1, -1), 6)
        ]))
        
        elements.append(t)
        elements.append(Spacer(1, 0.25*inch))
        return elements
        
    def _add_image(self, elements, image_data):
        if not image_data:
            return
            
        try:
            # Decode base64 image if provided in that format
            if isinstance(image_data, str) and image_data.startswith('data:image'):
                base64_data = image_data.split(',')[1]
                image_data = base64.b64decode(base64_data)
                
            img_stream = io.BytesIO(image_data)
            img = PILImage.open(img_stream)
            
            # Resize image to fit page
            img_width, img_height = img.size
            aspect = img_height / float(img_width)
            max_width = 6 * inch
            width = min(max_width, img_width)
            height = width * aspect
            
            # Convert to reportlab image
            img_stream = io.BytesIO()
            img.save(img_stream, format='PNG')
            img_stream.seek(0)
            
            elements.append(Paragraph("Analyzed Image", self.styles['Heading1']))
            elements.append(Image(img_stream, width=width, height=height))
            elements.append(Spacer(1, 0.25*inch))
        except Exception as e:
            elements.append(Paragraph(f"Error processing image: {str(e)}", self.styles['Normal']))
            
    def generate_report(self, prediction_result, treatments=None, image_data=None):
        """
        Generate a PDF report with prediction results and treatment recommendations
        
        Args:
            prediction_result (dict): Disease prediction results
            treatments (list, optional): List of recommended treatments
            image_data (bytes, optional): Image data of the analyzed crop
            
        Returns:
            bytes: PDF file as bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        elements = []
        
        # Add header section
        elements.extend(self._create_header(doc, "Crop Disease Analysis Report"))
        
        # Add the analyzed image if available
        self._add_image(elements, image_data)
        
        # Add disease prediction section
        elements.extend(self._create_disease_section(prediction_result))
        
        # Add treatment recommendations section
        elements.extend(self._create_treatment_section(treatments))
        
        # Add footer with disclaimer
        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph("Disclaimer: This report is generated by an AI-based system and should be used as a reference only. Please consult with an agricultural expert for confirmation.", self.styles['Normal']))
        
        # Build the PDF
        doc.build(elements)
        
        # Get the PDF content
        pdf_content = buffer.getvalue()
        buffer.close()
        
        return pdf_content