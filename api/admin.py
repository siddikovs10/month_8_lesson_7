from django.contrib import admin
from api.models import User, Post, Media, UserConfirmation

admin.site.register(User)
admin.site.register(Post)
admin.site.register(Media)
admin.site.register(UserConfirmation)