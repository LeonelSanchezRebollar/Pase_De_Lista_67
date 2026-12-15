import os
import json
import random
import unicodedata
from config import (
    ARCHIVO_ESTUDIANTES, ARCHIVO_ASISTENCIAS,
    ARCHIVO_HORARIOS, TODOS_LOS_GRUPOS
)


def normalizar_texto(texto):
    texto_limpio = unicodedata.normalize('NFD', texto.strip().lower())
    return ''.join(c for c in texto_limpio if unicodedata.category(c) != 'Mn')


def recalcular_numeros_lista(estudiantes):
    estudiantes.sort(key=lambda e: (e['grupo'], normalizar_texto(e['nombre'])))
    contadores = {}
    for est in estudiantes:
        grp = est['grupo']
        contadores[grp] = contadores.get(grp, 0) + 1
        est['numero_lista'] = contadores[grp]
    return estudiantes


def cargar_datos(archivo):
    if os.path.exists(archivo):
        with open(archivo, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []


def guardar_datos(archivo, datos):
    with open(archivo, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)


def cargar_horarios():
    horarios = {}
    if os.path.exists(ARCHIVO_HORARIOS):
        with open(ARCHIVO_HORARIOS, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                if isinstance(data, dict):
                    horarios = data
            except json.JSONDecodeError:
                horarios = {}

    actualizado = False
    for grupo in TODOS_LOS_GRUPOS:
        if grupo not in horarios or not isinstance(horarios[grupo], dict):
            horarios[grupo] = {'turno': 'Matutino', 'bloques': []}
            actualizado = True
        elif 'bloques' not in horarios[grupo]:
            horarios[grupo] = {'turno': horarios[grupo].get('turno', 'Matutino'), 'bloques': []}
            actualizado = True

    if actualizado or not os.path.exists(ARCHIVO_HORARIOS):
        guardar_datos(ARCHIVO_HORARIOS, horarios)
    return horarios


def generar_pin_unico(estudiantes):
    pines = {str(e.get('pin')) for e in estudiantes if e.get('pin')}
    while True:
        pin = f"{random.randint(1000, 9999)}"
        if pin not in pines:
            return pin


def inicializar_datos_base():
    cargar_horarios()
    if not os.path.exists(ARCHIVO_ESTUDIANTES):
        iniciales = [
            {'id': 1, 'semestre': '1', 'grupo': '101', 'numero_lista': 1, 'nombre': 'Aguilar Mendoza Sofía', 'pin': '1011'},
            {'id': 2, 'semestre': '1', 'grupo': '101', 'numero_lista': 2, 'nombre': 'Castillo Pérez Diego', 'pin': '1012'},
            {'id': 3, 'semestre': '3', 'grupo': '302', 'numero_lista': 1, 'nombre': 'Gómez Herrera Valeria', 'pin': '3021'},
            {'id': 4, 'semestre': '6', 'grupo': '601', 'numero_lista': 1, 'nombre': 'Ramírez Torres Alejandro', 'pin': '6011'}
        ]
        recalcular_numeros_lista(iniciales)
        guardar_datos(ARCHIVO_ESTUDIANTES, iniciales)
    else:
        estudiantes = cargar_datos(ARCHIVO_ESTUDIANTES)
        for est in estudiantes:
            if not est.get('pin'):
                est['pin'] = generar_pin_unico(estudiantes)
        recalcular_numeros_lista(estudiantes)
        guardar_datos(ARCHIVO_ESTUDIANTES, estudiantes)

    if not os.path.exists(ARCHIVO_ASISTENCIAS):
        guardar_datos(ARCHIVO_ASISTENCIAS, [])