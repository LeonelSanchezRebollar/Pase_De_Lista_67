from datetime import datetime, timedelta


def calcular_estadisticas_semanales(asistencias, estudiantes):
    hoy = datetime.now().date()
    inicio_semana = hoy - timedelta(days=hoy.weekday())
    dias = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes']

    etiquetas, presentes, retardos, ausentes = [], [], [], []
    tot_p = tot_r = tot_a = 0

    for i in range(5):
        dia = inicio_semana + timedelta(days=i)
        fecha_str = dia.strftime('%Y-%m-%d')
        etiquetas.append(f"{dias[i]} ({dia.strftime('%d/%m')})")

        regs = [a for a in asistencias if a.get('fecha') == fecha_str]
        p = sum(1 for r in regs if r.get('estado') == 'Presente')
        r = sum(1 for r in regs if r.get('estado') == 'Retardo')
        a = sum(1 for r in regs if r.get('estado') == 'Ausente')

        presentes.append(p)
        retardos.append(r)
        ausentes.append(a)
        tot_p += p
        tot_r += r
        tot_a += a

    return {
        'etiquetas': etiquetas,
        'presentes_dia': presentes,
        'retardos_dia': retardos,
        'ausentes_dia': ausentes,
        'total_presentes': tot_p,
        'total_retardos': tot_r,
        'total_ausentes': tot_a,
        'total_alumnos': len(estudiantes)
    }