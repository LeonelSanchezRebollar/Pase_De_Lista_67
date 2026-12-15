const datosGruposPorSemestre = JSON.parse(document.getElementById('modalSemestre').dataset.grupos);
let semestreActualModal = '1';
let grupoAlumnoSeleccionado = '';

function abrirModalSemestre() {
    renderizarGruposModal(semestreActualModal);
    document.getElementById('modalSemestre').classList.add('activo');
}

function seleccionarSemestreModal(sem, boton) {
    semestreActualModal = sem;
    document.querySelectorAll('.btn-opcion-semestre').forEach(b => b.classList.remove('activo'));
    boton.classList.add('activo');
    renderizarGruposModal(sem);
}

function renderizarGruposModal(sem) {
    const contenedor = document.getElementById('contenedorBotonesGrupos');
    const titulo = document.getElementById('tituloGruposModal');
    titulo.innerText = `2. Elige el Grupo (${sem}° Semestre)`;
    contenedor.innerHTML = '';

    const grupos = datosGruposPorSemestre[sem] || [];
    grupos.forEach(g => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'btn-opcion-grupo' + (g === grupoAlumnoSeleccionado ? ' activo' : '');
        btn.innerText = `Grupo ${g}`;
        btn.onclick = function() {
            grupoAlumnoSeleccionado = g;
            document.getElementById('grupo_alumno').value = g;
            const txt = document.getElementById('texto_semestre_alumno');
            txt.innerText = `${sem}° Sem — Grupo ${g}`;
            txt.style.color = '#1e1b4b';
            txt.style.fontWeight = '700';
            cerrarModal('modalSemestre');
        };
        contenedor.appendChild(btn);
    });
}

function elegirSemestreHorario(numSemestre, boton) {
    document.querySelectorAll('.tab-semestre-btn').forEach(b => b.classList.remove('activo'));
    document.querySelectorAll('.bloque-semestre-panel').forEach(p => p.classList.remove('activo'));
    boton.classList.add('activo');
    document.getElementById('panel-semestre-' + numSemestre).classList.add('activo');
}

function cerrarModal(idModal) {
    document.getElementById(idModal).classList.remove('activo');
}

function cerrarModalFondo(e, idModal) {
    if (e.target.id === idModal) cerrarModal(idModal);
}