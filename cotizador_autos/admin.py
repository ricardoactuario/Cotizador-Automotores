from django.contrib import admin
from .models import Modelos, Asesores_de_seguros, Statistics

# Register your models here.

admin.site.register(Modelos)
admin.site.register(Asesores_de_seguros)
admin.site.register(Statistics)

class ModelosAdmin(admin.ModelAdmin):
    list_display = ('modelo', 'marca')
