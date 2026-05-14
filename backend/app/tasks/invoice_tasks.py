"""
PitchPilot AI — Background Tasks for Invoices
"""

import os
import json
import uuid
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
from sqlalchemy.orm import Session

from app.tasks.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.invoice import Invoice
from app.models.user import User

@celery_app.task(name="app.tasks.invoice_tasks.generate_invoice_pdf")
def generate_invoice_pdf(invoice_id: str):
    """
    Background task to generate a high-end PDF for an invoice.
    """
    db = SessionLocal()
    try:
        # 1. Fetch Data
        invoice = db.query(Invoice).filter(Invoice.id == uuid.UUID(invoice_id)).first()
        if not invoice:
            print(f"Invoice {invoice_id} not found.")
            return
        
        user = db.query(User).filter(User.id == invoice.user_id).first()
        
        # 2. Prep Directory
        output_dir = "static/invoices"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        file_name = f"{invoice.invoice_number}_{invoice_id[:8]}.pdf"
        file_path = f"{output_dir}/{file_name}"
        
        # 3. Build PDF (Venture Premium Layout)
        c = canvas.Canvas(file_path, pagesize=A4)
        width, height = A4
        
        # Background Accent (Subtle top bar)
        c.setFillColor(colors.HexColor("#6366f1")) # Indigo
        c.rect(0, height - 10, width, 10, fill=1, stroke=0)
        
        # Brand Header
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 32)
        c.drawString(1 * inch, height - 1 * inch, "PitchPilot")
        c.setFont("Helvetica-Bold", 32)
        c.setFillColor(colors.HexColor("#6366f1"))
        c.drawString(1 * inch + 135, height - 1 * inch, "AI")
        
        # Invoice Info (Right Aligned)
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 12)
        c.drawRightString(width - 1 * inch, height - 0.7 * inch, "INVOICE")
        c.setFont("Helvetica", 10)
        c.drawRightString(width - 1 * inch, height - 0.9 * inch, f"Number: {invoice.invoice_number}")
        c.drawRightString(width - 1 * inch, height - 1.1 * inch, f"Date: {invoice.created_at.strftime('%d %b %Y')}")
        
        # Bill From / Bill To
        c.setFont("Helvetica-Bold", 10)
        c.drawString(1 * inch, height - 2 * inch, "FROM")
        c.drawString(width/2 + 0.5 * inch, height - 2 * inch, "BILL TO")
        
        c.setFont("Helvetica", 10)
        c.drawString(1 * inch, height - 2.2 * inch, user.full_name)
        c.drawString(1 * inch, height - 2.4 * inch, user.company_name or "Independent Consultant")
        c.drawString(1 * inch, height - 2.6 * inch, user.email)
        
        c.drawString(width/2 + 0.5 * inch, height - 2.2 * inch, invoice.client_name)
        c.drawString(width/2 + 0.5 * inch, height - 2.4 * inch, invoice.client_email or "")
        
        # Table Header
        table_top = height - 3.5 * inch
        c.setFillColor(colors.HexColor("#f8fafc"))
        c.rect(1 * inch, table_top - 20, width - 2 * inch, 25, fill=1, stroke=0)
        
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(1.1 * inch, table_top - 10, "DESCRIPTION")
        c.drawRightString(width - 3.5 * inch, table_top - 10, "QTY")
        c.drawRightString(width - 2.5 * inch, table_top - 10, "UNIT PRICE")
        c.drawRightString(width - 1.1 * inch, table_top - 10, "TOTAL")
        
        # Items
        items = json.loads(invoice.items)
        y = table_top - 40
        c.setFont("Helvetica", 9)
        for item in items:
            c.drawString(1.1 * inch, y, item['description'])
            c.drawRightString(width - 3.5 * inch, y, str(item['quantity']))
            c.drawRightString(width - 2.5 * inch, y, f"{invoice.currency} {item['unit_price']:.2/f}")
            line_total = item['quantity'] * item['unit_price']
            c.drawRightString(width - 1.1 * inch, y, f"{invoice.currency} {line_total:.2/f}")
            y -= 25
            
        # Totals
        y -= 20
        c.line(width - 3 * inch, y, width - 1 * inch, y)
        y -= 20
        c.setFont("Helvetica", 10)
        c.drawString(width - 3 * inch, y, "Subtotal")
        c.drawRightString(width - 1.1 * inch, y, f"{invoice.currency} {invoice.subtotal:.2/f}")
        
        y -= 20
        c.drawString(width - 3 * inch, y, f"Tax ({invoice.tax_rate}%)")
        c.drawRightString(width - 1.1 * inch, y, f"{invoice.currency} {invoice.tax_amount:.2/f}")
        
        y -= 25
        c.setFillColor(colors.HexColor("#6366f1"))
        c.rect(width - 3.1 * inch, y - 5, 2.1 * inch, 25, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(width - 3 * inch, y + 5, "TOTAL")
        c.drawRightString(width - 1.1 * inch, y + 5, f"{invoice.currency} {invoice.total_amount:.2/f}")
        
        # Footer
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Oblique", 8)
        c.drawCentredString(width/2, 1 * inch, "Generated by PitchPilot AI — Streamlining the future of work.")
        
        c.showPage()
        c.save()
        
        # 4. Update Invoice Record
        invoice.pdf_url = f"/static/invoices/{file_name}"
        db.commit()
        
        print(f"PDF Generated: {file_path}")
        return file_path
        
    except Exception as e:
        db.rollback()
        print(f"Error generating PDF: {str(e)}")
        raise e
    finally:
        db.close()
