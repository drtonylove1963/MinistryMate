from typing import Dict, Any, List, Optional
from datetime import datetime, date
from decimal import Decimal
import json
from jinja2 import Environment, FileSystemLoader
import weasyprint
from pathlib import Path

from app.models.donation import Donation, DonationStatus
from app.models.donor import Donor, TaxInfo
from app.models.financial import TaxReceipt
from app.core.config import settings


class ReceiptGenerator:
    """Generate PDF receipts for donations and tax purposes"""

    def __init__(self, template_dir: Optional[str] = None):
        self.template_dir = template_dir or settings.TEMPLATE_DIR
        self.env = Environment(loader=FileSystemLoader(self.template_dir))
        self.env.filters['currency'] = self._format_currency
        self.env.filters['date'] = self._format_date

    def _format_currency(self, amount: Decimal, currency: str = 'USD') -> str:
        """Format currency amount"""
        return f"{amount:.2f} {currency}"

    def _format_date(self, date_obj: date) -> str:
        """Format date string"""
        return date_obj.strftime("%B %d, %Y")

    async def generate_donation_receipt(
        self,
        donation: Donation,
        donor: Donor,
        tax_info: Optional[TaxInfo] = None
    ) -> bytes:
        """Generate donation receipt PDF"""
        receipt_data = {
            "receipt_number": f"RPT-{donation.id:06d}-{datetime.now().year}",
            "receipt_date": datetime.now().date(),
            "donor": {
                "name": f"{donor.first_name} {donor.last_name}",
                "address": donor.address,
                "city": donor.city,
                "state": donor.state,
                "postal_code": donor.postal_code,
                "country": donor.country,
                "email": donor.email,
                "phone": donor.phone
            },
            "donation": {
                "id": donation.id,
                "date": donation.created_at.date(),
                "amount": donation.amount,
                "currency": donation.currency,
                "donation_type": donation.donation_type.value,
                "payment_method": donation.payment_method,
                "status": donation.status.value,
                "is_anonymous": donation.is_anonymous,
                "is_tax_deductible": donation.is_tax_deductible
            },
            "organization": {
                "name": settings.ORGANIZATION_NAME,
                "address": settings.ORGANIZATION_ADDRESS,
                "city": settings.ORGANIZATION_CITY,
                "state": settings.ORGANIZATION_STATE,
                "postal_code": settings.ORGANIZATION_POSTAL_CODE,
                "tax_id": settings.ORGANIZATION_TAX_ID,
                "phone": settings.ORGANIZATION_PHONE,
                "email": settings.ORGANIZATION_EMAIL,
                "website": settings.ORGANIZATION_WEBSITE
            }
        }

        if donation.campaign:
            receipt_data["campaign"] = {
                "name": donation.campaign.name,
                "description": donation.campaign.description
            }

        if tax_info and donation.is_tax_deductible:
            receipt_data["tax_info"] = {
                "tax_id": tax_info.tax_id,
                "tax_country": tax_info.country
            }

        return await self._generate_pdf("donation_receipt.html", receipt_data)

    async def generate_tax_receipt(
        self,
        donations: List[Donation],
        donor: Donor,
        tax_info: TaxInfo,
        year: int
    ) -> bytes:
        """Generate annual tax receipt PDF"""
        total_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED)

        receipt_data = {
            "receipt_number": f"TAX-{donor.id:06d}-{year}",
            "receipt_date": datetime.now().date(),
            "tax_year": year,
            "donor": {
                "name": f"{donor.first_name} {donor.last_name}",
                "address": donor.address,
                "city": donor.city,
                "state": donor.state,
                "postal_code": donor.postal_code,
                "country": donor.country,
                "email": donor.email,
                "phone": donor.phone
            },
            "tax_info": {
                "tax_id": tax_info.tax_id,
                "tax_country": tax_info.country
            },
            "donations": [
                {
                    "date": d.created_at.date(),
                    "amount": d.amount,
                    "currency": d.currency,
                    "donation_type": d.donation_type.value,
                    "receipt_number": f"RPT-{d.id:06d}-{d.created_at.year}"
                }
                for d in donations
                if d.status == DonationStatus.COMPLETED and d.is_tax_deductible
            ],
            "summary": {
                "total_donations": len([d for d in donations if d.status == DonationStatus.COMPLETED]),
                "total_amount": total_amount,
                "currency": donations[0].currency if donations else "USD"
            },
            "organization": {
                "name": settings.ORGANIZATION_NAME,
                "address": settings.ORGANIZATION_ADDRESS,
                "city": settings.ORGANIZATION_CITY,
                "state": settings.ORGANIZATION_STATE,
                "postal_code": settings.ORGANIZATION_POSTAL_CODE,
                "tax_id": settings.ORGANIZATION_TAX_ID,
                "phone": settings.ORGANIZATION_PHONE,
                "email": settings.ORGANIZATION_EMAIL,
                "website": settings.ORGANIZATION_WEBSITE
            }
        }

        return await self._generate_pdf("tax_receipt.html", receipt_data)

    async def generate_financial_report(
        self,
        report_data: Dict[str, Any],
        report_type: str
    ) -> bytes:
        """Generate financial report PDF"""
        template_name = f"{report_type}_report.html"
        return await self._generate_pdf(template_name, report_data)

    async def _generate_pdf(self, template_name: str, data: Dict[str, Any]) -> bytes:
        """Generate PDF from template"""
        try:
            template = self.env.get_template(template_name)
            html_content = template.render(**data)

            # Generate PDF
            pdf_bytes = weasyprint.HTML(string=html_content).write_pdf()
            return pdf_bytes

        except Exception as e:
            raise Exception(f"Failed to generate PDF: {str(e)}")

    def get_receipt_filename(self, receipt_type: str, receipt_number: str) -> str:
        """Generate receipt filename"""
        date_str = datetime.now().strftime("%Y%m%d")
        return f"{receipt_type}_{receipt_number}_{date_str}.pdf"


