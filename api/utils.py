from django.core.mail import send_mail
from config.settings import EMAIL_HOST_USER
from rest_framework.response import Response
from rest_framework import status as st

def send_code_to_email(email, code):
    text = f'Hello,code for TwitterApi: {code}'
    send_mail(
        subject='Your verification code',
        message=text,
        from_email=EMAIL_HOST_USER,
        recipient_list=[email],
        fail_silently=False,
    )
    
class CustomResponse:
    @staticmethod
    def success(status, message, data=None):
        data = {
            "status": status,
            "message": message,
            "data": data
        }
        return Response(
            data = data,
            status=st.HTTP_200_OK
        )
    
    @staticmethod
    def error(status, message, data=None):
        data = {
            "status": status,
            "message": message,
            "data": data
        }
        return Response(
            data = data,
            status=st.HTTP_400_BAD_REQUEST
        )
        
def username_or_email(input_str):
    if "@" in input_str:
        return True
    return False