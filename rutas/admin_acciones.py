from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session
from config import ARCHIVO_ESTUDIANTES, ARCHIVO_ASISTENCIAS, ARCHIVO_HORARIOS, GRUPOS_POR_SEMESTRE
from datos import cargar_datos, guardar_datos, cargar_horarios, generar_pin_unico, recalcular_numeros_lista

bp_admin_acc = Blueprint('bp_admin_acc', __name__)


@bp_admin_acc.route('/admin/eliminar-horario/<grupo>/<int:bloque_id>', methods=['POST'])
def eliminar_bloque_horario(grupo, bloque_id):
    if not session.get('admin_logueado'):
        return redirect(url_for('bp_admin.login'))
    horarios = cargar_horarios()
    if grupo in horarios:
        bloques = [b for b in horarios[grupo].get('bloques', []) if b.get('id') != bloque_id]
        for idx, b in enumerate(bloques, 1):
            b['id'] = idx
        horarios[grupo]['bloques'] = bloques
        guardar_datos(ARCHIVO_HORARIOS, horarios)
    return redirect(f"/admin/horarios?grupo_cfg={grupo}&eliminado=1")


@bp_admin_acc.route('/admin/consultas')
def admin_consultas():
    if not session.get('admin_logueado'):
        return redirect(url_for('bp_admin.login'))

    estudiantes = cargar_datos(ARCHIVO_ESTUDIANTES)
    asistencias = cargar_datos(ARCHIVO_ASISTENCIAS)
    horarios = cargar_horarios()

    grupo_sel = request.args.get('grupo', '')
    materia_sel = request.args.get('materia', '')
    fecha_sel = request.args.get('fecha', datetime.now().strftime('%Y-%m-%d'))

    materias_set = set()
    for g, cfg in horarios.items():
        if not grupo_sel or g == grupo_sel:
            for b in cfg.get('bloques', []):
                if b.get('materia'):
                    materias_set.add(b['materia'])
    materias_disponibles = sorted(materias_set)

    filtrados = sorted(
        [e for e in estudiantes if (not grupo_sel or e['grupo'] == grupo_sel)],
        key=lambda x: (x['grupo'], x['numero_lista'])
    )

    regs = {}
    for a in asistencias:
        if a.get('fecha') == fecha_sel:
            if not materia_sel or a.get('materia') == materia_sel:
                regs[a['estudiante_id']] = a

    detalle = []
    for al in filtrados:
        reg = regs.get(al['id'])
        cfg = horarios.get(al['grupo'], {'turno': 'Matutino', 'bloques': []})
        materias_grp = ', '.join({b['materia'] for b in cfg.get('bloques', [])}) or 'Sin horario'
        detalle.append({
            'id': al['id'],
            'semestre': al['semestre'], 'grupo': al['grupo'],
            'turno': reg['turno'] if reg and reg.get('turno') else cfg['turno'],
            'materia': reg['materia'] if reg and reg.get('materia') else (materia_sel or materias_grp),
            'numero_lista': al['numero_lista'], 'nombre': al['nombre'], 'pin': al.get('pin', '----'),
            'estado': reg['estado'] if reg else 'Sin registro',
            'hora': reg['hora_registro'] if reg else '--:--:--'
        })

    return render_template(
        'admin_consultas.html', semestres=GRUPOS_POR_SEMESTRE,
        grupos_por_semestre=GRUPOS_POR_SEMESTRE, detalle=detalle,
        grupo_sel=grupo_sel, materia_sel=materia_sel,
        materias_disponibles=materias_disponibles, fecha_sel=fecha_sel
    )


