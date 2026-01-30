from rest_framework.views import APIView
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.core.mail import send_mail
from rest_framework_simplejwt.tokens import RefreshToken
import random
from .models import Meditation, OTPCode
from .serializers import UserSerializer, MeditationSerializer

# 1. Registration: Email ko Username aur Email dono jagah save karega
class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        email = request.data.get('email', '').strip().lower()
        password = request.data.get('password')
        name = request.data.get('first_name', '')

        if not email or not password:
            return Response({"error": "Email and Password are required"}, status=400)

        if User.objects.filter(username=email).exists():
            return Response({"error": "User already exists!"}, status=400)

        # IMPORTANT: username aur email dono me email save ho raha hai
        user = User.objects.create_user(
            username=email, 
            email=email,    
            password=password,
            first_name=name
        )
        user.save()
        print(f"--- NEW USER CREATED: {email} ---")
        return Response({"message": "User created successfully!"}, status=201)

# 2. OTP Request: Database me Email field check karega
class RequestOTPView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        email = request.data.get('email', '').strip().lower()
        print(f"--- OTP REQUEST FOR: {email} ---")
        
        try:
            # iexact se uppercase/lowercase ka tension khatam
            user = User.objects.get(email__iexact=email) 
            otp = str(random.randint(100000, 999999))
            OTPCode.objects.filter(user=user).delete()
            OTPCode.objects.create(user=user, code=otp)
            
            send_mail('ZenFlow OTP', f'Your OTP: {otp}', 'noreply@zenflow.com', [email])
            
            print(f"✅ SUCCESS: OTP for {email} is {otp}")
            return Response({"message": "OTP sent!"}, status=200)
        except User.DoesNotExist:
            print(f"❌ ERROR: {email} not found in database!")
            return Response({"error": "Email not found! Please Sign Up first."}, status=404)

class VerifyOTPView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        email = request.data.get('email', '').strip().lower()
        code = request.data.get('otp')
        try:
            user = User.objects.get(email__iexact=email)
            otp_obj = OTPCode.objects.filter(user=user, code=code).first()
            if otp_obj and otp_obj.is_valid():
                refresh = RefreshToken.for_user(user)
                otp_obj.delete()
                return Response({
                    'access': str(refresh.access_token),
                    'username': user.first_name if user.first_name else user.username.split('@')[0]
                }, status=200)
            return Response({"error": "Invalid OTP"}, status=400)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

class MeditationList(generics.ListAPIView):
    queryset = Meditation.objects.all()
    serializer_class = MeditationSerializer
    permission_classes = [permissions.AllowAny]