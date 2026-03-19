from django.contrib import admin
from django.apps import apps
from django.db import models
from .models import *
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    add_fieldsets=(
        (None,{
        'classes':('wide',),
        'fields':('username','password1','password2','is_admin'),
        }),
    )
app_models = apps.get_app_config('app').get_models()  # بدل 'app' باسم تطبيقك

for model in app_models:
    if model == User:
        continue


    admin.site.register(model)
