from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for
from config import (
    ARCHIVO_ESTUDIANTES, ARCHIVO_ASISTENCIAS,
    GRUPOS_POR_SEMESTRE, obtener_semestre_de_grupo
)
from datos import cargar_datos, guardar_datos, cargar_horarios

bp_publico = Blueprint('bp_publico', __name__)


@bp_publico.route('/')
def bienvenida():
    return render_template('bienvenida.html')


@bp_publico.route('/grupos')
def inicio():
    horarios = cargar_horarios()
    return render_template(
        'index.html',
        semestres=GRUPOS_POR_SEMESTRE,
        grupos_por_semestre=GRUPOS_POR_SEMESTRE,
        horarios=horarios
    )


@bp_publico.route('/lista/<grupo>', methods=['GET', 'POST'])
def pasar_lista(grupo):
    semestre = obtener_semestre_de_grupo(grupo)
    if not semestre:
        return redirect(url_for('bp_publico.inicio'))

    estudiantes = cargar_datos(ARCHIVO_ESTUDIANTES)
    asistencias = cargar_datos(ARCHIVO_ASISTENCIAS)
    horarios = cargar_horarios()
    cfg = horarios.get(grupo, {'turno': 'Matutino', 'bloques': []})
    resumen_materias = ', '.join({b['materia'] for b in cfg.get('bloques', [])}) or 'Sin horario asignado'

    alumnos = sorted([e for e in estudiantes if e['grupo'] == grupo], key=lambda x: x['numero_lista'])
    fecha_hoy = datetime.now().strftime('%Y-%m-%d')
    mensaje = None

    if request.method == 'POST':
        fecha_sel = request.form.get('fecha', fecha_hoy)
        hora_act = datetime.now().strftime('%H:%M:%S')
        asistencias = [a for a in asistencias if not (a['grupo'] == grupo and a['fecha'] == fecha_sel)]

        for al in alumnos:
            estado = request.form.get(f"estado_{al['id']}", 'Ausente')
            asistencias.append({
                'estudiante_id': al['id'], 'semestre': semestre, 'grupo': grupo,
                'turno': cfg.get('turno', 'Matutino'), 'materia': resumen_materias,
                'numero_lista': al['numero_lista'], 'nombre': al['nombre'],
                'fecha': fecha_sel, 'hora_registro': hora_act, 'estado': estado
            })

        guardar_datos(ARCHIVO_ASISTENCIAS, asistencias)
        mensaje = f'Asistencia del grupo {grupo} guardada correctamente.'
        fecha_hoy = fecha_sel

    estados_hoy = {a['estudiante_id']: a['estado'] for a in asistencias if a['grupo'] == grupo and a['fecha'] == fecha_hoy}
    cfg_vista = {'turno': cfg.get('turno', 'Matutino'), 'materia': resumen_materias, 'bloques': cfg.get('bloques', [])}
    return render_template(
        'lista.html', semestre=semestre, grupo=grupo, config_grupo=cfg_vista,
        alumnos=alumnos, fecha_hoy=fecha_hoy, estados_hoy=estados_hoy, mensaje=mensaje
    )


@bp_publico.route('/historial')
def historial():
    asistencias = cargar_datos(ARCHIVO_ASISTENCIAS)
    grupo_f = request.args.get('grupo', '')
    fecha_f = request.args.get('fecha', '')

    filtrados = [r for r in asistencias if (not grupo_f or r['grupo'] == grupo_f) and (not fecha_f or r['fecha'] == fecha_f)]
    filtrados.sort(key=lambda x: (x['fecha'], x['grupo'], x['numero_lista']), reverse=True)

    return render_template(
        'historial.html', registros=filtrados, semestres=GRUPOS_POR_SEMESTRE,
        grupos_por_semestre=GRUPOS_POR_SEMESTRE, grupo_filtro=grupo_f, fecha_filtro=fecha_f
    )