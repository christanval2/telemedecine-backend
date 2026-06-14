"""Tâches Celery pour le module paiements."""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task
def check_pending_transactions():
    """Vérifie le statut des transactions en attente toutes les 5 minutes."""
    from .models   import Transaction
    from .services import PaymentService

    svc     = PaymentService()
    pending = Transaction.objects.filter(
        status="processing",
        payment_method="mtn_momo",
    ).select_related("user")[:50]

    updated = 0
    for txn in pending:
        try:
            if not txn.gateway_reference:
                continue
            result = svc.mtn.check_status(txn.gateway_reference)
            if result["status"] in ("success", "failed"):
                txn.status           = result["status"]
                txn.gateway_response = result.get("details", {})
                txn.save(update_fields=["status", "gateway_response", "updated_at"])

                if result["status"] == "success" and txn.type == "wallet_recharge":
                    from .models import Wallet, WalletTransaction
                    wallet, _ = Wallet.objects.get_or_create(user=txn.user)
                    before    = wallet.balance
                    wallet.credit(txn.amount)
                    WalletTransaction.objects.create(
                        wallet=wallet, transaction=txn, type="credit",
                        amount=txn.amount,
                        balance_before=before,
                        balance_after=wallet.balance,
                        description=f"Recharge via MTN MoMo",
                    )
                updated += 1
        except Exception as e:
            logger.error(f"Erreur vérification txn #{txn.id}: {e}")

    return f"{updated} transactions mises à jour"


@shared_task
def generate_invoice(transaction_id: int):
    """Génère une facture PDF après un paiement réussi."""
    try:
        from .models import Transaction, Invoice
        from core.utils.generators import generate_invoice_number

        txn = Transaction.objects.get(id=transaction_id, status="success")
        if hasattr(txn, "invoice"):
            return "Facture déjà générée"

        Invoice.objects.create(
            transaction    = txn,
            user           = txn.user,
            invoice_number = generate_invoice_number(),
            amount         = txn.amount,
        )
        logger.info(f"Facture générée pour transaction #{transaction_id}")
        return "OK"
    except Transaction.DoesNotExist:
        logger.warning(f"Transaction #{transaction_id} introuvable")
    except Exception as e:
        logger.error(f"Erreur génération facture: {e}")
