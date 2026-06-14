"""
Handlers de webhooks pour les passerelles de paiement.
Ces fonctions sont appelées par les vues webhook après vérification de signature.
"""
import logging
from .models import Transaction

logger = logging.getLogger(__name__)


def handle_mtn_webhook(data: dict) -> bool:
    """Traite un webhook MTN MoMo."""
    try:
        ref    = data.get("externalId") or data.get("financialTransactionId")
        status = data.get("status", "").lower()
        if not ref:
            logger.warning(f"Webhook MTN sans référence : {data}")
            return False

        new_status = "success" if status == "successful" else \
                     "failed"  if status == "failed"     else "processing"

        updated = Transaction.objects.filter(
            transaction_ref=ref
        ).update(status=new_status, gateway_response=data)

        if updated and new_status == "success":
            txn = Transaction.objects.get(transaction_ref=ref)
            from .tasks import generate_invoice
            generate_invoice.delay(txn.id)

        logger.info(f"Webhook MTN traité : {ref} → {new_status}")
        return True
    except Exception as e:
        logger.error(f"Erreur webhook MTN : {e}")
        return False


def handle_orange_webhook(data: dict) -> bool:
    """Traite un webhook Orange Money."""
    try:
        ref    = data.get("order_id")
        status = data.get("status", "").lower()
        if not ref:
            return False
        new_status = "success" if status in ("success", "completed") else \
                     "failed"  if status in ("failed", "cancelled")  else "processing"
        Transaction.objects.filter(transaction_ref=ref).update(
            status=new_status, gateway_response=data
        )
        logger.info(f"Webhook Orange traité : {ref} → {new_status}")
        return True
    except Exception as e:
        logger.error(f"Erreur webhook Orange : {e}")
        return False
