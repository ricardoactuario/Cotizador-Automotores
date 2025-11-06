from django.db import models

# Create your models here.

class Modelos(models.Model):
    marca = models.CharField(max_length=100)
    modelo = models.CharField(max_length=100)
    clase = models.CharField(max_length=100)
    tipo = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return f"{self.modelo} - {self.marca}"

class Asesores_de_seguros(models.Model):
    asesores_ds = models.CharField(max_length=100)
class Statistics(models.Model):
    FECHA_Y_HORA = models.CharField(max_length=20)
    SOLICITANTE = models.CharField(max_length=100)
    MARCA = models.CharField(max_length=50)
    MODELO = models.CharField(max_length=50)
    AGENCIA = models.CharField(max_length=20)
    AÑO_DE_FABRICACIÓN = models.CharField(max_length=20)
    SUMA_ASEGURADA = models.DecimalField(max_digits=20, decimal_places=2)
    CORREO_DEL_SOLICITANTE = models.CharField(max_length=20, null=True, blank=True)
    TELÉFONO_DEL_SOLICITANTE = models.CharField(max_length=20, null=True, blank=True)
    NOMBRE_DEL_ASESOR = models.CharField(max_length=20, null=True, blank=True)
    CORREO_DEL_ASESOR = models.CharField(max_length=20, null=True, blank=True)
    TELÉFONO_DEL_ASESOR = models.CharField(max_length=20, null=True, blank=True)
