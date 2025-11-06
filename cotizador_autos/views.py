from django.shortcuts import render
from django.http import JsonResponse
import json
from .models import Modelos, Statistics
from .forms import form_CotizadordeAutomotores
import datetime
from reportlab.pdfgen import canvas
from io import BytesIO
import locale
import pytz
import os
from decimal import Decimal
import base64
from django.core.mail import EmailMessage
from django.conf import settings
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph

# Create your views here.

def es_bisiesto(año):
    return año % 4 == 0 and (año % 100 != 0 or año % 400 == 0)
def calcular_variable(año):
    if es_bisiesto(año + 1) and datetime.date(año, 3, 1) <= datetime.date.today() <= datetime.date(año + 1, 2, 29):
        return 1.0027397260274
    else:
        return 1

def CotizadorA(request):

    form_cotizador = form_CotizadordeAutomotores()

    if request.method == 'POST':

        #Trabajo con Variables
        #Se coloca una Suma de 0, supuesta, en dónde corresponde, con fines de que no de error.
        Solicitante = request.POST.get('Sol', '')
        Mail1 = request.POST.get('Mail1', '')
        Tel1 = request.POST.get('Cellphone1', '')
        Marca = request.POST.get('Marc', '')
        Modelo = request.POST.get('Model', '')
        Ag = request.POST.get('Agen', '')
        Año_F = request.POST.get('Año', '')
        Placa = request.POST.get('Plac', '')
        Suma = request.POST.get('Sum', 0)
        #Repuesto = request.POST.get('Rep', '')
        #Blind = request.POST.get('Blindaje', '')
        #S_Blind = request.POST.get('Blind', '')
        In = request.POST.get('Intermediario', '')
        Asesor = request.POST.get('Lista_Intermed', '')
        Inter = request.POST.get('Intermed', '')
        Mail2 = request.POST.get('CorreoInt', '')
        Tel2 = request.POST.get('TelInt', '')

        #Generar el PDF
        #Suma_Blindaje, Nombre_Asesor, pdf_bytes, pdf_base64 = generar_pdf_bytes(Solicitante, Marca, Modelo, Ag, Año_F, Placa, Suma, Repuesto, Blind, S_Blind, In, Asesor, Inter)
        Nombre_del_Asesor, pdf_bytes, pdf_base64 = generar_pdf_bytes(Solicitante, Mail1, Tel1, Marca, Modelo, Ag, Año_F, Placa, Suma, In, Asesor, Inter, Mail2, Tel2)

        documentos = [
            {'nombre': 'Ficha Integral y Declaración Jurada', 'url': os.path.join(settings.STATIC_URL, 'FICHA INTEGRAL Y DECLARACIÓN JURADA.pdf')},
            {'nombre': 'Formulario de Cargo a Tarjeta', 'url': os.path.join(settings.STATIC_URL, 'FORMULARIO DE CARGO A TARJETA.pdf')},
            {'nombre': 'Formulario de Abono a Cuenta', 'url': os.path.join(settings.STATIC_URL, 'FORMULARIO DE ABONO A CUENTA.pdf')},
            {'nombre': 'Lista de Talleres', 'url': os.path.join(settings.STATIC_URL, 'LISTA DE TALLERES.pdf')},
            {'nombre': 'Guía de Inspección de Vehículos', 'url': os.path.join(settings.STATIC_URL, 'GUÍA DE INSPECCIÓN DE VEHÍCULOS.pdf')},
            {'nombre': 'Solicitud de Cesión', 'url': os.path.join(settings.STATIC_URL, 'SOLICITUD DE CESIÓN (DAÑOS).pdf')},
        ]


        Correo = [correo for correo in [''] if correo]  # Filtrar correos válidos

        # Si hay correos válidos, enviar el correo
        if Correo and (Solicitante != '' and Mail1 != '' and Tel1 != '' and Modelo != '' and Placa != '' and Suma != 0):
            #enviar_correo(Correo, Solicitante, Mail1, Tel1, Marca, Modelo, Ag, Año_F, Placa, Suma, Repuesto, Suma_Blindaje, Blind, In, Nombre_Asesor, Mail2, Tel2, pdf_bytes)
            enviar_correo(Correo, Solicitante, Mail1, Tel1, Marca, Modelo, Ag, Año_F, Placa, Suma, In, Nombre_del_Asesor, Mail2, Tel2, pdf_bytes)

        return render(request, 'Oferta_S_autos.html',
            {'pdf_base64': pdf_base64,
             'Solicitante': Solicitante,
             'documentos': documentos,
             })
    else:

        marca_seleccionada = request.GET.get('marca', '')
        Agencia = request.GET.get('Agencia', '')
        current_year = datetime.datetime.now().year
        # Si hay una marca seleccionada, filtramos los modelos correspondientes
        if marca_seleccionada:
            modelos = Modelos.objects.filter(marca=marca_seleccionada).values_list('modelo', flat=True)
            return JsonResponse({'modelos':list(modelos)})

        if Agencia:
            if Agencia == 'Sí':
                años = [str(year) for year in range(current_year + 1, current_year - 21, -1)]
            else:
                años = [str(year) for year in range(current_year + 1, current_year - 11, -1)]

            return JsonResponse({'años': list(años)})

        #return JsonResponse({'error': 'No se pudo completar la solicitud'}, status=400)

        return render(request, 'S_autos.html', {
            'form_CotizadordeAutomotores': form_cotizador,
        })
#def enviar_correo(Correo, Solicitante, Mail, Tel, Marca, Modelo, Ag, Año_F, Placa, Suma, Repuesto, Suma_Blindaje, Blind, In, Nombre_Asesor, Mail2, TelInt, pdf_bytes):
def enviar_correo(Correo, Solicitante, Mail1, Tel1, Marca, Modelo, Ag, Año_F, Placa, Suma, In, Nombre_del_Asesor, Mail2, Tel2, pdf_bytes):
    # Configuración del servidor SMTP
    smtp_server = 'smtp.gmail.com'
    port = 587
    sender_email = 'cotizaciones557@gmail.com'
    password = 'bhuy lwwk dert ulzs'  # Recuerda almacenar la contraseña de manera segura

    # Crear el objeto del mensaje
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = ', '.join(Correo)
    #msg['Cc'] = ''
    msg['Subject'] = 'Oferta de Automotores Individual'

    cuerpo_mensaje = f"""
<html>
<body>
<p style="font-size: 14px;">Buen día,</p>
<p style="font-size: 14px;">Se ha generado una cotización del Seguro de Automotores a nombre de <b>{Solicitante}.</b> Se adjunta la oferta, así también se detalla la información de cotización del cliente:</p>
<ul>
    <li style="font-size: 14px;"><b>Nombre:</b> {Solicitante}</li>
    <li style="font-size: 14px;"><b>Correo Electrónico:</b> {Mail1}</li>
    <li style="font-size: 14px;"><b>Celular:</b> {Tel1}</li>
    <li style="font-size: 14px;"><b>Marca:</b> {Marca}</li>
    <li style="font-size: 14px;"><b>Modelo:</b> {Modelo}</li>
    <li style="font-size: 14px;"><b>Agencia:</b> {Ag}</li>
    <li style="font-size: 14px;"><b>Año de Fabricación:</b> {Año_F}</li>
    <li style="font-size: 14px;"><b>Placa:</b> {Placa}</li>
    <li style="font-size: 14px;"><b>Suma Asegurada:</b> {Suma}</li>
    <li style="font-size: 14px;"><b>Asesor de Seguros:</b> {In}</li>
    <li style="font-size: 14px;"><b>Nombre del Asesor:</b> {Nombre_del_Asesor}</li>
    <li style="font-size: 14px;"><b>Correo del Asesor:</b> {Mail2}</li>
    <li style="font-size: 14px;"><b>Teléfono del Asesor:</b> {Tel2}</li>
</ul>
<p style="font-size: 14px; margin-top: 40px;">Saludos cordiales</p>
</body>
</html>
    """
    msg.attach(MIMEText(cuerpo_mensaje, 'html'))
    # Adjuntar el PDF generado
    attachment = MIMEBase('application', 'octet-stream')
    attachment.set_payload(pdf_bytes)
    encoders.encode_base64(attachment)
    attachment.add_header('Content-Disposition', 'attachment', filename='Oferta del Seguro de Automotores Individual.pdf')
    msg.attach(attachment)
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Iniciar la conexión SMTP y enviar el correo
    with smtplib.SMTP(smtp_server, port) as server:
        server.starttls()
        server.login(sender_email, password)
        server.send_message(msg)
