from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import pagesizes
from reportlab.lib.units import inch
import os

def generate_pdf_report(data, filename="brand_visibility_report.pdf"):

    doc = SimpleDocTemplate(filename, pagesize=pagesizes.A4)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph("Jio Hotstar AdVision Analytics Report", styles['Title']))
    elements.append(Spacer(1, 0.5 * inch))

    table_data = [["Brand", "Start Time", "End Time", "Duration", "Placement"]]

    for row in data:
        table_data.append(list(row))

    table = Table(table_data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('GRID', (0,0), (-1,-1), 1, colors.black)
    ]))

    elements.append(table)
    doc.build(elements)

    return filename