@bp_admin_acc.route('/admin/cambiar-estado', methods=['POST'])
def cambiar_estado_manual():
    if not session.get('admin_logueado'):
        return redirect(url_for('bp_admin.login'))

    estudiante_id = int(request.form.get('estudiante_id'))
    nuevo_estado = request.form.get('nuevo_estado', 'Presente')
    grupo_sel = request.form.get('grupo', '')
    materia_sel = request.form.get('materia', '')
    fecha_sel = request.form.get('fecha', datetime.now().strftime('%Y-%m-%d'))

    estudiantes = cargar_datos(ARCHIVO_ESTUDIANTES)
    asistencias = cargar_datos(ARCHIVO_ASISTENCIAS)
    horarios = cargar_horarios()

    actualizado = False
    for a in asistencias:
        if a.get('estudiante_id') == estudiante_id and a.get('fecha') == fecha_sel:
            if not materia_sel or a.get('materia') == materia_sel:
                a['estado'] = nuevo_estado
                actualizado = True
                break

    if not actualizado:
        al = next((e for e in estudiantes if e['id'] == estudiante_id), None)
        if al:
            cfg = horarios.get(al['grupo'], {'turno': 'Matutino', 'bloques': []})
            materias_grp = ', '.join({b['materia'] for b in cfg.get('bloques', [])}) or 'Sin horario'
            asistencias.append({
                'estudiante_id': al['id'],
                'grupo': al['grupo'],
                'semestre': al['semestre'],
                'turno': cfg['turno'],
                'materia': materia_sel if materia_sel else materias_grp,
                'fecha': fecha_sel,
                'hora_registro': datetime.now().strftime('%H:%M:%S'),
                'estado': nuevo_estado
            })

    guardar_datos(ARCHIVO_ASISTENCIAS, asistencias)
    return redirect(url_for('bp_admin_acc.admin_consultas', grupo=grupo_sel, materia=materia_sel, fecha=fecha_sel))


@bp_admin_acc.route('/admin/regenerar-pin/<int:estudiante_id>', methods=['POST'])
def regenerar_pin(estudiante_id):
    if not session.get('admin_logueado'):
        return redirect(url_for('bp_admin.login'))
    estudiantes = cargar_datos(ARCHIVO_ESTUDIANTES)
    for est in estudiantes:
        if est['id'] == estudiante_id:
            est['pin'] = generar_pin_unico(estudiantes)
            break
    guardar_datos(ARCHIVO_ESTUDIANTES, estudiantes)
    return redirect(url_for('bp_admin.panel_admin'))


@bp_admin_acc.route('/admin/eliminar/<int:estudiante_id>', methods=['POST'])
def eliminar_estudiante(estudiante_id):
    if not session.get('admin_logueado'):
        return redirect(url_for('bp_admin.login'))
    estudiantes = [e for e in cargar_datos(ARCHIVO_ESTUDIANTES) if e['id'] != estudiante_id]
    recalcular_numeros_lista(estudiantes)
    guardar_datos(ARCHIVO_ESTUDIANTES, estudiantes)
    return redirect(url_for('bp_admin.panel_admin'))


@bp_admin_acc.route('/admin/cerrar-clase', methods=['POST'])
def cerrar_clase():
    if not session.get('admin_logueado'):
        return redirect(url_for('bp_admin.login'))

    grupo_sel = request.form.get('grupo', '')
    materia_sel = request.form.get('materia', '')
    fecha_sel = request.form.get('fecha', datetime.now().strftime('%Y-%m-%d'))

    estudiantes = cargar_datos(ARCHIVO_ESTUDIANTES)
    asistencias = cargar_datos(ARCHIVO_ASISTENCIAS)
    horarios = cargar_horarios()

    ya_registrados = {
        a['estudiante_id']
        for a in asistencias
        if a.get('fecha') == fecha_sel and (not materia_sel or a.get('materia') == materia_sel)
    }
    hora_actual = datetime.now().strftime('%H:%M:%S')
    nuevos = 0

    for al in estudiantes:
        if grupo_sel and al.get('grupo') != grupo_sel:
            continue
        if al['id'] not in ya_registrados:
            cfg = horarios.get(al['grupo'], {'turno': 'Matutino', 'bloques': []})
            materias_grp = ', '.join({b['materia'] for b in cfg.get('bloques', [])}) or 'Sin horario'
            asistencias.append({
                'estudiante_id': al['id'],
                'grupo': al['grupo'],
                'semestre': al['semestre'],
                'turno': cfg['turno'],
                'materia': materia_sel if materia_sel else materias_grp,
                'fecha': fecha_sel,
                'hora_registro': hora_actual,
                'estado': 'Ausente'
            })
            nuevos += 1

    if nuevos > 0:
        guardar_datos(ARCHIVO_ASISTENCIAS, asistencias)

    return redirect(url_for('bp_admin_acc.admin_consultas', grupo=grupo_sel, materia=materia_sel, fecha=fecha_sel))