from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated

from api.utils import send_code_to_email, CustomResponse, username_or_email
from api.serializers import EmailSerializer, CodeSerializer, FullSignUpSerializer, LoginSerializer
from api.models import User, CODE_VERIFIED, DONE


class SendEmailRegistrationApiView(APIView):
    serializer_class = EmailSerializer
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data.get('email')
        user = User.objects.create(email=email)
        send_code_to_email(email, user.create_verify_code())
        return CustomResponse.success(
            status=True,
            message="Code sent to email successfully",
            data=user.token()
        )
    
class CodeVerifyApiView(APIView):
    serializer_class = CodeSerializer
    permission_classes = [IsAuthenticated, ]
    def post(self, request):
        user = request.user
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        code = serializer.validated_data.get('code')
        if self.verify_code(user, code):
            return CustomResponse.success(
                status=True,
                message="Code verified successfully",
                data=user.token()
            )
        return CustomResponse.error(
            status=False,
            message="Code verification failed or code is expired"
        )
        
    def verify_code(self, user: User, code: int):
        confirmation = user.confirmations.order_by("-created_at").first()
        if confirmation.code == code and confirmation.is_expired():
            user.status = CODE_VERIFIED
            user.save()
            return True
        

class ResendCodeApiView(APIView):
    permission_classes = [IsAuthenticated, ]
    def get(self, request):
        user = request.user
        confirmation = user.confirmations.order_by("-created_at").first()
        
        if confirmation.is_expired():
            return CustomResponse.error(
                status=False,
                message="Code is not expired"
            )
        send_code_to_email(user.email, user.create_verify_code())
        return CustomResponse.success(
            status=True,
            message="Code sent to email successfully",
            data=user.token()
        )
        

class FullSignUpApiView(APIView):
    serializer_class = FullSignUpSerializer
    permission_classes = [IsAuthenticated, ]
    def put(self, request):
        if user.status not in [CODE_VERIFIED, DONE]:
            return CustomResponse.error(
                status=False,
                message="User is not verified"
            )
        user = request.user
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        first_name = serializer.validated_data.get('first_name')
        last_name = serializer.validated_data.get('last_name')
        username = serializer.validated_data.get('username')
        password = serializer.validated_data.get('password')
        reset_password = serializer.validated_data.get('reset_password')
        
        user.first_name = first_name
        user.last_name = last_name
        user.username = username
        user.set_password(password)
        user.status = DONE
        user.save()
        
        data = {
            "first_name": user.first_name,
            "last_name": user.last_name,
            "username": user.username,
            "email": user.email
        }
        
        return CustomResponse.success(
            status=True,
            message="User registred successfully",
            data=data
        )
        
class LoginApiView(APIView):
    serializer_class = LoginSerializer
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_input = serializer.validated_data.get('user_input')
        password = serializer.validated_data.get('password')
        user = User.objects.filter(email=user_input).first()
        if username_or_email(user_input):
            user = authenticate(email=user_input, password=password)
            if user is not None:
                return CustomResponse.success(
                    status=True,
                    message="User logged in successfully",
                    data=user.token()
                )
        return CustomResponse.error(
            status=False,
            message="Username or password is incorrect"
        )