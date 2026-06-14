"""
CamerDoc - Service de paiement Mobile Money
Supporte : MTN MoMo & Orange Money
"""
import uuid
import requests
import logging
from django.conf import settings
from .models import Transaction

logger = logging.getLogger(__name__)


class MTNMoMoService:
    """Intégration MTN Mobile Money (API officielle)"""
    BASE_URL = settings.MTN_MOMO_BASE_URL

    def __init__(self):
        self.api_key  = settings.MTN_MOMO_API_KEY
        self.user_id  = settings.MTN_MOMO_USER_ID
        self.token    = None

    def _get_token(self):
        url = f'{self.BASE_URL}/collection/token/'
        headers = {'Ocp-Apim-Subscription-Key': self.api_key}
        resp = requests.post(url, headers=headers,
                             auth=(self.user_id, self.api_key))
        resp.raise_for_status()
        self.token = resp.json().get('access_token')
        return self.token

    def request_payment(self, phone: str, amount: float,
                        description: str, reference: str):
        token     = self._get_token()
        ext_ref   = str(uuid.uuid4())
        url       = f'{self.BASE_URL}/collection/v1_0/requesttopay'
        headers   = {
            'Authorization':             f'Bearer {token}',
            'X-Reference-Id':             ext_ref,
            'X-Target-Environment':       'sandbox',
            'Ocp-Apim-Subscription-Key':  self.api_key,
            'Content-Type':              'application/json',
        }
        payload = {
            'amount':       str(int(amount)),
            'currency':     'XAF',
            'externalId':   reference,
            'payer':        {'partyIdType': 'MSISDN', 'partyId': phone},
            'payerMessage': description,
            'payeeNote':    f'CamerDoc - {description}',
        }
        resp = requests.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        logger.info(f'MTN MoMo request: {phone} - {amount} XAF - ref: {reference}')
        return {'external_ref': ext_ref, 'status': 'pending'}

    def check_status(self, external_ref: str):
        token  = self._get_token()
        url    = f'{self.BASE_URL}/collection/v1_0/requesttopay/{external_ref}'
        headers = {
            'Authorization':             f'Bearer {token}',
            'X-Target-Environment':       'sandbox',
            'Ocp-Apim-Subscription-Key':  self.api_key,
        }
        resp = requests.get(url, headers=headers)
        resp.raise_for_status()
        data   = resp.json()
        status = data.get('status', '').lower()
        return {
            'status':  'success' if status == 'successful' else
                       'failed'  if status == 'failed'     else 'pending',
            'details': data,
        }


class OrangeMoneyService:
    """Intégration Orange Money Cameroun"""
    BASE_URL = settings.ORANGE_MONEY_BASE_URL

    def __init__(self):
        self.api_key = settings.ORANGE_MONEY_API_KEY

    def request_payment(self, phone: str, amount: float,
                        description: str, reference: str):
        url = f'{self.BASE_URL}/payments'
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type':  'application/json',
        }
        payload = {
            'merchant_key':   self.api_key,
            'currency':       'XAF',
            'order_id':       reference,
            'amount':         int(amount),
            'return_url':     f'{settings.FRONTEND_URL}/payment/callback',
            'cancel_url':     f'{settings.FRONTEND_URL}/payment/cancel',
            'notif_url':      f'{settings.BACKEND_URL}/api/v1/payments/webhook/orange/',
            'lang':           'fr',
            'reference':      description,
        }
        resp = requests.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()


class PaymentService:
    """Façade unifiée pour tous les moyens de paiement"""
    def __init__(self):
        self.mtn    = MTNMoMoService()
        self.orange = OrangeMoneyService()

    def initiate(self, user, amount, method, phone, description):
        from core.utils.generators import generate_transaction_ref
        ref = generate_transaction_ref()
        txn = Transaction.objects.create(
            user=user, transaction_ref=ref, amount=amount,
            payment_method=method, phone_number=phone,
            description=description, type='consultation',
        )
        try:
            if method == 'mtn_momo':
                result = self.mtn.request_payment(phone, amount, description, ref)
            elif method == 'orange_money':
                result = self.orange.request_payment(phone, amount, description, ref)
            else:
                raise ValueError(f'Méthode de paiement inconnue: {method}')
            txn.gateway_reference = result.get('external_ref', '')
            txn.status = 'processing'
            txn.save()
            return txn
        except Exception as e:
            txn.status = 'failed'
            txn.save()
            logger.error(f'Erreur paiement {method}: {e}')
            raise
