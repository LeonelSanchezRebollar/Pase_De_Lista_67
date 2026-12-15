from datetime import datetime, timedelta
from flask import Blueprint, render_template, request
from config import ARCHIVO_ESTUDIANTES, ARCHIVO_ASISTENCIAS, ANTICIPACION_MINUTOS, TOLERANCIA_MINUTOS, DIAS_SEMANA
from datos import cargar_datos, guardar_datos, cargar_horarios

bp_pin = Blueprint('bp_pin', __name__)


def procesar_registro_pin(pin_ingresado):
    estudiantes = cargar_datos(ARCHIVO_ESTUDIANTES)
    asistencias = cargar_datos(ARCHIVO_ASISTENCIAS)
    horarios = cargar_horarios()

    alumno = next((e for e in estudiantes if str(e.get('pin')) == pin_ingresado), None)
    if not alumno:
        return None, 'PIN incorrecto o no registrado. Verifica tu código con el administrador.'

    ahora = datetime.now()
    if ahora.weekday() >= 5:
        return None, 'El pase de lista automático solo está habilitado de Lunes a Viernes.'

    dia_hoy = DIAS_SEMANA[ahora.weekday()]
    fecha_hoy = ahora.strftime('%Y-%m-%d')
    hora_actual_str = ahora.strftime('%H:%M:%S')
    grupo = alumno['grupo']
    cfg = horarios.get(grupo, {'turno': 'Matutino', 'bloques': []})
    bloques_hoy = [b for b in cfg.get('bloques', []) if b.get('dia') == dia_hoy]

    if not bloques_hoy:
        return None, f'El Grupo {grupo} no tiene clases asignadas para hoy ({dia_hoy}).'

    bloque_activo = None
    for b in bloques_hoy:
        ini_dt = datetime.strptime(f"{fecha_hoy} {b['hora_inicio']}", "%Y-%m-%d %H:%M")
        fin_dt = datetime.strptime(f"{fecha_hoy} {b['hora_fin']}", "%Y-%m-%d %H:%M")
        if (ini_dt - timedelta(minutes=ANTICIPACION_MINUTOS)) <= ahora <= fin_dt:
            bloque_activo = (b, ini_dt)
            break

    if not bloque_activo:
        horarios_txt = ', '.join(f"{b['materia']} ({b['hora_inicio']}-{b['hora_fin']})" for b in bloques_hoy)
        return None, f'Fuera de horario para el Grupo {grupo} hoy ({dia_hoy}). Clases: {horarios_txt}.'

    clase, entrada_dt = bloque_activo
    limite_dt = entrada_dt + timedelta(minutes=TOLERANCIA_MINUTOS)
    if ahora > limite_dt:
        return None, f"Tolerancia de 10 min agotada para {clase['materia']} (cerró a las {limite_dt.strftime('%H:%M')} hrs)."

    estado = 'Presente' if ahora <= entrada_dt else 'Retardo'
    turno = cfg.get('turno', 'Matutino')
    materia = clase['materia']

    actualizado = False
    for reg in asistencias:
        if reg.get('estudiante_id') == alumno['id'] and reg.get('fecha') == fecha_hoy and reg.get('materia') == materia:
            reg.update({'estado': estado, 'hora_registro': hora_actual_str, 'numero_lista': alumno['numero_lista'], 'turno': turno})
            actualizado = True
            break

    if not actualizado:
        asistencias.append({
            'estudiante_id': alumno['id'], 'semestre': alumno['semestre'], 'grupo': grupo,
            'turno': turno, 'materia': materia, 'numero_lista': alumno['numero_lista'],
            'nombre': alumno['nombre'], 'fecha': fecha_hoy, 'hora_registro': hora_actual_str, 'estado': estado
        })

    guardar_datos(ARCHIVO_ASISTENCIAS, asistencias)
    return {
        'nombre': alumno['nombre'], 'semestre': alumno['semestre'], 'grupo': grupo,
        'turno': turno, 'materia': materia, 'numero_lista': alumno['numero_lista'],
        'fecha': fecha_hoy, 'hora': hora_actual_str, 'hora_asignada': clase['hora_inicio'],
        'hora_limite': limite_dt.strftime('%H:%M'), 'estado': estado
    }, None


@bp_pin.route('/pase-automatico', methods=['GET', 'POST'])
def pase_automatico():
    comprobante = error = None
    if request.method == 'POST':
        pin = request.form.get('pin_ingresado', '').strip()
        comprobante, error = procesar_registro_pin(pin)
    return render_template('pase_automatico.html', comprobante=comprobante, error=error)