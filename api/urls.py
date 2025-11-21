from django.urls import path
from api.views import SendEmailRegistrationApiView, CodeVerifyApiView, ResendCodeApiView, FullSignUpApiView, LoginApiView

urlpatterns = [
    # auth
    path('signup/', SendEmailRegistrationApiView.as_view()),
    path('verify/', CodeVerifyApiView.as_view()),
    path('resend/', ResendCodeApiView.as_view()),
    path('full-signup/', FullSignUpApiView.as_view()),
    path('login/', LoginApiView.as_view()),
]