#def generar_pdf_bytes(Solicitante, Marca, Modelo, Ag, Año_F, Placa, Suma, Repuesto, Blind, S_Blind, In, Asesor, Inter):
def generar_pdf_bytes(Solicitante, Mail1, Tel1, Marca, Modelo, Ag, Año_F, Placa, Suma, In, Asesor, Inter, Mail2, Tel2):

        buffer = BytesIO()
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')
        tz = pytz.timezone('America/El_Salvador')
        # Crear un objeto PDF
        pdf = canvas.Canvas(buffer)
        #Estilo de Letra
        pdf.setFont("Helvetica", 9)

        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        fecha_actual = datetime.datetime.now(tz).strftime("%d de %B de %Y")
        Actual_Date_and_Time = datetime.datetime.now(tz).strftime("%d/%m/%Y %H:%M:%S")
        image_path = os.path.join(BASE_DIR, 'cotizador_autos', 'static', 'satlán.png')

        # Agregando contenido al PDF
        pdf.setFont("Helvetica", 9)
        pdf.drawString(480, 820, fecha_actual)

        pdf.drawImage(image_path, x=50, y=750, width=127, height=67)

        pdf.setFont("Helvetica-Bold", 12)

        pdf.drawString(222, 775, "OFERTA DEL SEGURO DE AUTOMOTORES")

        pdf.setFont("Helvetica", 9)

        pdf.drawString(25, 745, "Presentamos oferta individual del seguro de automotores a nombre de ")
        Solicitante_Ma = Solicitante.upper()
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(309, 745, Solicitante_Ma + ":")

        pdf.setFont("Helvetica", 9)

        cat = Modelos.objects.get(modelo=Modelo).clase
        tip = Modelos.objects.get(modelo=Modelo).tipo

        if (cat == 'A') or (cat == 'B' and tip != 'MICROBÚS' and tip != 'PICKUP'):
            rango = ''
            leyenda_de_rango = ''
            if cat == 'A':
                categoría = 'SEDÁN O HATCHBACK'
            elif cat =='B':
                categoría = 'CAMIONETA O SUV'
            grupo = 1
            uso = 'FAMILIAR Y/O PERSONAL'
            ded = Decimal(0.02)
            tf1 = Decimal(0.055)
            tf2 = Decimal(0.01)
            tf3 = Decimal(0.005)
            tf4 = Decimal(0.01)
            descuento_RC = Decimal(0.54678)
            descuento_2 = f"{descuento_RC * 100:.0f}%"
        elif cat == 'B' and tip == 'PICKUP':
            rango = ''
            leyenda_de_rango = ''
            categoría = 'PICKUP'
            grupo = 1
            uso = 'PERSONAL O COMERCIAL'
            ded = Decimal(0.02)
            tf1 = Decimal(0.055)
            tf2 = Decimal(0.01)
            tf3 = Decimal(0.005)
            tf4 = Decimal(0.01)
            descuento_RC = Decimal(0.54678)
            descuento_2 = f"{descuento_RC * 100:.0f}%"
        elif cat == 'B' and tip == 'MICROBÚS':
            rango = ''
            leyenda_de_rango = ''
            categoría = 'MICROBÚS'
            grupo = 2
            uso = 'COMERCIAL'
            ded = Decimal(0.03)
            tf1 = Decimal(0.0605)
            tf2 = Decimal(0.011)
            tf3 = Decimal(0.0055)
            tf4 = Decimal(0.0175)
            descuento_RC = Decimal(0.3)
            descuento_2 = f"{descuento_RC * 100:.0f}%"
        else:
            rango = 'CAPACIDAD:'
            leyenda_de_rango = '*HASTA 8 TONELADAS'
            categoría = 'CAMIÓN'
            grupo = 3
            uso = 'COMERCIAL'
            ded = Decimal(0.04)
            tf1 = Decimal(0.0605)
            tf2 = Decimal(0.013)
            tf3 = Decimal(0.0065)
            tf4 = Decimal(0.0175)
            descuento_RC = Decimal(0.3)
            descuento_2 = f"{descuento_RC * 100:.0f}%"
        Dedu = Decimal(ded) * Decimal(Suma)

        if Dedu > 150:
            Dedu = "{:,.2f}".format(Decimal(Dedu))
        else:
            Dedu = 150
            Dedu = "{:,.2f}".format(Decimal(Dedu))

        #if S_Blind == "" or S_Blind == "$" or S_Blind == "undefined" or Blind == "No":
            #Bld = "N/A"
        #else:
            #Bl = "{:,.2f}".format(float(S_Blind))
            #Bld = "$" + Bl

        altura_suma = 720
        altura_uso = 707
        altura_categoría = 694
        altura_marca = 720
        altura_modelo = 720
        altura_año = 707
        altura_placa = 694
        altura_agencia = 707
        altura_rango = 694

        pdf.drawString(30, altura_suma, "SUMA ASEGURADA:")
        pdf.drawString(30, altura_uso, "USO:")
        pdf.drawString(30, altura_categoría, "CATEGORÍA:")
        pdf.drawString(402, altura_marca, "MODELO:")
        pdf.drawString(248, altura_modelo, "MARCA:")
        pdf.drawString(248, altura_año, "AÑO:")
        pdf.drawString(248, altura_placa, "PLACA:")
        pdf.drawString(402, altura_agencia, "AGENCIA:")
        pdf.drawString(402, altura_rango, rango)

        #SUMA ASEGURADA
        SumaAsegurada = "{:,.2f}".format(float(Suma))
        SumaA = "$" + SumaAsegurada
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(122, altura_suma - 2, 120, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(124, altura_suma, "$" + SumaAsegurada)
        #USO DEL VEHÍCULO
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(122, altura_uso - 2, 120, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(124, altura_uso, uso)
        #CATEGORÍA
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(122, altura_categoría - 2, 120, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(124, altura_categoría, categoría)
        #MARCA
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(293, altura_marca - 2, 105, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(295, altura_marca, Marca)
        #AÑO
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(293, altura_año - 2, 105, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(295, altura_año, Año_F)
        #PLACA
        placa_mayus = Placa.upper()
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(293, altura_placa - 2, 105, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(295, altura_placa, placa_mayus)
        #MODELO
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(462, altura_modelo - 2, 108, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(464, altura_modelo, Modelo)
        #AGENCIA
        Agencia_mayus = Ag.upper()
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(462, altura_agencia - 2, 108, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(464, altura_agencia, Agencia_mayus)
        #CAPACIDAD
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(462, 692, 108, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(464, altura_rango, leyenda_de_rango)
        #ENCABEZADO1
        pdf.setFillColorRGB(0.89, 0.12, 0.19)
        pdf.rect(30, 652, 535, 28, fill=True, stroke=False)

        pdf.setFillColorRGB(1, 1, 1)
        pdf.setFont("Helvetica-Bold", 9)

        pdf.drawString(34, 662, "RIESGOS CUBIERTOS / PLANES:")
        pdf.drawString(202, 662, "FULL COVER")
        pdf.drawString(314, 662, "PLUS+")
        pdf.drawString(400, 662, "BÁSICO")
        pdf.drawString(465, 667, "RESPONSABILIDAD")
        pdf.drawString(498, 657, "CIVIL")
        #DAÑO Y ROBO
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.setStrokeColorRGB(0.65, 0.65, 0.65)
        pdf.rect(30, 638, 153, 12, fill=False, stroke=True)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(32, 640, "Daños y Robo al Vehículo")
        #RANGOS DE AÑOS
        current_year = datetime.datetime.now().year
        rango_FC1 = [str(year) for year in range(current_year + 1, current_year - 11, -1)]
        rango_FC2 = [str(year) for year in range(current_year + 1, current_year - 11, -1)]

        rango_PlB1 = [str(year) for year in range(current_year + 1, current_year - 16, -1)]
        rango_PlB2 = [str(year) for year in range(current_year + 1, current_year - 16, -1)]

        factor_añobisiesto = calcular_variable(current_year)

        #DAÑO Y ROBO - FULL COVER
        pdf.rect(183, 638, 100, 12, fill=False, stroke=True)

        if tip == 'PICKUP':
            LlantaR = Decimal(30)
        elif tip == 'MICROBUS' or tip == 'CAMIÓN':
            LlantaR = Decimal(40)
        else:
            LlantaR = Decimal(0)

        if (str(Año_F) in rango_FC1) and Ag == "Sí" and grupo == 1:
            SumaFC = SumaA
            Dedu_FC = "$" + Dedu
            DeducibleFC1 = "Ahorro del 100%"
            DeducibleFC2 = "del Deducible"
            RBienesyPersonas_FC = "$12,000.00"
            RExcesoFC = "$50,000.00"
            GMVariasFC = "$10,000.00"
            GFunerariosFC = "$2,000.00"
            LímiteFC1 = "Centroámerica,"
            LímiteFC2 = "incluyendo México,"
            LímiteFC3 = "Panamá y Belice"
            MAConductorFC = "$10,000 / $5,000"
            IConductorFC = "$10,000.00"
            AsistenciaFC = "Incluido"
            DepFC = "Sin depreciación"
            AutoFC = "1 evento / $150.00"
            Taxi_FC = "Ilimitado / $50.00"
            Renta_FC = "Incluido"
            ConductorFC = "24 eventos al año"
            MinoríaFC = "Incluido"
            DañosFC = "Incluido"
            Gr_FC = "$200.00 / $1,500.00"
            LegalesFC = "$1,500.00"
            PFC = "10%"
            RTFC_1 = "Primer evento gratis"
            RTFC_2 = "(10% de participación"
            RTFC_3 = "de la pérdida ajustada)"
            Fq_FC = "$100.00"
            LlR_FC = "Incluido"
            SelecFC = "FULL COVER"
            StrokeFC = True

            descuentosFC1 = {}
            for year in rango_FC1:
                if current_year - 2 <= int(year) <= current_year + 1:
                    descuentosFC1[year] = Decimal(0.55)
                    descuento_1 = f"{descuentosFC1[year] * 100:.0f}%"
                    #código = "A1"
                elif current_year - 6 <= int(year) <= current_year - 3:
                    descuentosFC1[year] = Decimal(0.53)
                    descuento_1 = f"{descuentosFC1[year] * 100:.0f}%"
                    #código = "B1"
                elif current_year - 10 <= int(year) <= current_year - 7:
                    descuentosFC1[year] = Decimal(0.50)
                    descuento_1 = f"{descuentosFC1[year] * 100:.0f}%"
                    #código = "C1"
                else:
                    descuentosFC1[year] = Decimal(0.40)
                    descuento_1 = f"{descuentosFC1[year] * 100:.0f}%"
                    #código = "D1"

            if "afp" in Solicitante.lower():
                descuento_FC1 = Decimal(0.56)
                descuento_1 = f"{descuento_FC1 * 100:.0f}%"

            else:
                descuento_FC1 = Decimal(descuentosFC1[Año_F])
                descuento_1 = f"{descuento_FC1 * 100:.0f}%"

            #if S_Blind == "" or S_Blind == "$" or S_Blind == "undefined" or Blind == "No":
            SumaP = Decimal(Suma)
            PrimaFC1 = Decimal(SumaP) * Decimal(tf1) * Decimal(factor_añobisiesto)
            PrimaFC2 = Decimal(12000) * Decimal(tf2) * Decimal(factor_añobisiesto)
            PrimaFC3 = Decimal(12000) * Decimal(tf3) * Decimal(factor_añobisiesto)
            PrimaFC4 = Decimal(10000) * Decimal(tf4) * Decimal(factor_añobisiesto)
            PrimaTotalFC = (Decimal(PrimaFC1) + Decimal(PrimaFC2) + Decimal(PrimaFC3) + Decimal(PrimaFC4))
            PrimaFC = Decimal(PrimaTotalFC) - (Decimal(PrimaTotalFC) * Decimal(descuento_FC1))
            PrimaFC = Decimal(PrimaFC) + Decimal(LlantaR)
            #else:
                #SumaP = float(Suma) + float(S_Blind)
                #PrimaFC1 = (Decimal(SumaP) * Decimal(tf1)) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaFC2 = (Decimal(12000) + Decimal(S_Blind)) * Decimal(tf2) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaFC3 = (Decimal(12000)) * Decimal(tf3) * Decimal(factor_añobisiesto)
                #PrimaFC4 = (Decimal(10000)) * Decimal(tf4) * Decimal(factor_añobisiesto)
                #PrimaTotalFC = (PrimaFC1 + PrimaFC2 + PrimaFC3 + PrimaFC4)
                #PrimaFC = PrimaTotalFC - (PrimaTotalFC * Decimal(descuento_FC1))

            Prima_FC = "{:,.2f}".format(Decimal(PrimaFC))
            Prima_FC = "$" + Prima_FC

            #LlantaRepuesto_FC = Llanta

            IVA_Total = (Decimal(PrimaFC)) * Decimal(0.13)

            IVA_TotalFC = "{:,.2f}".format(Decimal(IVA_Total))
            IVA_TotalFC = "$" + IVA_TotalFC

            Prima_Total = Decimal(PrimaFC) + Decimal(IVA_Total)

            Prima_TotalFC = "{:,.2f}".format(Decimal(Prima_Total))
            Prima_TotalFC = "$" + Prima_TotalFC

            Prima_Mensual = (Decimal(Prima_Total) * Decimal(1))/Decimal(12)

            Prima_MensualFC = "{:,.2f}".format(Decimal(Prima_Mensual))
            Prima_MensualFC = "$" + Prima_MensualFC


        elif (str(Año_F) in rango_FC2) and Ag == "No" and grupo == 1:
            SumaFC = SumaA
            Dedu_FC = "$" + Dedu
            DeducibleFC1 = "Ahorro del 100%"
            DeducibleFC2 = "del Deducible"
            RBienesyPersonas_FC = "$12,000.00"
            RExcesoFC = "$50,000.00"
            GMVariasFC = "$10,000.00"
            GFunerariosFC = "$2,000.00"
            LímiteFC1 = "Centroamérica,"
            LímiteFC2 = "incluyendo México,"
            LímiteFC3 = "Panamá y Belice"
            MAConductorFC = "$10,000 / $5,000"
            IConductorFC = "$10,000.00"
            AsistenciaFC = "Incluido"
            DepFC = "Sin depreciación"
            AutoFC = "1 evento / $150.00"
            Taxi_FC = "Ilimitado / $50.00"
            Renta_FC = "Incluido"
            ConductorFC = "24 eventos al año"
            MinoríaFC = "Incluido"
            DañosFC = "Incluido"
            Gr_FC = "$200.00 / $1,500.00"
            LegalesFC = "$1,500.00"
            PFC = "10%"
            RTFC_1 = "Primer evento gratis"
            RTFC_2 = "(10% de participación"
            RTFC_3 = "de la pérdida ajustada)"
            Fq_FC = "$100.00"
            LlR_FC = "Incluido"
            SelecFC = "FULL COVER"
            StrokeFC = True

            descuentosFC2 = {}
            for year in rango_FC2:
                if current_year - 2 <= int(year) <= current_year + 1:
                    descuentosFC2[year] = Decimal(0.53)
                    descuento_1 = f"{descuentosFC2[year] * 100:.0f}%"
                    #código = "A2"
                elif current_year - 6 <= int(year) <= current_year - 3:
                    descuentosFC2[year] = Decimal(0.51)
                    descuento_1 = f"{descuentosFC2[year] * 100:.0f}%"
                    #código = "B2"
                elif current_year - 10 <= int(year) <= current_year - 7:
                    descuentosFC2[year] = Decimal(0.48)
                    descuento_1 = f"{descuentosFC2[year] * 100:.0f}%"
                    #código = "C2"
                else:
                    descuentosFC2[year] = Decimal(0.38)
                    descuento_1 = f"{descuentosFC2[year] * 100:.0f}%"
                    #código = "D2"

            if "afp" in Solicitante.lower():
                descuento_FC2 = Decimal(0.56)
                descuento_1 = f"{descuento_FC2 * 100:.0f}%"
            else:
                descuento_FC2 = Decimal(descuentosFC2[Año_F])
                descuento_1 = f"{descuento_FC2 * 100:.0f}%"

            #if S_Blind == "" or S_Blind == "$" or S_Blind == "undefined" or Blind == "No":
            SumaP = float(Suma)
            PrimaFC1 = Decimal(SumaP) * Decimal(tf1) * Decimal(factor_añobisiesto)
            PrimaFC2 = Decimal(12000) * Decimal(tf2) * Decimal(factor_añobisiesto)
            PrimaFC3 = Decimal(12000) * Decimal(tf3) * Decimal(factor_añobisiesto)
            PrimaFC4 = Decimal(10000) * Decimal(tf4) * Decimal(factor_añobisiesto)
            PrimaTotalFC = (Decimal(PrimaFC1) + Decimal(PrimaFC2) + Decimal(PrimaFC3) + Decimal(PrimaFC4))
            PrimaFC = Decimal(PrimaTotalFC) - (Decimal(PrimaTotalFC) * Decimal(descuento_FC2))
            PrimaFC = Decimal(PrimaFC) + Decimal(LlantaR)
            #else:
                #SumaP = float(Suma) + float(S_Blind)
                #PrimaFC1 = (Decimal(SumaP) * Decimal(tf1)) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaFC2 = (Decimal(12000) + Decimal(S_Blind)) * Decimal(tf2) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaFC3 = (Decimal(12000)) * Decimal(tf3) * Decimal(factor_añobisiesto)
                #PrimaFC4 = (Decimal(10000)) * Decimal(tf4) * Decimal(factor_añobisiesto)
                #PrimaTotalFC = (PrimaFC1 + PrimaFC2 + PrimaFC3 + PrimaFC4)
                #PrimaFC = PrimaTotalFC - (PrimaTotalFC * Decimal(descuento_FC2))

            Prima_FC = "{:,.2f}".format(Decimal(PrimaFC))
            Prima_FC = "$" + Prima_FC

            #LlantaRepuesto_FC = Llanta

            IVA_Total = (Decimal(PrimaFC)) * Decimal(0.13)

            IVA_TotalFC = "{:,.2f}".format(Decimal(IVA_Total))
            IVA_TotalFC = "$" + IVA_TotalFC

            Prima_Total = Decimal(PrimaFC) + Decimal(IVA_Total)

            Prima_TotalFC = "{:,.2f}".format(Decimal(Prima_Total))
            Prima_TotalFC = "$" + Prima_TotalFC

            Prima_Mensual = (Decimal(Prima_Total) * Decimal(1))/Decimal(12)

            Prima_MensualFC = "{:,.2f}".format(Decimal(Prima_Mensual))
            Prima_MensualFC = "$" + Prima_MensualFC

        else:
            SumaFC = ""
            Dedu_FC = ""
            DeducibleFC1 = ""
            DeducibleFC2 = ""
            RBienesyPersonas_FC = ""
            RExcesoFC = ""
            GMVariasFC = ""
            GFunerariosFC = ""
            LímiteFC1 = ""
            LímiteFC2 = ""
            LímiteFC3 = ""
            MAConductorFC = ""
            IConductorFC = ""
            AsistenciaFC = ""
            DepFC = ""
            AutoFC = ""
            Taxi_FC = ""
            Renta_FC = ""
            ConductorFC = ""
            MinoríaFC = ""
            DañosFC = ""
            Gr_FC = ""
            LegalesFC = ""
            PFC = ""
            RTFC_1 = ""
            RTFC_2 = ""
            RTFC_3 = ""
            Fq_FC = ""
            LlR_FC = ""
            Prima_FC = ""
            IVA_TotalFC = ""
            Prima_TotalFC = ""
            Prima_MensualFC = ""
            SelecFC = ""
            StrokeFC = False
            descuento_1 = ""
            #código = ""

        ancho_texto1 = pdf.stringWidth(SumaFC, "Helvetica", 9)
        x_centro1 = 183 + (100 - ancho_texto1)/2
        pdf.drawString(x_centro1, 640, SumaFC)
        #DAÑO Y ROBO - Plus+
        pdf.rect(283, 638, 90, 12, fill=False, stroke=True)
        if (str(Año_F) in rango_PlB1) and Ag == "Sí":
            SumaPl = SumaA
            Dedu_Pl = "$" + Dedu
            if grupo == 1:
                DeduciblePl1 = "Primeros dos eventos"
            else:
                DeduciblePl1 = "      Primer evento"
            DeduciblePl2 = "sin Deducible"
            DeduciblePl3 = "(Ahorro del 50%"
            DeduciblePl4 = "del Deducible)"
            RBienesyPersonas_Pl = "$10,000.00"
            RExcesoPl = "$35,000.00"
            GMVariasPl = "$10,000.00"
            GFunerariosPl = "$2,000.00"
            LímitePl1 = "Centroamérica,"
            LímitePl2 = "incluyendo México,"
            LímitePl3 = "Panamá y Belice"
            if grupo == 1:
                MAConductorPl = "$10,000 / $5,000"
            else:
                MAConductorPl = " $5,000 / $2,500"
            if grupo == 1:
                IConductorPl = "$10,000.00"
            else:
                IConductorPl = " $5,000.00"
            AsistenciaPl = "Incluido"
            DepPl = "0.84% mensual"
            AutoPl = "1 evento / $150.00"
            Taxi_Pl = "Ilimitado / $50.00"
            Renta_Pl = "Incluido"
            ConductorPl = "15 eventos al año"
            MinoríaPl = "Incluido"
            DañosPl = "Incluido"
            Gr_Pl = "$200.00 / $1,500.00"
            LegalesPl = "$1,500.00"
            PPl = "10%"
            RTPl_1 = "10% de participación"
            RTPl_2 = "de la pérdida ajustada"
            if grupo == 1:
                Fq_Pl = "$100.00"
            else:
                Fq_Pl = "$200.00"
            LlR_Pl = "Incluido"
            SelecPl = "PLUS+"
            SelecB = "BÁSICO"
            StrokePlB = True

            SelecStringRC = 390
            SelectrectRC = 537

            descuentosPl1 = {}
            for year in rango_PlB1:
                if current_year - 2 <= int(year) <= current_year + 1:
                    if grupo == 1 or grupo == 3:
                        descuentosPl1[year] = Decimal(0.55)
                    else:
                        descuentosPl1[year] = Decimal(0.55) - Decimal(0.05)
                    descuento_1 = f"{descuentosPl1[year] * 100:.0f}%"
                    #código = "A1"
                elif current_year - 6 <= int(year) <= current_year - 3:
                    if grupo == 1 or grupo == 3:
                        descuentosPl1[year] = Decimal(0.53)
                    else:
                        descuentosPl1[year] = Decimal(0.53) - Decimal(0.05)
                    descuento_1 = f"{descuentosPl1[year] * 100:.0f}%"
                    #código = "B1"
                elif current_year - 10 <= int(year) <= current_year - 7:
                    if grupo == 1 or grupo == 3:
                        descuentosPl1[year] = Decimal(0.50)
                    else:
                        descuentosPl1[year] = Decimal(0.50) - Decimal(0.05)
                    descuento_1 = f"{descuentosPl1[year] * 100:.0f}%"
                    #código = "C1"
                else:
                    if grupo == 1 or grupo == 3:
                        descuentosPl1[year] = Decimal(0.40)
                    else:
                        descuentosPl1[year] = Decimal(0.40) - Decimal(0.05)
                    descuento_1 = f"{descuentosPl1[year] * 100:.0f}%"
                    #código = "D1"

            if "afp" in Solicitante.lower():
                descuento_Pl1 = Decimal(0.56)
                descuento_1 = f"{descuento_Pl1 * 100:.0f}%"
            else:
                descuento_Pl1 = Decimal(descuentosPl1[Año_F])
                descuento_1 = f"{descuento_Pl1 * 100:.0f}%"

            #if S_Blind == "" or S_Blind == "$" or S_Blind == "undefined" or Blind == "No":
            SumaP = Decimal(Suma)
            PrimaPl1 = Decimal(SumaP) * Decimal(tf1) * Decimal(factor_añobisiesto)
            PrimaPl2 = Decimal(10000) * Decimal(tf2) * Decimal(factor_añobisiesto)
            PrimaPl3 = Decimal(10000) * Decimal(tf3) * Decimal(factor_añobisiesto)
            PrimaPl4 = Decimal(10000) * Decimal(tf4) * Decimal(factor_añobisiesto)
            PrimaTotalPl = (Decimal(PrimaPl1) + Decimal(PrimaPl2) + Decimal(PrimaPl3) + Decimal(PrimaPl4))
            PrimaPl = Decimal(PrimaTotalPl) - (Decimal(PrimaTotalPl) * Decimal(descuento_Pl1))
            PrimaPl = Decimal(PrimaPl) + Decimal(LlantaR)
            #else:
                #SumaP = float(Suma) + float(S_Blind)
                #PrimaPlB1 = (Decimal(SumaP) * Decimal(tf1)) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaPlB2 = (Decimal(10000) + Decimal(S_Blind)) * Decimal(tf2) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaPlB3 = (Decimal(10000)) * Decimal(tf3) * Decimal(factor_añobisiesto)
                #PrimaPlB4 = (Decimal(10000)) * Decimal(tf4) * Decimal(factor_añobisiesto)
                #PrimaTotalPlB = (PrimaPlB1 + PrimaPlB2 + PrimaPlB3 + PrimaPlB4)
                #PrimaPlB = PrimaTotalPlB - (PrimaTotalPlB * Decimal(descuento_PlB1))

            Prima_Pl = "{:,.2f}".format(Decimal(PrimaPl))
            Prima_Pl = "$" + Prima_Pl

            #LlantaRepuesto_PlB = Llanta

            IVA_Total = (Decimal(PrimaPl)) * Decimal(0.13)

            IVA_TotalPl = "{:,.2f}".format(Decimal(IVA_Total))
            IVA_TotalPl = "$" + IVA_TotalPl

            Prima_Total = Decimal(PrimaPl) + Decimal(IVA_Total)

            Prima_TotalPl = "{:,.2f}".format(Decimal(Prima_Total))
            Prima_TotalPl = "$" + Prima_TotalPl

            Prima_Mensual = (Decimal(Prima_Total) * Decimal(1))/Decimal(12)

            Prima_MensualPl = "{:,.2f}".format(Decimal(Prima_Mensual))
            Prima_MensualPl = "$" + Prima_MensualPl

        elif (str(Año_F) in rango_PlB2) and Ag == "No":
            SumaPl = SumaA
            Dedu_Pl = "$" + Dedu
            if grupo == 1:
                DeduciblePl1 = "Primeros dos eventos"
            else:
                DeduciblePl1 = "      Primer evento"
            DeduciblePl2 = "sin Deducible"
            DeduciblePl3 = "(Ahorro del 50%"
            DeduciblePl4 = "del Deducible)"
            RBienesyPersonas_Pl = "$10,000.00"
            RExcesoPl = "$35,000.00"
            GMVariasPl = "$10,000.00"
            GFunerariosPl = "$2,000.00"
            LímitePl1 = "Centroamérica,"
            LímitePl2 = "incluyendo México,"
            LímitePl3 = "Panamá y Belice"
            if grupo == 1:
                MAConductorPl = "$10,000 / $5,000"
            else:
                MAConductorPl = " $5,000 / $2,500"
            if grupo == 1:
                IConductorPl = "$10,000.00"
            else:
                IConductorPl = " $5,000.00"
            AsistenciaPl = "Incluido"
            DepPl = "0.84% mensual"
            AutoPl = "1 evento / $150.00"
            Taxi_Pl = "Ilimitado / $50.00"
            Renta_Pl = "Incluido"
            ConductorPl = "15 eventos al año"
            MinoríaPl = "Incluido"
            DañosPl = "Incluido"
            Gr_Pl = "$200.00 / $1,500.00"
            LegalesPl = "$1,500.00"
            PPl = "10%"
            RTPl_1 = "10% de participación"
            RTPl_2 = "de la pérdida ajustada"
            Fq_Pl = "$100.00"
            if grupo == 1:
                Fq_Pl = "$100.00"
            else:
                Fq_Pl = "$200.00"
            LlR_Pl = "Incluido"
            SelecPl = "PLUS+"
            SelecB = "BÁSICO"
            StrokePlB = True

            descuentosPl2 = {}
            for year in rango_PlB2:
                if current_year - 2 <= int(year) <= current_year + 1:
                    if grupo == 1 or grupo == 3:
                        descuentosPl2[year] = Decimal(0.53)
                    else:
                        descuentosPl2[year] = Decimal(0.53) - Decimal(0.05)
                    descuento_1 = f"{descuentosPl2[year] * 100:.0f}%"
                    #código = "A2"
                elif current_year - 6 <= int(year) <= current_year - 3:
                    if grupo == 1 or grupo == 3:
                        descuentosPl2[year] = Decimal(0.51)
                    else:
                        descuentosPl2[year] = Decimal(0.51) - Decimal(0.05)
                    descuento_1 = f"{descuentosPl2[year] * 100:.0f}%"
                    #código = "B2"
                elif current_year - 10 <= int(year) <= current_year - 7:
                    if grupo == 1 or grupo == 3:
                        descuentosPl2[year] = Decimal(0.48)
                    else:
                        descuentosPl2[year] = Decimal(0.48) - Decimal(0.05)
                    descuento_1 = f"{descuentosPl2[year] * 100:.0f}%"
                    #código = "C2"
                else:
                    if grupo == 1 or grupo == 3:
                        descuentosPl2[year] = Decimal(0.38)
                    else:
                        descuentosPl2[year] = Decimal(0.38) - Decimal(0.05)
                    descuento_1 = f"{descuentosPl2[year] * 100:.0f}%"
                    #código = "D2"

            if "afp" in Solicitante.lower():
                descuento_Pl2 = Decimal(0.56)
                descuento_1 = f"{descuento_Pl2 * 100:.0f}%"
            else:
                descuento_Pl2 = Decimal(descuentosPl2[Año_F])
                descuento_1 = f"{descuento_Pl2 * 100:.0f}%"

            #if S_Blind == "" or S_Blind == "$" or S_Blind == "undefined" or Blind == "No":
            SumaP = Decimal(Suma)
            PrimaPl1 = Decimal(SumaP) * Decimal(tf1) * Decimal(factor_añobisiesto)
            PrimaPl2 = Decimal(10000) * Decimal(tf2) * Decimal(factor_añobisiesto)
            PrimaPl3 = Decimal(10000) * Decimal(tf3) * Decimal(factor_añobisiesto)
            PrimaPl4 = Decimal(10000) * Decimal(tf4) * Decimal(factor_añobisiesto)
            PrimaTotalPl = (Decimal(PrimaPl1) + Decimal(PrimaPl2) + Decimal(PrimaPl3) + Decimal(PrimaPl4))
            PrimaPl = Decimal(PrimaTotalPl) - (Decimal(PrimaTotalPl) * Decimal(descuento_Pl2))
            PrimaPl = Decimal(PrimaPl) + Decimal(LlantaR)
            #else:
                #SumaP = float(Suma) + float(S_Blind)
                #PrimaPlB1 = (Decimal(SumaP) * Decimal(tf1)) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaPlB2 = (Decimal(10000) + Decimal(S_Blind)) * Decimal(tf2) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaPlB3 = (Decimal(10000)) * Decimal(tf3) * Decimal(factor_añobisiesto)
                #PrimaPlB4 = (Decimal(10000)) * Decimal(tf4) * Decimal(factor_añobisiesto)
                #PrimaTotalPlB = (PrimaPlB1 + PrimaPlB2 + PrimaPlB3 + PrimaPlB4)
                #PrimaPlB = PrimaTotalPlB - (PrimaTotalPlB * Decimal(descuento_PlB2))

            Prima_Pl = "{:,.2f}".format(Decimal(PrimaPl))
            Prima_Pl = "$" + Prima_Pl

            #LlantaRepuesto_PlB = Llanta

            IVA_Total = (Decimal(PrimaPl)) * Decimal(0.13)

            IVA_TotalPl = "{:,.2f}".format(Decimal(IVA_Total))
            IVA_TotalPl = "$" + IVA_TotalPl

            Prima_Total = Decimal(PrimaPl) + Decimal(IVA_Total)

            Prima_TotalPl = "{:,.2f}".format(Decimal(Prima_Total))
            Prima_TotalPl = "$" + Prima_TotalPl

            Prima_Mensual = (Decimal(Prima_Total) * Decimal(1))/Decimal(12)

            Prima_MensualPl = "{:,.2f}".format(Decimal(Prima_Mensual))
            Prima_MensualPl = "$" + Prima_MensualPl

        else:
            SumaPl = ""
            Dedu_Pl = ""
            DeduciblePl1 = ""
            DeduciblePl2 = ""
            DeduciblePl3 = ""
            DeduciblePl4 = ""
            RBienesyPersonas_Pl = ""
            RExcesoPl = ""
            GMVariasPl = ""
            GFunerariosPl = ""
            LímitePl1 = ""
            LímitePl2 = ""
            LímitePl3 = ""
            MAConductorPl = ""
            IConductorPl = ""
            AsistenciaPl = ""
            DepPl = ""
            AutoPl = ""
            Taxi_Pl = ""
            Renta_Pl = ""
            ConductorPl = ""
            MinoríaPl = ""
            DañosPl = ""
            Gr_Pl = ""
            LegalesPl = ""
            PPl = ""
            RTPl_1 = ""
            RTPl_2 = ""
            Fq_Pl = ""
            LlR_Pl = ""
            Prima_Pl = ""
            IVA_TotalPl = ""
            Prima_TotalPl = ""
            Prima_MensualPl = ""
            SelecPl = ""
            SelecB = ""
            StrokePlB = False
            descuento_1 = ""
            #código = ""

        ancho_texto2 = pdf.stringWidth(SumaPl, "Helvetica", 9)
        x_centro2 = 283 + (90 - ancho_texto2)/2
        pdf.drawString(x_centro2, 640, SumaPl)
        #DAÑO Y ROBO - BÁSICO
        pdf.rect(373, 638, 88, 12, fill=False, stroke=True)
        if (str(Año_F) in rango_PlB1) and Ag == "Sí":
            SumaB = SumaA
            Dedu_B = "$" + Dedu
            DeducibleB1 = "Primer evento"
            DeducibleB2 = "sin Deducible"
            DeducibleB3 = "(Participación del"
            DeducibleB4 = "100% del Deducible)"
            RBienesyPersonas_B = "$6,000.00"
            RExcesoB = "$25,000.00"
            GMVariasB = "$5,000.00"
            GFunerariosB = "$2,000.00"
            LímiteB1 = "Centroamérica,"
            LímiteB2 = "incluyendo México,"
            LímiteB3 = "Panamá y Belice"
            if grupo == 1:
                MAConductorB = "$5,000 / $2,500"
            else:
                MAConductorB = "         N/A"
            if grupo == 1:
                IConductorB = "$5,000.00"
            else:
                IConductorB = "     N/A"
            AsistenciaB = "Incluido"
            DepB = "0.84% mensual"
            AutoB = "1 evento / $150.00"
            Taxi_B = "Ilimitado / $50.00"
            Renta_B = "Incluido"
            ConductorB = "12 eventos al año"
            MinoríaB = "Incluido"
            DañosB = "Incluido"
            Gr_B = "$200.00 / $1,500.00"
            LegalesB = "$1,500.00"
            PB = "10%"
            RTB_1 = "10% de participación"
            RTB_2 = "de la pérdida ajustada"
            Fq_B = "$100.00"
            LlR_B = "Incluido"
            SelecPl = "PLUS+"
            SelecB = "BÁSICO"
            StrokePlB = True

            descuentosB1 = {}
            for year in rango_PlB1:
                if current_year - 2 <= int(year) <= current_year + 1:
                    if grupo == 1 or grupo == 3:
                        descuentosB1[year] = Decimal(0.55)
                    else:
                        descuentosB1[year] = Decimal(0.55) - Decimal(0.05)
                    descuento_1 = f"{descuentosB1[year] * 100:.0f}%"
                    #código = "A1"
                elif current_year - 6 <= int(year) <= current_year - 3:
                    if grupo == 1 or grupo == 3:
                        descuentosB1[year] = Decimal(0.53)
                    else:
                        descuentosB1[year] = Decimal(0.53) - Decimal(0.05)
                    descuento_1 = f"{descuentosB1[year] * 100:.0f}%"
                    #código = "B1"
                elif current_year - 10 <= int(year) <= current_year - 7:
                    if grupo == 1 or grupo == 3:
                        descuentosB1[year] = Decimal(0.50)
                    else:
                        descuentosB1[year] = Decimal(0.50) - Decimal(0.05)
                    descuento_1 = f"{descuentosB1[year] * 100:.0f}%"
                    #código = "C1"
                else:
                    if grupo == 1 or grupo == 3:
                        descuentosB1[year] = Decimal(0.40)
                    else:
                        descuentosB1[year] = Decimal(0.40) - Decimal(0.05)
                    descuento_1 = f"{descuentosB1[year] * 100:.0f}%"
                    #código = "D1"

            if "afp" in Solicitante.lower():
                descuento_B1 = Decimal(0.56)
                descuento_1 = f"{descuento_B1 * 100:.0f}%"
            else:
                descuento_B1 = Decimal(descuentosB1[Año_F])
                descuento_1 = f"{descuento_B1 * 100:.0f}%"

            #if S_Blind == "" or S_Blind == "$" or S_Blind == "undefined" or Blind == "No":
            SumaP = Decimal(Suma)
            PrimaB1 = Decimal(SumaP) * Decimal(tf1) * Decimal(factor_añobisiesto)
            PrimaB2 = Decimal(6000) * Decimal(tf2) * Decimal(factor_añobisiesto)
            PrimaB3 = Decimal(6000) * Decimal(tf3) * Decimal(factor_añobisiesto)
            PrimaB4 = Decimal(5000) * Decimal(tf4) * Decimal(factor_añobisiesto)
            PrimaTotalB = (Decimal(PrimaB1) + Decimal(PrimaB2) + Decimal(PrimaB3) + Decimal(PrimaB4))
            PrimaB = Decimal(PrimaTotalB) - (Decimal(PrimaTotalB) * Decimal(descuento_B1))
            PrimaB = Decimal(PrimaB) + Decimal(LlantaR)
            #else:
                #SumaP = float(Suma) + float(S_Blind)
                #PrimaB1 = (Decimal(SumaP) * Decimal(tf1)) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaB2 = (Decimal(6000) + Decimal(S_Blind)) * Decimal(tf2) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaB3 = (Decimal(6000)) * Decimal(tf3) * Decimal(factor_añobisiesto)
                #PrimaB4 = (Decimal(5000)) * Decimal(tf4) * Decimal(factor_añobisiesto)
                #PrimaTotalB = (PrimaB1 + PrimaB2 + PrimaB3 + PrimaB4)
                #PrimaB = PrimaTotalB - (PrimaTotalB * Decimal(descuento_B1))

            Prima_B = "{:,.2f}".format(Decimal(PrimaB))
            Prima_B = "$" + Prima_B

            #LlantaRepuesto_B = Llanta

            IVA_Total = (Decimal(PrimaB)) * Decimal(0.13)

            IVA_TotalB = "{:,.2f}".format(Decimal(IVA_Total))
            IVA_TotalB = "$" + IVA_TotalB

            Prima_Total = Decimal(PrimaB) + Decimal(IVA_Total)

            Prima_TotalB = "{:,.2f}".format(Decimal(Prima_Total))
            Prima_TotalB = "$" + Prima_TotalB

            Prima_Mensual = (Decimal(Prima_Total) * Decimal(1))/Decimal(12)

            Prima_MensualB = "{:,.2f}".format(Decimal(Prima_Mensual))
            Prima_MensualB = "$" + Prima_MensualB

        elif (str(Año_F) in rango_PlB2) and Ag == "No":
            SumaB = SumaA
            Dedu_B = "$" + Dedu
            DeducibleB1 = "Primer evento"
            DeducibleB2 = "sin Deducible"
            DeducibleB3 = "(Participación del"
            DeducibleB4 = "100% del Deducible)"
            RBienesyPersonas_B = "$6,000.00"
            RExcesoB = "$25,000.00"
            GMVariasB = "$5,000.00"
            GFunerariosB = "$2,000.00"
            LímiteB1 = "Centroamérica,"
            LímiteB2 = "incluyendo México,"
            LímiteB3 = "Panamá y Belice"
            if grupo == 1:
                MAConductorB = "$5,000 / $2,500"
            else:
                MAConductorB = "         N/A"
            if grupo == 1:
                IConductorB = "$5,000.00"
            else:
                IConductorB = "     N/A"
            AsistenciaB = "Incluido"
            DepB = "0.84% mensual"
            AutoB = "1 evento / $150.00"
            Taxi_B = "Ilimitado / $50.00"
            Renta_B = "Incluido"
            ConductorB = "12 eventos al año"
            MinoríaB = "Incluido"
            DañosB = "Incluido"
            Gr_B = "$200.00 / $1,500.00"
            LegalesB = "$1,500.00"
            PB = "10%"
            RTB_1 = "10% de participación"
            RTB_2 = "de la pérdida ajustada"
            Fq_B = "$100.00"
            LlR_B = "Incluido"
            SelecPl = "PLUS+"
            SelecB = "BÁSICO"
            StrokePlB = True

            descuentosB2 = {}
            for year in rango_PlB2:
                if current_year - 2 <= int(year) <= current_year + 1:
                    if grupo == 1 or grupo == 3:
                        descuentosB2[year] = Decimal(0.53)
                    else:
                        descuentosB2[year] = Decimal(0.53) - Decimal(0.05)
                    descuento_1 = f"{descuentosB2[year] * 100:.0f}%"
                    #código = "A2"
                elif current_year - 6 <= int(year) <= current_year - 3:
                    if grupo == 1 or grupo == 3:
                        descuentosB2[year] = Decimal(0.51)
                    else:
                        descuentosB2[year] = Decimal(0.51) - Decimal(0.05)
                    descuento_1 = f"{descuentosB2[year] * 100:.0f}%"
                    #código = "B2"
                elif current_year - 10 <= int(year) <= current_year - 7:
                    if grupo == 1 or grupo == 3:
                        descuentosB2[year] = Decimal(0.48)
                    else:
                        descuentosB2[year] = Decimal(0.48) - Decimal(0.05)
                    descuento_1 = f"{descuentosB2[year] * 100:.0f}%"
                    #código = "C2"
                else:
                    if grupo == 1 or grupo == 3:
                        descuentosB2[year] = Decimal(0.38)
                    else:
                        descuentosB2[year] = Decimal(0.38) - Decimal(0.05)
                    descuento_1 = f"{descuentosB2[year] * 100:.0f}%"
                    #código = "D2"

            if "afp" in Solicitante.lower():
                descuento_B2 = Decimal(0.56)
                descuento_1 = f"{descuento_B2 * 100:.0f}%"
            else:
                descuento_B2 = Decimal(descuentosB2[Año_F])
                descuento_1 = f"{descuento_B2 * 100:.0f}%"

            #if S_Blind == "" or S_Blind == "$" or S_Blind == "undefined" or Blind == "No":
            SumaP = Decimal(Suma)
            PrimaB1 = Decimal(SumaP) * Decimal(tf1) * Decimal(factor_añobisiesto)
            PrimaB2 = Decimal(6000) * Decimal(tf2) * Decimal(factor_añobisiesto)
            PrimaB3 = Decimal(6000) * Decimal(tf3) * Decimal(factor_añobisiesto)
            PrimaB4 = Decimal(5000) * Decimal(tf4) * Decimal(factor_añobisiesto)
            PrimaTotalB = (Decimal(PrimaB1) + Decimal(PrimaB2) + Decimal(PrimaB3) + Decimal(PrimaB4))
            PrimaB = Decimal(PrimaTotalB) - (Decimal(PrimaTotalB) * Decimal(descuento_B2))
            PrimaB = Decimal(PrimaB) + Decimal(LlantaR)
            #else:
                #SumaP = float(Suma) + float(S_Blind)
                #PrimaB1 = (Decimal(SumaP) * Decimal(0.0550090561502465)) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaB2 = (Decimal(6000) + Decimal(S_Blind)) * Decimal(0.0100018112300493) * Decimal(1.5) * Decimal(factor_añobisiesto)
                #PrimaB3 = (Decimal(6000)) * Decimal(0.00500090561502464) * Decimal(factor_añobisiesto)
                #PrimaB4 = (Decimal(5000)) * Decimal(0.0100018112300493) * Decimal(factor_añobisiesto)
                #PrimaTotalB = (PrimaB1 + PrimaB2 + PrimaB3 + PrimaB4)
                #PrimaB = PrimaTotalB - (PrimaTotalB * Decimal(descuento_B2))

            Prima_B = "{:,.2f}".format(Decimal(PrimaB))
            Prima_B = "$" + Prima_B

            #LlantaRepuesto_B = Llanta

            IVA_Total = (Decimal(PrimaB)) * Decimal(0.13)

            IVA_TotalB = "{:,.2f}".format(Decimal(IVA_Total))
            IVA_TotalB = "$" + IVA_TotalB

            Prima_Total = Decimal(PrimaB) + Decimal(IVA_Total)

            Prima_TotalB = "{:,.2f}".format(Decimal(Prima_Total))
            Prima_TotalB = "$" + Prima_TotalB

            Prima_Mensual = (Decimal(Prima_Total) * Decimal(1))/Decimal(12)

            Prima_MensualB = "{:,.2f}".format(Decimal(Prima_Mensual))
            Prima_MensualB = "$" + Prima_MensualB
        else:
            SumaB = ""
            Dedu_B = ""
            DeducibleB1 = ""
            DeducibleB2 = ""
            DeducibleB3 = ""
            DeducibleB4 = ""
            RBienesyPersonas_B = ""
            RExcesoB = ""
            GMVariasB = ""
            GFunerariosB = ""
            LímiteB1 = ""
            LímiteB2 = ""
            LímiteB3 = ""
            MAConductorB = ""
            IConductorB = ""
            AsistenciaB = ""
            DepB = ""
            AutoB = ""
            Taxi_B = ""
            Renta_B = ""
            ConductorB = ""
            MinoríaB = ""
            DañosB = ""
            Gr_B = ""
            LegalesB = ""
            PB = ""
            RTB_1 = ""
            RTB_2 = ""
            Fq_B = ""
            LlR_B = ""
            Prima_B = ""
            IVA_TotalB = ""
            Prima_TotalB = ""
            Prima_MensualB = ""
            SelecPl = ""
            SelecB = ""
            StrokePlB = False
            descuento_1 = ""
            #código = ""


        ancho_texto3 = pdf.stringWidth(SumaB, "Helvetica", 9)
        x_centro3 = 373 + (88 - ancho_texto3)/2
        pdf.drawString(x_centro3, 640, SumaB)
        #DAÑO Y ROBO - RESP. CIVIL
        pdf.rect(461, 638, 104, 12, fill=False, stroke=True)
        pdf.drawString(502, 640, "N/A")
        #DEDUCIBLE
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.setStrokeColorRGB(0.65, 0.65, 0.65)
        pdf.rect(30, 626, 153, 12, fill=False, stroke=True)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(32, 628, "Deducible")
        #DEDUCIBLE FC
        ancho_textodedu = pdf.stringWidth(Dedu_FC, "Helvetica", 9)
        x_centrodedu = 183 + (100 - ancho_textodedu)/2
        pdf.rect(183, 626, 100, 12, fill=False, stroke=True)
        pdf.drawString(x_centrodedu, 628, Dedu_FC)
        #DEDUCIBLE Plus
        ancho_textodedu2 = pdf.stringWidth(Dedu_Pl, "Helvetica", 9)
        x_centrodedu2 = 283 + (90 - ancho_textodedu2)/2
        pdf.rect(283, 626, 90, 12, fill=False, stroke=True)
        pdf.drawString(x_centrodedu2, 628, Dedu_Pl)
        #DEDUCIBLE B
        ancho_textodedu3 = pdf.stringWidth(Dedu_B, "Helvetica", 9)
        x_centrodedu3 = 373 + (88 - ancho_textodedu3)/2
        pdf.rect(373, 626, 88, 12, fill=False, stroke=True)
        pdf.drawString(x_centrodedu3, 628, Dedu_B)
        #DEDUCIBLE RC
        pdf.rect(461, 626, 104, 12, fill=False, stroke=True)
        pdf.drawString(502, 628, "N/A")
        #CARACTERÍSTICAS DEL DEDUCIBLE
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.setStrokeColorRGB(0.65, 0.65, 0.65)
        pdf.rect(30, 585, 153, 41, fill=False, stroke=True)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(32, 607, "Características del Deducible (*)")
        #C.DEDUCIBLE - FC
        pdf.rect(183, 585, 100, 41, fill=False, stroke=True)
        pdf.setFont("Helvetica", 8)
        pdf.drawString(200, 607, DeducibleFC1)
        pdf.drawString(205, 598, DeducibleFC2)
        #C.DEDUCIBLE - Plus
        pdf.rect(283, 585, 90, 41, fill=False, stroke=True)
        pdf.drawString(290, 614, DeduciblePl1)
        pdf.drawString(304, 607, DeduciblePl2)
        pdf.setFont("Helvetica", 7)
        pdf.drawString(303, 599, DeduciblePl3)
        pdf.drawString(306, 592, DeduciblePl4)
        #C.DEDUCIBLE - B
        pdf.rect(373, 585, 88, 41, fill=False, stroke=True)
        pdf.setFont("Helvetica", 8)
        pdf.drawString(391, 614, DeducibleB1)
        pdf.drawString(393, 607, DeducibleB2)
        pdf.setFont("Helvetica", 7)
        pdf.drawString(388, 599, DeducibleB3)
        pdf.drawString(384, 592, DeducibleB4)
        #C. DEDUCIBLE - RESP. CIVIL
        pdf.rect(461, 585, 104, 41, fill=False, stroke=True)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(502, 605, "N/A")
        #PARTICIPACIÓN POR ROBO O HURTO
        pdf.rect(30, 562, 153, 23, fill=False, stroke=True)
        pdf.drawString(32, 575, "Participación por Robo o Hurto")
        pdf.drawString(32, 565, "(incluye llanta de repuesto).")
        #PARTICIPACIÓN POR ROBO O HURTO - FC
        pdf.rect(183, 562, 100, 23, fill=False, stroke=True)
        ancho_texto4 = pdf.stringWidth(PFC, "Helvetica", 9)
        x_centro4 = 183 + (100 - ancho_texto4)/2
        pdf.drawString(x_centro4, 570, PFC)
        #PARTICIPACIÓN POR ROBO O HURTO - Plus
        pdf.rect(283, 562, 90, 23, fill=False, stroke=True)
        ancho_texto5 = pdf.stringWidth(PPl, "Helvetica", 9)
        x_centro5 = 283 + (90 - ancho_texto5)/2
        pdf.drawString(x_centro5, 570, PPl)
        #PARTICIPACIÓN POR ROBO O HURTO - B
        pdf.rect(373, 562, 88, 23, fill=False, stroke=True)
        ancho_texto6 = pdf.stringWidth(PB, "Helvetica", 9)
        x_centro6 = 373 + (88 - ancho_texto6)/2
        pdf.drawString(x_centro6, 570, PB)
        #PARTICIPACIÓN POR ROBO O HURTO - RC
        pdf.rect(461, 562, 104, 23, fill=False, stroke=True)
        pdf.drawString(502, 570, "N/A")
        #RESP. BIENES
        pdf.rect(30, 550, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 553, "Responsabilidad Civil en Bienes")
        #RESP. BIENES FC
        pdf.rect(183, 550, 100, 12, fill=False, stroke=True)
        pdf.drawString(211, 553, RBienesyPersonas_FC)
        #RESP. BIENES Plus
        pdf.rect(283, 550, 90, 12, fill=False, stroke=True)
        pdf.drawString(306, 553, RBienesyPersonas_Pl)
        #RESP. BIENES B
        pdf.rect(373, 550, 88, 12, fill=False, stroke=True)
        pdf.drawString(399, 553, RBienesyPersonas_B)
        #RESP. BIENES RC
        pdf.rect(461, 550, 104, 12, fill=False, stroke=True)
        pdf.drawString(493, 553, "$6,000.00")
        #RESP. PERSONASV
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.setStrokeColorRGB(0.65, 0.65, 0.65)
        pdf.rect(30, 538, 153, 12, fill=False, stroke=True)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(32, 541, "Responsabilidad Civil en Personas")
        #RESP. PERSONASV FC
        pdf.rect(183, 538, 100, 12, fill=False, stroke=True)
        pdf.drawString(211, 541, RBienesyPersonas_FC)
        #RESP. PERSONASV Plus
        pdf.rect(283, 538, 90, 12, fill=False, stroke=True)
        pdf.drawString(306, 541, RBienesyPersonas_Pl)
        #RESP. PERSONASV B
        pdf.rect(373, 538, 88, 12, fill=False, stroke=True)
        pdf.drawString(399, 541, RBienesyPersonas_B)
        #RESP. PERSONASV RC
        pdf.rect(461, 538, 104, 12, fill=False, stroke=True)
        pdf.drawString(493, 541, "$6,000.00")
        #RESP. EN EXCESO
        pdf.rect(30, 526, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 528, "Responsabilidad Civil en exceso")
        #RESP. EN EXCESO FC
        pdf.rect(183, 526, 100, 12, fill=False, stroke=True)
        pdf.drawString(212, 528, RExcesoFC)
        #RESP. EN EXCESO Plus
        pdf.rect(283, 526, 90, 12, fill=False, stroke=True)
        pdf.drawString(307, 528, RExcesoPl)
        #RESP. EN EXCESO B
        pdf.rect(373, 526, 88, 12, fill=False, stroke=True)
        pdf.drawString(397, 528, RExcesoB)
        #RESP. EN EXCESO RC
        pdf.rect(461, 526, 104, 12, fill=False, stroke=True)
        pdf.drawString(507, 528, "N/A")
        #GM - V
        pdf.rect(30, 514, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 516, "Gastos Médicos")
        #GM - VFC
        pdf.rect(183, 514, 100, 12, fill=False, stroke=True)
        pdf.drawString(212, 516, GMVariasFC)
        #GM - VPlus
        pdf.rect(283, 514, 90, 12, fill=False, stroke=True)
        pdf.drawString(307, 516, GMVariasPl)
        #GM - VB
        pdf.rect(373, 514, 88, 12, fill=False, stroke=True)
        pdf.drawString(399, 516, GMVariasB)
        #GM - VRC
        pdf.rect(461, 514, 104, 12, fill=False, stroke=True)
        pdf.drawString(507, 516, "N/A")
        #GF
        pdf.rect(30, 502, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 504, "Gastos Funerarios")
        #GF - FC
        pdf.rect(183, 502, 100, 12, fill=False, stroke=True)
        pdf.drawString(215, 504, GFunerariosFC)
        #GF - Plus
        pdf.rect(283, 502, 90, 12, fill=False, stroke=True)
        pdf.drawString(310, 504, GFunerariosPl)
        #GF - B
        pdf.rect(373, 502, 88, 12, fill=False, stroke=True)
        pdf.drawString(400, 504, GFunerariosB)
        #GF - RC
        pdf.rect(461, 502, 104, 12, fill=False, stroke=True)
        pdf.drawString(507, 504, "N/A")

        #ENCABEZADO2
        pdf.setFillColorRGB(0.89, 0.12, 0.19)
        pdf.rect(30, 480, 535, 19, fill=True, stroke=False)
        pdf.setFillColorRGB(1, 1, 1)
        pdf.setFont("Helvetica-Bold", 9)

        pdf.drawString(48, 486, "BENEFICIOS ADICIONALES:")

        #LÍMITE TERRITORIAL
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.setStrokeColorRGB(0.65, 0.65, 0.65)
        pdf.rect(30, 444, 153, 33, fill=False, stroke=True)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(32, 457, "Límite Territorial")
        #LÍMITE TERRITORIAL - FC
        pdf.rect(183, 444, 100, 33, fill=False, stroke=True)
        pdf.drawString(202, 466, LímiteFC1)
        pdf.drawString(194, 457, LímiteFC2)
        pdf.drawString(199, 447, LímiteFC3)
        #LÍMITE TERRITORIAL - Plus
        pdf.rect(283, 444, 90, 33, fill=False, stroke=True)
        pdf.drawString(298, 466, LímitePl1)
        pdf.drawString(291, 457, LímitePl2)
        pdf.drawString(296, 447, LímitePl3)
        #LÍMITE TERRITORIAL - B
        pdf.rect(373, 444, 88, 33, fill=False, stroke=True)
        pdf.drawString(387, 466, LímiteB1)
        pdf.drawString(379, 457, LímiteB2)
        pdf.drawString(385, 447, LímiteB3)
        #LÍMITE TERRITORIAL - RC
        pdf.rect(461, 444, 104, 33, fill=False, stroke=True)
        pdf.drawString(482, 466, "Centroamérica,")
        pdf.drawString(474, 457, "incluyendo México,")
        pdf.drawString(480, 447, "Panamá y Belice")

        #MUERTE EN ACCIDENTE CONDUCTOR
        pdf.rect(30, 419, 153, 25, fill=False, stroke=True)
        pdf.drawString(32, 434, "Muerte en Accidente de Tránsito")
        pdf.drawString(32, 424, "(Conductor / Ocupante)")
        #MUERTE EN ACCIDENTE CONDUCTOR - FC
        pdf.rect(183, 419, 100, 25, fill=False, stroke=True)
        pdf.drawString(200, 427, MAConductorFC)
        #MUERTE EN ACCIDENTE CONDUCTOR - Plus
        pdf.rect(283, 419, 90, 25, fill=False, stroke=True)
        pdf.drawString(295, 427, MAConductorPl)
        #MUERTE EN ACCIDENTE CONDUCTOR - B
        pdf.rect(373, 419, 88, 25, fill=False, stroke=True)
        pdf.drawString(386, 427, MAConductorB)
        #MUERTE EN ACCIDENTE CONDUCTOR - RC
        pdf.rect(461, 419, 104, 25, fill=False, stroke=True)
        pdf.drawString(504, 427, "N/A")

        #INCAPACIDAD
        pdf.rect(30, 394, 153, 25, fill=False, stroke=True)
        pdf.drawString(32, 409, "Incapacidad Total o Permanente por")
        pdf.drawString(32, 398, "Accidente de Tránsito (Conductor)")
        #INCAPACIDAD - FC
        pdf.rect(183, 394, 100, 25, fill=False, stroke=True)
        pdf.drawString(211, 403, IConductorFC)
        #INCAPACIDAD - Plus
        pdf.rect(283, 394, 90, 25, fill=False, stroke=True)
        pdf.drawString(306, 403, IConductorPl)
        #INCAPACIDAD - B
        pdf.rect(373, 394, 88, 25, fill=False, stroke=True)
        pdf.drawString(397, 403, IConductorB)
        #INCAPACIDAD - RC
        pdf.rect(461, 394, 104, 25, fill=False, stroke=True)
        pdf.drawString(504, 403, "N/A")

        #ROTURA DE VIDRIOS
        pdf.rect(30, 363, 153, 31, fill=False, stroke=True)
        pdf.drawString(32, 374, "Rotura de Vidrios")
        #ROTURA DE VIDRIOS - FC
        pdf.rect(183, 363, 100, 31, fill=False, stroke=True)
        pdf.setFont("Helvetica", 8)
        pdf.drawString(198, 383, RTFC_1)
        pdf.setFont("Helvetica", 7)
        pdf.drawString(200, 375, RTFC_2)
        pdf.drawString(198, 368, RTFC_3)
        #ROTURA DE VIDRIOS - Plus
        pdf.rect(283, 363, 90, 31, fill=False, stroke=True)
        pdf.setFont("Helvetica", 8)
        pdf.drawString(290, 379, RTPl_1)
        pdf.drawString(288, 371, RTPl_2)
        #ROTURA DE VIDRIOS - B
        pdf.rect(373, 363, 88, 31, fill=False, stroke=True)
        pdf.drawString(380, 379, RTB_1)
        pdf.drawString(378, 371, RTB_2)
        #ROTURA DE VIDRIOS - RC
        pdf.setFont("Helvetica", 9)
        pdf.rect(461, 363, 104, 31, fill=False, stroke=True)
        pdf.drawString(504, 375, "N/A")

        #SERVICIO DE ASISTENCIA VIAL Y HOGAR
        pdf.rect(30, 350, 153, 13, fill=False, stroke=True)
        pdf.drawString(32, 352, "Servicio de asistencia vial y hogar")
        #SERVICIO DE ASISTENCIA VIAL Y HOGAR - FC
        pdf.rect(183, 350, 100, 13, fill=False, stroke=True)
        pdf.drawString(219, 352, AsistenciaFC)
        #SERVICIO DE ASISTENCIA VIAL Y HOGAR - Plus
        pdf.rect(283, 350, 90, 13, fill=False, stroke=True)
        pdf.drawString(314, 352, AsistenciaPl)
        #SERVICIO DE ASISTENCIA VIAL Y HOGAR - B
        pdf.rect(373, 350, 88, 13, fill=False, stroke=True)
        pdf.drawString(402, 352, AsistenciaB)
        #SERVICIO DE ASISTENCIA VIAL Y HOGAR - RC
        pdf.rect(461, 350, 104, 13, fill=False, stroke=True)
        pdf.drawString(498, 352, "Incluido")

        #DEPRECIACIÓN
        pdf.rect(30, 338, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 340, "Depreciación en caso de pérdida total")
        #DEPRECIACIÓN - FC
        pdf.rect(183, 338, 100, 12, fill=False, stroke=True)
        pdf.drawString(202, 340, DepFC)
        #DEPRECIACIÓN - Plus
        pdf.rect(283, 338, 90, 12, fill=False, stroke=True)
        pdf.drawString(297, 340, DepPl)
        #DEPRECIACIÓN - B
        pdf.rect(373, 338, 88, 12, fill=False, stroke=True)
        pdf.drawString(387, 340, DepB)
        #DEPRECIACIÓN - RC
        pdf.rect(461, 338, 104, 12, fill=False, stroke=True)
        pdf.drawString(505, 340, "N/A")

        #RENTA DE VEHÍCULO PROVISIONAL
        pdf.rect(30, 325, 153, 13, fill=False, stroke=True)
        pdf.drawString(32, 327, "Renta de Vehículo Provisional")
        #RENTA DE VEHÍCULO PROVISIONAL - FC
        pdf.rect(183, 325, 100, 13, fill=False, stroke=True)
        pdf.drawString(219, 327, Renta_FC)
        #RENTA DE VEHÍCULO PROVISIONAL - Plus
        pdf.rect(283, 325, 90, 13, fill=False, stroke=True)
        pdf.drawString(314, 327, Renta_Pl)
        #RENTA DE VEHÍCULO PROVISIONAL - B
        pdf.rect(373, 325, 88, 13, fill=False, stroke=True)
        pdf.drawString(402, 327, Renta_B)
        #RENTA DE VEHÍCULO PROVISIONAL - RC
        pdf.rect(461, 325, 104, 13, fill=False, stroke=True)
        pdf.drawString(505, 327, "N/A")

        #TAXI EN CASO DE ACCIDENTE
        pdf.rect(30, 313, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 315, "Taxi en caso de accidente")
        #TAXI EN CASO DE ACCIDENTE - FC
        pdf.rect(183, 313, 100, 12, fill=False, stroke=True)
        pdf.drawString(199, 315, Taxi_FC)
        #TAXI EN CASO DE ACCIDENTE - Plus
        pdf.rect(283, 313, 90, 12, fill=False, stroke=True)
        pdf.drawString(293, 315, Taxi_Pl)
        #TAXI EN CASO DE ACCIDENTE - B
        pdf.rect(373, 313, 88, 12, fill=False, stroke=True)
        pdf.drawString(383, 315, Taxi_B)
        #TAXI EN CASO DE ACCIDENTE - RC
        pdf.rect(461, 313, 104, 12, fill=False, stroke=True)
        pdf.drawString(505, 315, "N/A")

        #AUTO POR ROBO DE VEHÍCULO
        pdf.rect(30, 301, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 303, "Auto por robo de vehículo")
        #AUTO POR ROBO DE VEHÍCULO - FC
        pdf.rect(183, 301, 100, 12, fill=False, stroke=True)
        pdf.drawString(195, 303, AutoFC)
        #AUTO POR ROBO DE VEHÍCULO - Plus
        pdf.rect(283, 301, 90, 12, fill=False, stroke=True)
        pdf.drawString(290, 303, AutoPl)
        #AUTO POR ROBO DE VEHÍCULO - B
        pdf.rect(373, 301, 88, 12, fill=False, stroke=True)
        pdf.drawString(380, 303, AutoB)
        #AUTO POR ROBO DE VEHÍCULO - RC
        pdf.rect(461, 301, 104, 12, fill=False, stroke=True)
        pdf.drawString(505, 303, "N/A")

        #CONDUCTOR DESIGNADO
        pdf.rect(30, 289, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 291, "Conductor Designado")
        #CONDUCTOR DESIGNADO - FC
        pdf.rect(183, 289, 100, 12, fill=False, stroke=True)
        pdf.drawString(196, 291, ConductorFC)
        #CONDUCTOR DESIGNADO - Plus
        pdf.rect(283, 289, 90, 12, fill=False, stroke=True)
        pdf.drawString(291, 291, ConductorPl)
        #CONDUCTOR DESIGNADO - B
        pdf.rect(373, 289, 88, 12, fill=False, stroke=True)
        pdf.drawString(381, 291, ConductorB)
        #CONDUCTOR DESIGNADO - RC
        pdf.rect(461, 289, 104, 12, fill=False, stroke=True)
        pdf.drawString(482, 291, "6 eventos al año")

        #MINORÍA
        pdf.rect(30, 277, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 279, "Minoría de edad y/o inexperiencia")
        #MINORÍA - FC
        pdf.rect(183, 277, 100, 12, fill=False, stroke=True)
        pdf.drawString(218, 279, MinoríaFC)
        #MINORÍA - Plus
        pdf.rect(283, 277, 90, 12, fill=False, stroke=True)
        pdf.drawString(314, 279, MinoríaPl)
        #MINORÍA - B
        pdf.rect(373, 277, 88, 12, fill=False, stroke=True)
        pdf.drawString(402, 279, MinoríaB)
        #MINORÍA - RC
        pdf.rect(461, 277, 104, 12, fill=False, stroke=True)
        pdf.drawString(498, 279, "Incluido")

        #DAÑOS EN MALOS CAMINOS
        pdf.rect(30, 252, 153, 25, fill=False, stroke=True)
        pdf.drawString(32, 266, "Daños o pérdidas cuando el vehículo")
        pdf.drawString(32, 254, "transite en malos caminos")
        #DAÑOS EN MALOS CAMINOS - FC
        pdf.rect(183, 252, 100, 25, fill=False, stroke=True)
        pdf.drawString(218, 261, DañosFC)
        #DAÑOS EN MALOS CAMINOS - Plus
        pdf.rect(283, 252, 90, 25, fill=False, stroke=True)
        pdf.drawString(314, 261, DañosPl)
        #DAÑOS EN MALOS CAMINOS - B
        pdf.rect(373, 252, 88, 25, fill=False, stroke=True)
        pdf.drawString(402, 261, DañosB)
        #DAÑOS EN MALOS CAMINOS - RC
        pdf.rect(461, 252, 104, 25, fill=False, stroke=True)
        pdf.drawString(505, 261, "N/A")

        #GRÚA POR AVERÍA / ACCIDENTE
        pdf.rect(30, 240, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 242, "Grúa por Avería / Accidente")
        #GRÚA POR AVERÍA / ACCIDENTE - FC
        pdf.rect(183, 240, 100, 12, fill=False, stroke=True)
        pdf.drawString(193, 242, Gr_FC)
        #GRÚA POR AVERÍA / ACCIDENTE - Plus
        pdf.rect(283, 240, 90, 12, fill=False, stroke=True)
        pdf.drawString(288, 242, Gr_Pl)
        #GRÚA POR AVERÍA / ACCIDENTE - B
        pdf.rect(373, 240, 88, 12, fill=False, stroke=True)
        pdf.drawString(377, 242, Gr_B)
        #GRÚA POR AVERÍA / ACCIDENTE - RC
        pdf.rect(461, 240, 104, 12, fill=False, stroke=True)
        pdf.drawString(483, 242, "$200.00 / N/A")

        #GASTOS LEGALES
        pdf.rect(30, 228, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 230, "Gastos Legales")
        #GASTOS LEGALES - FC
        pdf.rect(183, 228, 100, 12, fill=False, stroke=True)
        pdf.drawString(212, 230, LegalesFC)
        #GASTOS LEGALES - Plus
        pdf.rect(283, 228, 90, 12, fill=False, stroke=True)
        pdf.drawString(309, 230, LegalesPl)
        #GASTOS LEGALES - B
        pdf.rect(373, 228, 88, 12, fill=False, stroke=True)
        pdf.drawString(396, 230, LegalesB)
        #GASTOS LEGALES - RC
        pdf.rect(461, 228, 104, 12, fill=False, stroke=True)
        pdf.drawString(491, 230, "$1,500.00")

        #FRANQUICIA
        pdf.rect(30, 216, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 218, "Franquicia")
        #FRANQUICIA - FC
        pdf.rect(183, 216, 100, 12, fill=False, stroke=True)
        ancho_texto26 = pdf.stringWidth(Fq_FC, "Helvetica", 9)
        x_centro26 = 183 + (100 - ancho_texto26)/2
        pdf.drawString(x_centro26, 218, Fq_FC)
        #FRANQUICIA - PL
        pdf.rect(283, 216, 90, 12, fill=False, stroke=True)
        ancho_texto27 = pdf.stringWidth(Fq_Pl, "Helvetica", 9)
        x_centro27 = 283 + (90 - ancho_texto27)/2
        pdf.drawString(x_centro27, 218, Fq_Pl)
        #FRANQUICIA - B
        pdf.rect(373, 216, 88, 12, fill=False, stroke=True)
        ancho_texto28 = pdf.stringWidth(Fq_B, "Helvetica", 9)
        x_centro28 = 373 + (88 - ancho_texto28)/2
        pdf.drawString(x_centro28, 218, Fq_B)
        #FRANQUICIA - RC
        pdf.rect(461, 216, 104, 12, fill=False, stroke=True)
        pdf.drawString(505, 218, "N/A")

        #LLANTA DE REPUESTO
        pdf.rect(30, 204, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 206, "Llanta de Repuesto")
        #LLANTA DE REPUESTO - FC
        pdf.rect(183, 204, 100, 12, fill=False, stroke=True)
        ancho_texto26 = pdf.stringWidth(LlR_FC, "Helvetica", 9)
        x_centro26 = 183 + (100 - ancho_texto26)/2
        pdf.drawString(x_centro26, 206, LlR_FC)
        #LLANTA DE REPUESTO - PL
        pdf.rect(283, 204, 90, 12, fill=False, stroke=True)
        ancho_texto27 = pdf.stringWidth(LlR_Pl, "Helvetica", 9)
        x_centro27 = 283 + (90 - ancho_texto27)/2
        pdf.drawString(x_centro27, 206, LlR_Pl)
        #LLANTA DE REPUESTO - B
        pdf.rect(373, 204, 88, 12, fill=False, stroke=True)
        ancho_texto28 = pdf.stringWidth(LlR_B, "Helvetica", 9)
        x_centro28 = 373 + (88 - ancho_texto28)/2
        pdf.drawString(x_centro28, 206, LlR_B)
        #LLANTA DE REPUESTO - RC
        pdf.rect(461, 204, 104, 12, fill=False, stroke=True)
        pdf.drawString(505, 206, "N/A")

        #ENCABEZADO3
        pdf.setFillColorRGB(0.89, 0.12, 0.19)
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(30, 181, 535, 20, fill=True, stroke=False)
        pdf.setFillColorRGB(1, 1, 1)
        pdf.setFont("Helvetica-Bold", 9)

        pdf.drawString(90, 187, "PRIMA:")

        #PRIMA
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.setStrokeColorRGB(0.65, 0.65, 0.65)
        pdf.rect(30, 164, 153, 12, fill=False, stroke=True)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(32, 166, "Prima")
        #PRIMA - FC
        pdf.rect(183, 164, 100, 12, fill=False, stroke=True)
        ancho_texto7 = pdf.stringWidth(Prima_FC, "Helvetica", 9)
        x_centro7 = 183 + (100 - ancho_texto7)/2
        pdf.drawString(x_centro7, 166, Prima_FC)
        #PRIMA - Plus+
        pdf.rect(283, 164, 90, 12, fill=False, stroke=True)
        ancho_texto12 = pdf.stringWidth(Prima_Pl, "Helvetica", 9)
        x_centro12 = 283 + (90 - ancho_texto12)/2
        pdf.drawString(x_centro12, 166, Prima_Pl)
        #PRIMA - B
        pdf.rect(373, 164, 88, 12, fill=False, stroke=True)
        ancho_texto17 = pdf.stringWidth(Prima_B, "Helvetica", 9)
        x_centro17 = 373 + (88 - ancho_texto17)/2
        pdf.drawString(x_centro17, 166, Prima_B)
        #PRIMA - RC
        PrimaRC2 = Decimal(6000) * (Decimal(tf2)/Decimal(0.20)) * Decimal(factor_añobisiesto)
        PrimaRC3 = Decimal(6000) * Decimal(tf3) * Decimal(factor_añobisiesto)

        Prima_RC = Decimal(PrimaRC2) + Decimal(PrimaRC3)

        PrimaRC_Total = Decimal(Prima_RC) - (Decimal(Prima_RC) * Decimal(descuento_RC))

        Prima_RC_Total = "{:,.2f}".format(Decimal(PrimaRC_Total))

        IVATotalRC = Decimal(PrimaRC_Total) * Decimal(0.13)

        IVA_TotalRC = "{:,.2f}".format(Decimal(IVATotalRC))

        PrimaTotalRC = Decimal(PrimaRC_Total) + Decimal(IVATotalRC)

        Prima_TotalRC = "{:,.2f}".format(Decimal(PrimaTotalRC))

        PrimaMensualRC = (Decimal(PrimaTotalRC) * Decimal(1))/Decimal(12)

        Prima_MensualRC = "{:,.2f}".format(Decimal(PrimaMensualRC))

        pdf.rect(461, 164, 104, 12, fill=False, stroke=True)
        ancho_texto22 = pdf.stringWidth("$" + Prima_RC_Total, "Helvetica", 9)
        x_centro22 = 461 + (104 - ancho_texto22)/2
        pdf.drawString(x_centro22, 166, "$" + Prima_RC_Total)

        #LLANTA DE REPUESTO $
        #pdf.rect(30, 149, 153, 12, fill=False, stroke=True)
        #pdf.drawString(32, 151, "Llanta de Repuesto")
        #LLANTA DE REPUESTO $ - FC
        #pdf.rect(183, 149, 100, 12, fill=False, stroke=True)
        #ancho_texto8 = pdf.stringWidth(LlantaRepuesto_FC, "Helvetica", 9)
        #x_centro8 = 183 + (100 - ancho_texto8)/2
        #pdf.drawString(x_centro8, 151, LlantaRepuesto_FC)
        #LLANTA DE REPUESTO $ - Plus
        #pdf.rect(283, 149, 90, 12, fill=False, stroke=True)
        #ancho_texto13 = pdf.stringWidth(LlantaRepuesto_PlB, "Helvetica", 9)
        #x_centro13 = 283 + (90 - ancho_texto13)/2
        #pdf.drawString(x_centro13, 151, LlantaRepuesto_PlB)
        #LLANTA DE REPUESTO $ - B
        #pdf.rect(373, 149, 88, 12, fill=False, stroke=True)
        #ancho_texto18 = pdf.stringWidth(LlantaRepuesto_B, "Helvetica", 9)
        #x_centro18 = 373 +(88 - ancho_texto18)/2
        #pdf.drawString(x_centro18, 151, LlantaRepuesto_B)
        #LLANTA DE REPUESTO $ - RC
        #pdf.rect(461, 149, 104, 12, fill=False, stroke=True)
        #pdf.drawString(502, 151, "$0.00")

        #IVA
        pdf.rect(30, 152, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 154, "IVA")
        #IVA - FC
        pdf.rect(183, 152, 100, 12, fill=False, stroke=True)
        ancho_texto9 = pdf.stringWidth(IVA_TotalFC, "Helvetica", 9)
        x_centro9 = 183 + (100 - ancho_texto9)/2
        pdf.drawString(x_centro9, 154, IVA_TotalFC)
        #IVA - Plus
        pdf.rect(283, 152, 90, 12, fill=False, stroke=True)
        ancho_texto14 = pdf.stringWidth(IVA_TotalPl, "Helvetica", 9)
        x_centro14 = 283 + (90 - ancho_texto14)/2
        pdf.drawString(x_centro14, 154, IVA_TotalPl)
        #IVA - B
        pdf.rect(373, 152, 88, 12, fill=False, stroke=True)
        ancho_texto19 = pdf.stringWidth(IVA_TotalB, "Helvetica", 9)
        x_centro19 = 373 + (88 - ancho_texto19)/2
        pdf.drawString(x_centro19, 154, IVA_TotalB)
        #IVA - RC
        pdf.rect(461, 152, 104, 12, fill=False, stroke=True)
        ancho_texto23 = pdf.stringWidth("$" + IVA_TotalRC, "Helvetica", 9)
        x_centro23 = 461 + (104 - ancho_texto23)/2
        pdf.drawString(x_centro23, 154, "$" + IVA_TotalRC)


        #PRIMA TOTAL ANUAL
        pdf.rect(30, 140, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 142, "Prima Total Anual")
        #PRIMA TOTAL ANUAL - FC
        pdf.rect(183, 140, 100, 12, fill=False, stroke=True)
        ancho_texto10 = pdf.stringWidth(Prima_TotalFC, "Helvetica", 9)
        x_centro10 = 183 + (100 - ancho_texto10)/2
        pdf.drawString(x_centro10, 142, Prima_TotalFC)
        #PRIMA TOTAL ANUAL - Plus
        pdf.rect(283, 140, 90, 12, fill=False, stroke=True)
        ancho_texto15 = pdf.stringWidth(Prima_TotalPl, "Helvetica", 9)
        x_centro15 = 283 + (90 - ancho_texto15)/2
        pdf.drawString(x_centro15, 142, Prima_TotalPl)
        #PRIMA TOTAL ANUAL - B
        pdf.rect(373, 140, 88, 12, fill=False, stroke=True)
        ancho_texto20 = pdf.stringWidth(Prima_TotalB, "Helvetica", 9)
        x_centro20 = 373 + (88 - ancho_texto20)/2
        pdf.drawString(x_centro20, 142, Prima_TotalB)
        #PRIMA TOTAL ANUAL - RC
        pdf.rect(461, 140, 104, 12, fill=False, stroke=True)
        ancho_texto24 = pdf.stringWidth("$" + Prima_TotalRC, "Helvetica", 9)
        x_centro24 = 461 + (104 - ancho_texto24)/2
        pdf.drawString(x_centro24, 142, "$" + Prima_TotalRC)

        #PRIMA MENSUAL
        pdf.setFont("Helvetica-Bold", 9)
        pdf.rect(30, 128, 153, 12, fill=False, stroke=True)
        pdf.drawString(32, 130, "Prima Mensual")
        #PRIMA MENSUAL - FC
        pdf.rect(183, 128, 100, 12, fill=False, stroke=True)
        ancho_texto11 = pdf.stringWidth(Prima_MensualFC, "Helvetica", 9)
        x_centro11 = 183 + (100 - ancho_texto11)/2
        pdf.drawString(x_centro11, 130, Prima_MensualFC)
        #PRIMA MENSUAL - Plus
        pdf.rect(283, 128, 90, 12, fill=False, stroke=True)
        ancho_texto16 = pdf.stringWidth(Prima_MensualPl, "Helvetica", 9)
        x_centro16 = 283 + (90 - ancho_texto16)/2
        pdf.drawString(x_centro16, 130, Prima_MensualPl)
        #PRIMA MENSUAL - B
        pdf.rect(373, 128, 88, 12, fill=False, stroke=True)
        ancho_texto21 = pdf.stringWidth(Prima_MensualB, "Helvetica", 9)
        x_centro21 = 373 + (88 - ancho_texto21)/2
        pdf.drawString(x_centro21, 130, Prima_MensualB)
        #PRIMA MENSUAL - RC
        pdf.rect(461, 128, 104, 12, fill=False, stroke=True)
        ancho_texto25 = pdf.stringWidth("$" + Prima_MensualRC)
        x_centro25 = 461 + (104 - ancho_texto25)/2
        pdf.drawString(x_centro25, 130, "$" + Prima_MensualRC)

        #SELECCIONE EL PLAN
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(30, 103, 535, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        #pdf.setFont("Helvetica-Bold", 9)

        pdf.drawString(250, 106, "SELECCIONE EL PLAN")

        pdf.setFont("Helvetica", 9)

        if StrokeFC == True and StrokePlB == True:
                SelecStringPlus = 200
                SelectrectPlus = 244

                SelectStringB = 305
                SelectrectB = 354

                SelecStringRC = 414
                SelectrectRC = 536
        elif StrokeFC == False and StrokePlB == True:
                SelecStringPlus = 120
                SelectrectPlus = 164

                SelectStringB = 269
                SelectrectB = 318

                SelecStringRC = 414
                SelectrectRC = 536
        elif StrokeFC == False and StrokePlB == False:
                SelecStringPlus = 120
                SelectrectPlus = 164

                SelectStringB = 282
                SelectrectB = 333

                SelecStringRC = 250
                SelectrectRC = 370


        #PLAN FULL COVER
        pdf.drawString(65, 91, SelecFC)
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(138, 89, 13, 10, fill=False, stroke=StrokeFC)
        #PLAN PLUS+
        pdf.drawString(SelecStringPlus, 91, SelecPl)
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(SelectrectPlus, 89, 13, 10, fill=False, stroke=StrokePlB)
        #PLAN BÁSICO
        pdf.drawString(SelectStringB, 91, SelecB)
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(SelectrectB, 89, 13, 10, fill=False, stroke=StrokePlB)
        #PLAN DE RESPONSABILIDAD CIVIL
        pdf.drawString(SelecStringRC, 91, "RESPONSABILIDAD CIVIL")
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(SelectrectRC, 89, 13, 10, fill=False, stroke=True)

        #SELECCIONE EL TIPO DE PAGO
        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(30, 48, 535, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.setFont("Helvetica-Bold", 9)

        pdf.drawString(233, 51, "SELECCIONE EL TIPO DE PAGO")

        #ANUAL
        pdf.setFont("Helvetica", 9)
        pdf.drawString(82, 36, "ANUAL")
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(138, 34, 13, 10, fill=False, stroke=True)
        #SEMESTRAL
        pdf.drawString(180, 36, "SEMESTRAL")
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(244, 34, 13, 10, fill=False, stroke=True)
        #TRIMESTRAL
        pdf.drawString(290, 36, "TRIMESTRAL")
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(354, 34, 13, 10, fill=False, stroke=True)
        #MENSUAL
        pdf.drawString(434, 36, "MENSUAL")
        pdf.setStrokeColorRGB(0, 0, 0)
        pdf.rect(505, 34, 13, 10, fill=False, stroke=True)

        pdf.showPage()

        #Página 2

        pdf.setFont("Helvetica-Bold", 9)
        pdf.setFillColorRGB(0.89, 0.12, 0.19)
        pdf.rect(30, 790, 535, 15, fill=True, stroke=False)
        pdf.setFillColorRGB(1, 1, 1)
        pdf.drawString(40, 794, "CONDICIONES DE LA OFERTA:")
        pdf.setFillColorRGB(0, 0, 0)

        pdf.setFont("Helvetica", 9)
        pdf.drawString(30, 770, "a) Oferta válida por 15 días de la fecha de su emisión:")
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(250, 770, fecha_actual)

        pdf.setFont("Helvetica", 9)
        pdf.drawString(30, 756, "b) Si desea aceptar esta cotización, complete y firme esta oferta, así cómo los documentos respectivos adjuntos y envíelos")
        pdf.drawString(40, 742, "al correo: comercial@seatlan.sv")
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(30, 728, "c) Antes de emitir la póliza y otorgar la cobertura, es obligatorio que el vehículo pase una inspección satisfactoria.")
        pdf.drawString(40, 714, "Nos reservamos el derecho de retirar y/o modificar los términos de la cotización.")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(30, 700, "d) La presente cotización no constituye aceptación del riesgo por parte de Seguros Atlántida, S.A.")

        pdf.setFont("Helvetica-Bold", 9)
        pdf.setFillColorRGB(0.89, 0.12, 0.19)
        pdf.rect(30, 677, 535, 15, fill=True, stroke=False)
        pdf.setFillColorRGB(1, 1, 1)
        pdf.drawString(40, 681, "PLANES Y LÍMITES DE ANTIGÜEDAD DE LOS VEHÍCULOS:")
        pdf.setFillColorRGB(0, 0, 0)

        pdf.drawString(55, 660, "- Plan Full Cover:")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(130, 660, "Aplica para vehículos de hasta 10 años de antigüedad, agencia e importados.")
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(55, 646, "- Plan Plus+ y Básico:")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(150, 646, "Aplica para vehículos de hasta 15 años de antigüedad, agencia e importados.")
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(55, 632, "- Plan Responsabilidad Civil:")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(180, 632, "Aplica para vehículos de hasta 30 años de antigüedad, agencia e importados.")

        pdf.setFont("Helvetica-Bold", 9)
        pdf.setFillColorRGB(0.89, 0.12, 0.19)
        pdf.rect(30, 609, 535, 15, fill=True, stroke=False)
        pdf.setFillColorRGB(1, 1, 1)
        pdf.drawString(40, 613, "PROCEDIMIENTO PARA DESCUENTO DEL DEDUCIBLE O SIN DEDUCIBLE:")
        pdf.setFillColorRGB(0, 0, 0)

        pdf.setFont("Helvetica", 9)
        pdf.drawString(30, 592, "(*) Los beneficios de descuentos en el deducible para el Full Cover o los beneficios de primeros dos eventos sin deducible (Plan Plus+)")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(30, 578, "y primer evento sin deducible (Plan Básico), aplican únicamente al utilizar la")
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(335, 578, "Red de talleres (No agencias)")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(464, 578, ", siempre y cuando")
        pdf.drawString(30, 564, "cumpla con los siguientes requisitos:")

        pdf.drawString(30, 550, "1. El siniestro sea por colisión.")
        pdf.drawString(30, 536, "2. Llame al número de Asistencia: +503 2283-3300 en el momento y lugar del accidente para que sea asistido.")
        pdf.drawString(30, 522, "3. Si los daños son leves y está obstruyendo la libre circulación, tomar fotografías del incidente (lateral, frontal y trasera).")
        pdf.drawString(30, 508, "4. Si los daños no permiten mover su vehículo o hay personas lesionadas, deberá permanecer en el lugar de accidente.")
        pdf.drawString(30, 494, "5. El vehículo deberá ser reparado en un Taller de Red autorizado por Seguros Atlántida.")
        pdf.drawString(30, 480, "6. El monto del reclamo sea mayor a USD100.00.")
        pdf.drawString(30, 466, "7. Este beneficio no aplica en caso de Pérdida Total por accidente o robo.")
        pdf.drawString(30, 452, "8. Llevar el vehículo al taller dentro de los 30 días siguientes a la fecha del siniestro para la elaboración del presupuesto")
        pdf.drawString(41, 438, "y reparación de vehículo.")
        pdf.drawString(30, 418, "En caso de utilizar ")
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(105, 418, "Agencias Distribuidoras ")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(210, 418, "de vehículos, el descuento en el deducible aplica: a) Siempre y cuando se satisfagan")
        pdf.drawString(30, 404, "los requisitos detallados anteriormente; b) Para vehículos que no excedan los cinco años de fabricación; c) El presupuesto de")
        pdf.drawString(30, 390, "reparación ajustado deberá ser mayor a $200.")

        pdf.setFont("Helvetica-Bold", 9)
        pdf.setFillColorRGB(0.89, 0.12, 0.19)
        pdf.rect(30, 367, 535, 15, fill=True, stroke=False)
        pdf.setFillColorRGB(1, 1, 1)
        pdf.drawString(40, 371, "OTROS DETALLES DE LAS COBERTURAS Y BENEFICIOS:")
        pdf.setFillColorRGB(0, 0, 0)

        pdf.drawString(30, 350, "- Esta oferta incluye algunos beneficios de asistencia. Para más detalles, ver anexo de beneficios adjunto en la cotización.")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(30, 334, "- El beneficio de asistencia de Grúa, aplica únicamente por siniestro o por desperfectos mecánicos.")
        pdf.drawString(30, 318, "- La cobertura de Minoría de edad y/o inexperiencia, cubre los daños o pérdidas que se produzcan cuando el vehículo asegurado")
        pdf.drawString(36, 305, "sea manejado por personas menores de 21 años y/o por personas de cualquier edad cuya licencia para manejar haya sido")
        pdf.drawString(36, 292, "extendida por primera vez dentro de los últimos doce meses anteriores a la fecha de la pérdida o daño.")
        pdf.drawString(30, 276, "- En el beneficio de conductor designado, si el asegurado no pudiese conducir por haber consumido bebidas embriagantes")
        pdf.drawString(36, 263, "ATLÁNTIDA ASISTENCIAS enviará un conductor profesional para conducir el vehículo asegurado y trasladar al asegurado")
        pdf.drawString(36, 250, "y/o beneficiarios únicamente al domicilio declarado. Para más detalles, leer las condiciones completas de este beneficio.")
        pdf.drawString(30, 234, "- El beneficio de Renta de Vehículo Provisional se otorga: 1) Siempre y cuando el presupuesto de reparación ajustada resulte")
        pdf.drawString(36, 221, "mayor a $1,000, el asegurado tendrá derecho a renta de vehículo por un período de 3 días, con un límite de $50 p/día")
        pdf.drawString(36, 208, "max. $150 p/evento; 2) En el caso que el presupuesto de reparación ajustado resulte mayor a $2,000, el asegurado tendrá")
        pdf.drawString(36, 195, "derecho a renta de vehículo por un período de 5 días, con un límite de $50 p/día max. $250 p/evento.")
        pdf.drawString(30, 179, "- Se brinda la cobertura adicional del equipo debidamente instalado, siempre y cuando haya sido reportado en la inspección.")
        pdf.drawString(36, 166, "Este beneficio posee Deducible de $50.00 y hasta la suma de $1,000.00.")
        pdf.drawString(30, 150, "- Se brinda la asistencia para la apertura del vehículo o reposición de llave en caso de pérdida o extravío, el cuál estará")
        pdf.drawString(36, 137, "limitado al equivalente de hasta $50 dólares por evento, sin límite de eventos. Mayores detalles en condiciones en la póliza.")
        pdf.drawString(30, 121, "- *Para camiones se aceptan vehículos hasta 8 toneladas de capacidad máxima de acuerdo a tarjeta de circulación.")
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(30, 105, "- La prima anual podrá fraccionarse siempre y cuando el monto mínimo por cuota no sea menor a USD 15.")
        pdf.setFont("Helvetica", 9)
        pdf.drawString(30, 89, f"-Descuento por buena experiencia anticipado (FULL COVER, PLUS+ Y BÁSICO): {descuento_1}")
        pdf.drawString(30, 73, f"-Descuento por buena experiencia anticipado (RESPONSABILIDAD CIVIL): {descuento_2}")

        #pdf.setFont("Helvetica", 8)
        #pdf.drawString(8, 8, código)

        pdf.showPage()

        #Página 3

        pdf.setFont("Helvetica-Bold", 9)
        pdf.setFillColorRGB(0.89, 0.12, 0.19)
        pdf.rect(30, 794, 535, 15, fill=True, stroke=False)
        pdf.setFillColorRGB(1, 1, 1)
        pdf.drawString(40, 798, "DOCUMENTACIÓN REQUERIDA:")
        pdf.setFillColorRGB(0, 0, 0)

        pdf.setFont("Helvetica", 9)
        pdf.drawString(30, 777, "Si usted acepta la presente cotización, favor devolver los siguientes documentos completos y firmados, si aplica:")
        pdf.drawString(30, 763, "1. Oferta aceptada")
        pdf.drawString(30, 749, "2. Ficha Integral y Declaración Jurada")
        pdf.drawString(30, 735, "3. Copia de DUI del Titular")
        pdf.drawString(30, 721, "4. Copia NRC (Si es contribuyente)")
        pdf.drawString(30, 707, "5. Formulario de Cargo a Tarjeta de crédito/débito (Si aplica)")

        pdf.drawString(100, 627, "__________________________")
        pdf.rect(83, 613, 165, 12, fill=False, stroke=False)

        ancho_texto29 = pdf.stringWidth(Solicitante_Ma)
        x_centro29 = 83 + (165 - ancho_texto29)/2
        pdf.drawString(x_centro29, 615, Solicitante_Ma)

        pdf.drawString(360, 627, "__________________________")
        pdf.drawString(385, 615, "Fecha de aceptación")
        pdf.drawString(100, 565, "__________________________")
        pdf.drawString(103, 553, "Firma del Asesor/a de Seguros")

        #Pie de página
        if In == "No":
            Campo = "Asesor de Seguros: Oficina Principal, Seguros Atlántida, S.A."
            Nombre_del_Asesor = "Oficina Principal, Seguros Atlántida, S.A."
        elif In == "Sí" and Asesor == "":
            Campo = "Asesor/a de Seguros: " + Inter
            Nombre_del_Asesor = Inter
        else:
            Campo = "Asesor/a de Seguros: " + Asesor
            Nombre_del_Asesor = Asesor

        #if S_Blind == "$" or S_Blind == "undefined" or S_Blind == "":
            #Suma_Blindaje = ""
        #else:
            #Suma_Blindaje = S_Blind

        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(30, 42, 535, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(42, 45, Campo)
        pdf.drawString(510, 45, "V.02.2025")

        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(30, 34, 535, 8, fill=True, stroke=False)

        pdf.setFillColorRGB(0.87, 0.87, 0.87)
        pdf.rect(30, 20, 535, 14, fill=True, stroke=False)
        pdf.setFillColorRGB(0, 0, 0)
        pdf.drawString(42, 24, "Atención al cliente: +503 2283 0800")
        pdf.drawString(384, 24, "Correo electrónico: comercial@seatlan.sv")

        pdf.showPage()

        pdf.setTitle('OFERTA_DEL_SAUTOMOTORES_INDIVIDUAL.pdf')
        pdf.save()

        Statistics.objects.create(
            FECHA_Y_HORA=Actual_Date_and_Time,
            SOLICITANTE=Solicitante,
            MARCA=Marca,
            MODELO=Modelo,
            AGENCIA=Ag,
            AÑO_DE_FABRICACIÓN=Año_F,
            SUMA_ASEGURADA=Suma,
            NOMBRE_DEL_ASESOR=Nombre_del_Asesor,
            CORREO_DEL_SOLICITANTE=Mail1,
            TELÉFONO_DEL_SOLICITANTE=Tel1,
            CORREO_DEL_ASESOR=Mail2,
            TELÉFONO_DEL_ASESOR=Tel2,
        )

        # Obtener el contenido del buffer y devolverlo como una respuesta HTTP
        #buffer.seek(0)

        pdf_bytes = buffer.getvalue()
        pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')
        #return Nombre_Asesor, Suma_Blindaje, pdf_bytes, pdf_base64
        return Nombre_del_Asesor, pdf_bytes, pdf_base64