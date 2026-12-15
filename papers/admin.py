from django.contrib import admin

from .models import Category, Paper, Review

admin.site.register(Category)
admin.site.register(Paper)
admin.site.register(Review)
