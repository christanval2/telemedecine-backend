import uuid
import qrcode
import io
import cloudinary.uploader
from django.utils import timezone


def generate_prescription_number() -> str:
    ts  = timezone.now().strftime("%Y%m%d")
    uid = uuid.uuid4().hex[:6].upper()
    return f"RX-{ts}-{uid}"


def generate_qr_code(prescription) -> str:
    """Génère un QR code et l'uploade sur Cloudinary."""
    try:
        data = f"CAMERDOC:PRESCRIPTION:{prescription.prescription_number}"
        qr   = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        img    = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        result = cloudinary.uploader.upload(
            buffer, public_id=f"qrcodes/{prescription.prescription_number}",
            folder="camerdoc/qrcodes"
        )
        return result.get("secure_url","")
    except Exception:
        return ""
