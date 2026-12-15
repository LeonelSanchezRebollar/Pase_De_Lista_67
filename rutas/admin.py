from flask import Blueprint, render_template, request, redirect, url_for, session
from config import (
    ARCHIVO_ESTUDIANTES, ARCHIVO_ASISTENCIAS, ARCHIVO_HORARIOS,
    ADMIN_USUARIO, ADMIN_PASSWORD, GRUPOS_POR_SEMESTRE,
    TODOS_LOS_GRUPOS, DIAS_SEMANA, obtener_semestre_de_grupo
)
from datos import (
    cargar_datos, guardar_datos, cargar_horarios,
    generar_pin_unico, normalizar_texto, recalcular_numeros_lista
)
from estadisticas import calcular_estadisticas_semanales

bp_admin = Blueprint('bp_admin', __name__)


def calcular_modulos(entrada, salida, duracion, rec_ini, rec_dur):
    a_min = lambda h: int(h.split(':')[0]) * 60 + int(h.split(':')[1])
    a_hr = lambda m: f"{m // 60:02d}:{m % 60:02d}"
    ini, fin = a_min(entrada), a_min(salida)
    r_ini, actual, rec_puesto, lista = a_min(rec_ini), ini, False, []
    while actual + duracion <= fin:
        if not rec_puesto and rec_dur > 0 and actual >= r_ini:
            lista.append({'tipo': 'receso', 'ini': a_hr(actual), 'fin': a_hr(actual + rec_dur)})
            actual += rec_dur
            rec_puesto = True
            continue
        lista.append({'tipo': 'clase', 'ini': a_hr(actual), 'fin': a_hr(actual + duracion)})
        actual += duracion
    return lista


@bp_admin.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('admin_logueado'):
        return redirect(url_for('bp_admin.panel_admin'))
    error = None
    if request.method == 'POST':
        if request.form.get('usuario', '').strip() == ADMIN_USUARIO and request.form.get('password', '').strip() == ADMIN_PASSWORD:
            session['admin_logueado'] = True
            return redirect(url_for('bp_admin.panel_admin'))
        error = 'Usuario o contraseña incorrectos.'
    return render_template('login.html', error=error)


@bp_admin.route('/logout')
def logout():
    session.pop('admin_logueado', None)
    return redirect(url_for('bp_publico.bienvenida'))


@bp_admin.route('/admin', methods=['GET', 'POST'])
def panel_admin():
    if not session.get('admin_logueado'):
        return redirect(url_for('bp_admin.login'))
    estudiantes, asistencias, horarios = cargar_datos(ARCHIVO_ESTUDIANTES), cargar_datos(ARCHIVO_ASISTENCIAS), cargar_horarios()
    mensaje = error = None
    if request.method == 'POST':
        grupo, nombre = request.form.get('grupo', '').strip(), request.form.get('nombre', '').strip()
        semestre = obtener_semestre_de_grupo(grupo)
        if not semestre or not nombre:
            error = 'Selecciona un semestre y grupo válidos, y escribe el nombre completo.'
        elif any(e['grupo'] == grupo and normalizar_texto(e['nombre']) == normalizar_texto(nombre) for e in estudiantes):
            error = f'El estudiante "{nombre}" ya está registrado en el grupo {grupo}.'
        else:
            nuevo_id = max([e['id'] for e in estudiantes], default=0) + 1
            nuevo_pin = generar_pin_unico(estudiantes)
            estudiantes.append({'id': nuevo_id, 'semestre': semestre, 'grupo': grupo, 'numero_lista': 0, 'nombre': nombre, 'pin': nuevo_pin})
            recalcular_numeros_lista(estudiantes)
            guardar_datos(ARCHIVO_ESTUDIANTES, estudiantes)
            num = next((e['numero_lista'] for e in estudiantes if e['id'] == nuevo_id), 1)
            mensaje = f'Estudiante "{nombre}" agregado al grupo {grupo}. N° de lista: {num} | PIN: {nuevo_pin}'
    recalcular_numeros_lista(estudiantes)
    return render_template('admin.html', grupos_por_semestre=GRUPOS_POR_SEMESTRE, estudiantes=estudiantes, horarios=horarios, stats=calcular_estadisticas_semanales(asistencias, estudiantes), mensaje=mensaje, error=error)


@bp_admin.route('/admin/horarios', methods=['GET', 'POST'])
def admin_horarios():
    if not session.get('admin_logueado'):
        return redirect(url_for('bp_admin.login'))
    horarios = cargar_horarios()
    grupo_sel = request.values.get('grupo_cfg', '').strip()
    mensaje = None

    if request.method == 'POST' and grupo_sel in TODOS_LOS_GRUPOS:
        jor = {
            'entrada': request.form.get('entrada', '07:00'),
            'salida': request.form.get('salida', '13:00'),
            'duracion': max(15, int(request.form.get('duracion', 50) or 50)),
            'receso_ini': request.form.get('receso_ini', '09:30'),
            'receso_dur': max(0, int(request.form.get('receso_dur', 30) or 0))
        }
        materias = [m.strip() for m in request.form.get('materias_texto', '').split(',') if m.strip()]
        modulos = calcular_modulos(jor['entrada'], jor['salida'], jor['duracion'], jor['receso_ini'], jor['receso_dur'])
        bloques = []
        for mod in modulos:
            if mod['tipo'] == 'clase':
                for dia in DIAS_SEMANA:
                    mat = request.form.get(f"celda_{dia}_{mod['ini']}", '').strip()
                    if mat:
                        bloques.append({'id': len(bloques) + 1, 'dia': dia, 'materia': mat, 'hora_inicio': mod['ini'], 'hora_fin': mod['fin']})
        horarios[grupo_sel] = {'turno': request.form.get('turno', 'Matutino'), 'jornada': jor, 'materias_banco': materias, 'bloques': bloques}
        guardar_datos(ARCHIVO_HORARIOS, horarios)
        mensaje = f'Horario semestral del Grupo {grupo_sel} guardado correctamente ({len(bloques)} clases en la semana).'

    cfg = horarios.get(grupo_sel, {})
    jor = cfg.get('jornada', {'entrada': '07:00', 'salida': '13:00', 'duracion': 50, 'receso_ini': '09:30', 'receso_dur': 30})
    modulos = calcular_modulos(jor['entrada'], jor['salida'], jor['duracion'], jor['receso_ini'], jor['receso_dur']) if grupo_sel else []
    semestre_sel = obtener_semestre_de_grupo(grupo_sel) if grupo_sel in TODOS_LOS_GRUPOS else ''
    return render_template('admin_horarios_vista.html', grupos_por_semestre=GRUPOS_POR_SEMESTRE, dias_semana=DIAS_SEMANA, horarios=horarios, grupo_sel=grupo_sel, semestre_sel=semestre_sel, modulos=modulos, mensaje=mensaje)