from django import forms
from .models import Modelos, Asesores_de_seguros
from django.db import models
import datetime

Opción2 = [
    ('Sí', 'Sí'),
    ('No', 'No'),
]
Opción3 = [
    ('No', 'No'),
    ('Sí', 'Sí'),
]
current_year = datetime.datetime.now().year
Opciones_Año = [(year, year) for year in range(current_year + 1, current_year - 31, -1)]


#class C_Intermediario2(forms.Form):
    #Nombre = forms.CharField(label="Nombre de Empresa:", max_length=200, required=False)
    #Int = forms.CharField(label="Intermediario:", max_length=200, required=False)
    #Tel = forms.CharField(label="Teléfono:", max_length=200, required=False)
    #Correo = forms.CharField(label="Correo electrónico:", max_length=200, required=False)
    #Id = forms.CharField(label="IVD o CVD:", max_length=200, required=False)

class form_CotizadordeAutomotores(forms.Form):
    #Uso = forms.ChoiceField(label="Declaro que el uso del vehículo es:", choices=[(True, 'Familiar y/o Personal'), (False, 'Trabajo')], widget=forms.RadioSelect(attrs={'id': 'id_Uso'}))
    Sol = forms.CharField(label="Solicitante:", max_length=200)
    Mail1 = forms.CharField(label="Correo Electrónico:", max_length=200)
    Cellphone1 = forms.CharField(label="Celular:", max_length=200)

    Marc = forms.ChoiceField(label="Marca:", choices=[], widget=forms.Select(attrs={'id': 'id_Marc'}))
    Model = forms.ChoiceField(label="Modelo:", choices=[], widget=forms.Select(attrs={'id': 'id_Model'}))
    Nota_1 = forms.CharField(label="", initial="Se admiten camiones de capacidad de hasta 8 toneladas." ,widget=forms.Textarea(attrs={'readonly':'readonly', 'id': 'id_Nota_1'}))
    Agen = forms.ChoiceField(label='Agencia:', choices=Opción2, widget=forms.Select(attrs={'id': 'id_Agen'}))
    Año = forms.ChoiceField(label="Año de Fabricación:", choices=Opciones_Año, initial=current_year + 1, widget=forms.Select(attrs={'id': 'id_Año'}))
    Plac = forms.CharField(label="Placa:", max_length=100)
    Sum = forms.CharField(label="Valor del Vehículo:", max_length=200)
    Nota_2 = forms.CharField(label="", initial="Para sumas mayores, se debe realizar análisis por parte de la aseguradora." ,widget=forms.Textarea(attrs={'readonly':'readonly', 'id': 'id_Nota_2'}))
    #T_Rep = forms.CharField(label="", initial="Cobertura de Llanta de Repuesto:", widget=forms.Textarea(attrs={'readonly':'readonly', 'class': 'Título_R'}))
    #Rep = forms.ChoiceField(label="(Este apartado aplica para Pickups, los demás vehículos ya incluyen esta cobertura, sin costo adicional)", choices=Opción2, widget=forms.Select(attrs={'id':'id_Rep'}))
    #Blindaje = forms.ChoiceField(label="¿El vehículo posee blindaje?", choices=Opción3, widget=forms.Select(attrs={'id':'id_Blindaje'}))
    #Blind = forms.CharField(label="", required=False)

    Intermediario = forms.ChoiceField(label="¿Posee Asesor de Seguros?", choices=Opción3, widget=forms.Select(attrs={'id': 'id_Intermediario'}))
    Lista_Intermed = forms.ChoiceField(label="", choices=[], widget=forms.Select(attrs={'id': 'id_Lista_Intermed'}), required=False)
    Intermed = forms.CharField(label="", required=False)
    CorreoInt = forms.CharField(label="", max_length=200, required=False)
    TelInt = forms.CharField(label="", max_length=200, required=False)


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['Marc'].choices = [('', 'Seleccione la Marca')] + list(Modelos.objects.values_list('marca', 'marca').distinct().order_by('marca'))
        self.fields['Lista_Intermed'].choices = [('', 'Seleccione el Asesor')] + list(Asesores_de_seguros.objects.values_list('asesores_ds', 'asesores_ds').order_by('asesores_ds'))

    def get_marca_choices(self):
        marcas = Modelos.objects.values_list('marca', 'marca').distinct()
        return marcas
    def get_intermediario_choices(self):
        asesores = Asesores_de_seguros.objects.values_list('asesores_ds', 'asesores_ds').order_by('asesores_ds')
        return asesores