class EmailReceiptSender:
    """Send receipts via email"""

    def __init__(self):
        self.receipt_generator = ReceiptGenerator()

    async def send_donation_receipt(
        self,
        donation: Donation,
        donor: Donor,
        tax_info: Optional[TaxInfo] = None
    ) -> bool:
        """Send donation receipt email"""
        try:
            # Generate receipt PDF
            pdf_bytes = await self.receipt_generator.generate_donation_receipt(
                donation, donor, tax_info
            )

            # Prepare email
            subject = f"Thank You for Your Donation - Receipt #{donation.id}"
            filename = self.receipt_generator.get_receipt_filename(
                "donation", f"RPT-{donation.id:06d}-{datetime.now().year}"
            )

            # Send email (implementation depends on email service)
            # This is a placeholder for actual email sending logic
            success = await self._send_email(
                to_email=donor.email,
                subject=subject,
                template_name="donation_receipt_email.html",
                template_data={
                    "donor_name": f"{donor.first_name} {donor.last_name}",
                    "donation_amount": donation.amount,
                    "donation_date": donation.created_at.date(),
                    "receipt_number": f"RPT-{donation.id:06d}-{datetime.now().year}"
                },
                attachments=[{
                    "filename": filename,
                    "content": pdf_bytes,
                    "content_type": "application/pdf"
                }]
            )

            return success

        except Exception as e:
            print(f"Failed to send donation receipt: {str(e)}")
            return False

    async def send_tax_receipt(
        self,
        donations: List[Donation],
        donor: Donor,
        tax_info: TaxInfo,
        year: int
    ) -> bool:
        """Send annual tax receipt email"""
        try:
            # Generate tax receipt PDF
            pdf_bytes = await self.receipt_generator.generate_tax_receipt(
                donations, donor, tax_info, year
            )

            # Prepare email
            total_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED)
            subject = f"Your Annual Tax Receipt for {year}"
            filename = self.receipt_generator.get_receipt_filename(
                "tax", f"TAX-{donor.id:06d}-{year}"
            )

            # Send email
            success = await self._send_email(
                to_email=donor.email,
                subject=subject,
                template_name="tax_receipt_email.html",
                template_data={
                    "donor_name": f"{donor.first_name} {donor.last_name}",
                    "tax_year": year,
                    "total_amount": total_amount,
                    "receipt_number": f"TAX-{donor.id:06d}-{year}"
                },
                attachments=[{
                    "filename": filename,
                    "content": pdf_bytes,
                    "content_type": "application/pdf"
                }]
            )

            return success

        except Exception as e:
            print(f"Failed to send tax receipt: {str(e)}")
            return False

    async def _send_email(
        self,
        to_email: str,
        subject: str,
        template_name: str,
        template_data: Dict[str, Any],
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> bool:
        """Send email with template and attachments"""
        # This is a placeholder for actual email sending logic
        # Implementation would depend on email service provider (SendGrid, AWS SES, etc.)

        try:
            # Example implementation with a generic email service:
            # 1. Load email template
            # 2. Render template with data
            # 3. Create email message
            # 4. Add attachments
            # 5. Send email

            print(f"Email sent to {to_email}: {subject}")
            return True

        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False


receipt_generator = ReceiptGenerator()
email_receipt_sender = EmailReceiptSender()