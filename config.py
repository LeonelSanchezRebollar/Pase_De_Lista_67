ARCHIVO_ESTUDIANTES = 'estudiantes.json'
ARCHIVO_ASISTENCIAS = 'asistencias.json'
ARCHIVO_HORARIOS = 'horarios_grupos.json'

ADMIN_USUARIO = 'admin'
ADMIN_PASSWORD = '1234'

ANTICIPACION_MINUTOS = 5
TOLERANCIA_MINUTOS = 10

DIAS_SEMANA = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes']

GRUPOS_POR_SEMESTRE = {
    '1': ['101', '102', '103', '104', '105'],
    '2': ['201', '202', '203', '204', '205'],
    '3': ['301', '302', '303', '304', '305'],
    '4': ['401', '402', '403', '404', '405'],
    '5': ['501', '502', '503', '504', '505'],
    '6': ['601', '602', '603', '604', '605']
}

TODOS_LOS_GRUPOS = [g for lista in GRUPOS_POR_SEMESTRE.values() for g in lista]


def obtener_semestre_de_grupo(grupo):
    for semestre, grupos in GRUPOS_POR_SEMESTRE.items():
        if grupo in grupos:
            return semestre
    return ''