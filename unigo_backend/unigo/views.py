<<<<<<< Updated upstream
from django.shortcuts import render

# Create your views here.
=======
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.hashers import check_password
from django.core.exceptions import PermissionDenied
from .serializers import UserRegisterSerializer, UserLoginSerializer, UserSerializer
from .models import User
from rest_framework.decorators import api_view
import time

class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegisterSerializer

    def create(self, request, *args, **kwargs):
        print("Register request data:", request.data)
        try:
            response = super().create(request, *args, **kwargs)
            return Response({
                "message": "Kayıt başarılı, giriş yapabilirsiniz.",
                "user": response.data
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            print("Register error:", str(e))
            return Response({"detail": "Kayıt başarısız"}, status=status.HTTP_400_BAD_REQUEST)

class LoginView(generics.GenericAPIView):
    serializer_class = UserLoginSerializer

    def post(self, request):
        print("Login request data:", request.data)
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            print("Serializer validation error:", str(e))
            return Response({"detail": "Geçersiz veri"}, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        user = User.objects.filter(email__iexact=email.lower()).first()

        if not user:
            print("User not found for email:", email)
            return Response({'detail': 'Kullanıcı bulunamadı'}, status=status.HTTP_404_NOT_FOUND)

        if user.status != 'active':
            print("User inactive:", email)
            return Response({'detail': 'Hesabınız aktif değil'}, status=status.HTTP_403_FORBIDDEN)

        if check_password(password, user.password):
            try:
                refresh = RefreshToken.for_user(user)
                current_time = int(time.time())
                expires_in = refresh.access_token.payload.get('exp') - current_time
                print("Login successful for user:", email)
                return Response({
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                    'user': {
                        'id': user.id,
                        'email': user.email,
                        'full_name': user.full_name,
                        'role': user.role,
                        'phone_number': user.phone_number,
                        'bio': user.bio,
                        'university': user.university,
                        'campus': user.campus,
                        'department': user.department,
                        'classYear': user.classYear,
                    },
                    'expires_in': expires_in,
                }, status=status.HTTP_200_OK)
            except Exception as e:
                print("Token generation error:", str(e))
                return Response({"detail": "Token oluşturma başarısız"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        print("Invalid password for user:", email)
        return Response({'detail': 'Hatalı şifre'}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['GET'])
def verify_token(request):
    auth_header = request.META.get('HTTP_AUTHORIZATION')
    if not auth_header:
        print("No authorization header provided")
        return Response({"message": "Yetkilendirme başlığı eksik"}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        token_type, token = auth_header.split()
        if token_type.lower() != 'bearer':
            raise ValueError("Geçersiz token tipi")
        jwt_auth = JWTAuthentication()
        validated_token = jwt_auth.get_validated_token(token)
        print("Token verified for user_id:", validated_token['user_id'])
        return Response({"message": "Token geçerli", "expires_in": validated_token['exp']}, status=status.HTTP_200_OK)
    except Exception as e:
        print("Token verification failed:", str(e))
        return Response({"message": "Token geçersiz veya süresi dolmuş"}, status=status.HTTP_401_UNAUTHORIZED)

class EditProfileView(generics.UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    lookup_field = 'id'

    def get_object(self):
        obj = super().get_object()
        if obj != self.request.user:
            raise PermissionDenied("Bu profili güncelleme yetkiniz yok.")
        return obj

    def update(self, request, *args, **kwargs):
        partial = True
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        print("Profile updated successfully:", serializer.data)
        return Response(serializer.data, status=status.HTTP_200_OK)
>>>>>>> Stashed changes
