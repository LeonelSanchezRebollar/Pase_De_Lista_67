const DIAS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes'];
let materiasBanco = [], bloquesAsignados = [];

const aMin = h => { const [hh, mm] = (h || '07:00').split(':').map(Number); return hh * 60 + mm; };
const aHora = m => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;

function renderBanco() {
    const cont = document.getElementById('contenedorBancoMaterias');
    if (!cont) return;
    cont.innerHTML = materiasBanco.length ? '' : '<span style="color:#64748b;font-size:13px;">Escribe una materia arriba y pulsa + Crear Bloque.</span>';
    materiasBanco.forEach((mat, i) => {
        const chip = document.createElement('div');
        chip.className = 'bloque-materia-chip';
        chip.draggable = true;
        chip.ondragstart = e => e.dataTransfer.setData('text/plain', mat);
        chip.innerHTML = `<span>☰ ${mat}</span><button type="button" class="btn-borrar-chip" onclick="eliminarMateriaBanco(${i})">×</button>`;
        cont.appendChild(chip);
    });
}

function agregarMateriaBanco() {
    const inp = document.getElementById('inputNuevaMateria');
    const nombre = (inp ? inp.value : '').trim();
    if (!nombre) return;
    if (!materiasBanco.includes(nombre)) materiasBanco.push(nombre);
    inp.value = '';
    renderBanco();
    guardarEnServidor();
}

function eliminarMateriaBanco(idx) {
    materiasBanco.splice(idx, 1);
    renderBanco();
    guardarEnServidor();
}

function recalcularCuadricula(guardar = true) {
    const tbody = document.getElementById('cuerpoCuadriculaHorario');
    if (!tbody) return;
    const ini = aMin(document.getElementById('cfgEntrada')?.value || '07:00');
    const fin = aMin(document.getElementById('cfgSalida')?.value || '13:00');
    const dur = Math.max(15, parseInt(document.getElementById('cfgDuracion')?.value) || 50);
    const recIni = aMin(document.getElementById('cfgRecesoIni')?.value || '09:30');
    const recDur = Math.max(0, parseInt(document.getElementById('cfgRecesoDur')?.value) || 0);
    let actual = ini, recesoPuesto = false, modulos = [];
    while (actual + dur <= fin) {
        if (!recesoPuesto && recDur > 0 && actual >= recIni) {
            modulos.push({ tipo: 'receso', ini: aHora(actual), fin: aHora(actual + recDur) });
            actual += recDur; recesoPuesto = true; continue;
        }
        modulos.push({ tipo: 'clase', ini: aHora(actual), fin: aHora(actual + dur) });
        actual += dur;
    }
    tbody.innerHTML = '';
    modulos.forEach(mod => {
        const tr = document.createElement('tr');
        if (mod.tipo === 'receso') {
            tr.className = 'fila-receso';
            tr.innerHTML = `<td colspan="6">☕ RECESO (${mod.ini} – ${mod.fin} hrs)</td>`;
        } else {
            tr.innerHTML = `<td class="celda-hora-modulo">${mod.ini} – ${mod.fin}</td>`;
            DIAS.forEach(dia => {
                const td = document.createElement('td');
                td.className = 'celda-drop';
                td.ondragover = e => { e.preventDefault(); td.classList.add('sobre-drop'); };
                td.ondragleave = () => td.classList.remove('sobre-drop');
                td.ondrop = e => {
                    e.preventDefault(); td.classList.remove('sobre-drop');
                    const mat = e.dataTransfer.getData('text/plain');
                    if (mat) { bloquesAsignados = bloquesAsignados.filter(b => !(b.dia === dia && b.hora_inicio === mod.ini)); bloquesAsignados.push({ dia, materia: mat, hora_inicio: mod.ini, hora_fin: mod.fin }); recalcularCuadricula(true); }
                };
                const enc = bloquesAsignados.find(b => b.dia === dia && b.hora_inicio === mod.ini);
                if (enc) td.innerHTML = `<div class="bloque-asignado"><span>${enc.materia}</span><button type="button" class="btn-quitar-celda" onclick="quitarCelda('${dia}','${mod.ini}')">×</button></div>`;
                tr.appendChild(td);
            });
        }
        tbody.appendChild(tr);
    });
    if (guardar) guardarEnServidor();
}

function quitarCelda(dia, ini) { bloquesAsignados = bloquesAsignados.filter(b => !(b.dia === dia && b.hora_inicio === ini)); recalcularCuadricula(true); }

function guardarEnServidor() {
    const box = document.getElementById('constructorHorario');
    if (!box) return;
    const badge = document.getElementById('estadoGuardadoDrag');
    if (badge) badge.innerText = 'Guardando...';
    const jornada = { entrada: document.getElementById('cfgEntrada').value, salida: document.getElementById('cfgSalida').value, duracion: parseInt(document.getElementById('cfgDuracion').value) || 50, receso_ini: document.getElementById('cfgRecesoIni').value, receso_dur: parseInt(document.getElementById('cfgRecesoDur').value) || 0 };
    fetch('/admin/horarios/guardar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ grupo: box.dataset.grupo, turno: document.getElementById('cfgTurno').value, jornada, materias_banco: materiasBanco, bloques: bloquesAsignados }) }).then(() => { if (badge) badge.innerText = '✓ Guardado'; });
}

const elJson = document.getElementById('datosConfigHorario');
if (elJson) { const c = JSON.parse(elJson.textContent); materiasBanco = c.materias_banco || []; bloquesAsignados = c.bloques || []; renderBanco(); recalcularCuadricula(false); }