"""
CamerDoc - Vues Authentification
"""
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
from .models import User, OTPCode
from .serializers import (
    RegisterSerializer, LoginSerializer, OTPVerifySerializer,
    ChangePasswordSerializer, UserSerializer,
)
from core.utils.generators import generate_otp
import logging

logger = logging.getLogger(__name__)


class RegisterView(generics.CreateAPIView):
    """Inscription d'un nouvel utilisateur"""
    permission_classes = [AllowAny]
    serializer_class   = RegisterSerializer
    throttle_classes   = [AnonRateThrottle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        otp  = generate_otp()
        OTPCode.objects.create(user=user, code=otp, type=OTPCode.REGISTRATION,
                               expires_at=timezone.now() + timedelta(minutes=10))
        sent = send_registration_otp_email(user, otp)
        payload = {'message': 'Compte créé. Code OTP envoyé par email.' if sent else 'Compte créé. Code OTP généré.',
                   'user_id': user.id}
        if sent and getattr(settings, 'SMS_BACKEND', 'twilio') == 'test':
            payload['otp_code'] = otp
        return Response(payload, status=status.HTTP_201_CREATED)


class VerifyOTPView(APIView):
    """Vérification du code OTP"""
    permission_classes = [AllowAny]

    def post(self, request):
        logger.info(f"OTP verify request user_id={request.data.get('user_id')} code_len={len(str(request.data.get('code', '')))}")
        serializer = OTPVerifySerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            logger.info(f"OTP verify success user_id={user.id}")
            user.is_active   = True
            user.is_verified = True
            user.save()
            tokens = get_tokens_for_user(user)
            return Response({'message': 'Compte vérifié avec succès.', **tokens})
        logger.warning(f"OTP verify failed user_id={request.data.get('user_id')} errors={serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ResendRegistrationOTPView(APIView):
    """Renvoi du code OTP d'inscription"""
    permission_classes = [AllowAny]

    def post(self, request):
        identifier = request.data.get('email') or request.data.get('phone')
        if not identifier:
            return Response({'error': 'Email ou téléphone requis.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = User.objects.get(email=identifier, is_verified=False)
        except User.DoesNotExist:
            try:
                user = User.objects.get(phone=identifier, is_verified=False)
            except User.DoesNotExist:
                return Response({'message': 'Si cet email ou numéro existe, un code a été renvoyé.'})
        otp = generate_otp()
        OTPCode.objects.create(user=user, code=otp, type=OTPCode.REGISTRATION,
                               expires_at=timezone.now() + timedelta(minutes=10))
        sent = send_registration_otp_email(user, otp)
        payload = {'message': 'Code OTP renvoyé par email.' if sent else 'Code OTP généré.'}
        if sent and getattr(settings, 'SMS_BACKEND', 'twilio') == 'test':
            payload['otp_code'] = otp
        return Response(payload)


class LoginView(APIView):
    """Connexion utilisateur"""
    permission_classes = [AllowAny]
    throttle_classes   = [AnonRateThrottle]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        tokens = get_tokens_for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            **tokens
        })


class LogoutView(APIView):
    """Déconnexion - blacklist du refresh token"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data['refresh'])
            token.blacklist()
            return Response({'message': 'Déconnexion réussie.'})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class MeView(generics.RetrieveUpdateAPIView):
    """Profil de l'utilisateur connecté"""
    permission_classes = [IsAuthenticated]
    serializer_class   = UserSerializer

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    """Changement de mot de passe"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response({'message': 'Mot de passe modifié avec succès.'})


class RequestPasswordResetView(APIView):
    """Demande de réinitialisation par SMS"""
    permission_classes = [AllowAny]

    def post(self, request):
        phone = request.data.get('phone')
        try:
            user = User.objects.get(phone=phone, is_active=True)
            otp  = generate_otp()
            OTPCode.objects.create(user=user, code=otp, type=OTPCode.RESET_PASSWORD,
                                   expires_at=timezone.now() + timedelta(minutes=10))
            send_otp_sms(phone, otp)
        except User.DoesNotExist:
            pass  # Sécurité : ne pas révéler si le numéro existe
        return Response({'message': 'Si ce numéro existe, un code a été envoyé.'})


def send_registration_otp_email(user, otp):
    recipient = user.email or user.phone
    if not recipient or "@" not in recipient:
        return False
    send_mail(
        "CamerDoc - Code de vérification",
        f"Votre code de vérification CamerDoc est : {otp}\nValide 10 minutes.",
        settings.DEFAULT_FROM_EMAIL,
        [recipient],
        fail_silently=False,
    )
    logger.info(f"OTP email envoyé à {recipient}")
    return True


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {'refresh': str(refresh), 'access': str(refresh.access_token)}
