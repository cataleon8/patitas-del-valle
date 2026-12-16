from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.decorators.http import require_POST

from app_catalogo.models import Servicio
from app_usuarios.models import Mascota
from .models import Cita


@login_required
def agendar(request, servicio_id):
    servicio = get_object_or_404(Servicio, id=servicio_id, activo=True)
    mascotas = Mascota.objects.filter(propietario=request.user)
    
    # si el usuario no tiene mascotas, lo enviamos a crear una primero
    if not mascotas.exists():
        messages.warning(request, "Primero debes registrar una mascota para agendar una cita.")
        return redirect("nueva_mascota")

    errores = []
    datos = {}

    min_fecha_hora = timezone.localtime().strftime("%Y-%m-%dT%H:%M")

    if request.method == "POST":
        datos["mascota_id"] = request.POST.get("mascota_id", "")
        datos["fecha_hora"] = request.POST.get("fecha_hora", "")
        datos["observaciones"] = request.POST.get("observaciones", "").strip()

        # validar mascota
        try:
            mascota = Mascota.objects.get(id=datos["mascota_id"], propietario=request.user)
        except Mascota.DoesNotExist:
            errores.append("Seleccione una mascota válida.")

        if not datos["fecha_hora"]:
            errores.append("Debe seleccionar la fecha y hora de la cita.")
        else:
            try:
                fecha_hora_naive = datetime.fromisoformat(datos["fecha_hora"])
                # Lo hacemos "aware" es para consciente de la zona horaria que es 
                fecha_hora = timezone.make_aware(fecha_hora_naive)
                
                ahora = timezone.now()
                
                if fecha_hora <= ahora:
                    errores.append("La fecha y hora debe ser en el futuro.")
                elif fecha_hora.weekday() == 6:  # 6 es domingo en Python
                    errores.append("No atendemos los domingos. Por favor elija otro día.")
                elif fecha_hora.hour < 8 or fecha_hora.hour >= 18:
                    errores.append("El horario de atención es de 8:00 AM a 6:00 PM.")
            except ValueError:
                errores.append("Formato de fecha y hora inválido.")

        # si todo esta bien, guardamos la cita
        if not errores:
            cita = Cita.objects.create(
                cliente=request.user,
                mascota=mascota,
                servicio=servicio,
                fecha_hora=fecha_hora,
                observaciones=datos["observaciones"],
            )
            # guardamos el id de la cita en la sesión para mostrarla en el carrito
            servicios = request.session.get("servicios_carrito", [])
            servicios.append(cita.id)
            request.session["servicios_carrito"] = servicios
            messages.success(request, f"¡Cita agendada con éxito para {mascota.nombre}!")
            return redirect("mis_citas")

    return render(request, "app_agenda/agendar.html", {
        "servicio": servicio,
        "mascotas": mascotas,
        "errores": errores,
        "datos": datos,
        "min_fecha_hora": min_fecha_hora,
    })


@login_required
def mis_citas(request):
    citas = Cita.objects.filter(cliente=request.user)
    return render(request, "app_agenda/mis_citas.html", {"citas": citas})


@login_required
@require_POST # solo permite cancelar mediante el envio de un formulario (POST) super importante
def cancelar_cita(request, cita_id):
    # get_object_or_404 asegura que el usuario solo pueda cancelar sus propias citas con el request.user
    cita = get_object_or_404(Cita, id=cita_id, cliente=request.user)
    
    if cita.estado in ["SOLICITADA", "CONFIRMADA"]:
        cita.estado = "CANCELADA"
        cita.save()
        # si la cita estaba en el carrito, la quitamos
        servicios = request.session.get("servicios_carrito", [])
        if cita.id in servicios:
            servicios.remove(cita.id)
            request.session["servicios_carrito"] = servicios
        messages.warning(request, "La cita fue cancelada exitosamente.")
    else:
        messages.error(request, "Esta cita ya no se puede cancelar.")
        
    return redirect("mis_citas")



