const aMin = h => { const [hh, mm] = (h || '07:00').split(':').map(Number); return hh * 60 + mm; };
const aHora = m => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;

function generarModulos() {
    const ini = aMin(document.getElementById('cfgEntrada')?.value || '07:00');
    const fin = aMin(document.getElementById('cfgSalida')?.value || '13:00');
    const dur = Math.max(15, parseInt(document.getElementById('cfgDuracion')?.value) || 50);
    const recIni = aMin(document.getElementById('cfgRecesoIni')?.value || '09:30');
    const recDur = Math.max(0, parseInt(document.getElementById('cfgRecesoDur')?.value) || 0);
    let actual = ini, recesoPuesto = false, lista = [];
    while (actual + dur <= fin) {
        if (!recesoPuesto && recDur > 0 && actual >= recIni) {
            lista.push({ tipo: 'receso', ini: aHora(actual), fin: aHora(actual + recDur) });
            actual += recDur;
            recesoPuesto = true;
            continue;
        }
        lista.push({ tipo: 'clase', ini: aHora(actual), fin: aHora(actual + dur) });
        actual += dur;
    }
    return lista;
}

window.recalcularCuadricula = function(guardar = true) {
    const tbody = document.getElementById('cuerpoCuadriculaHorario');
    if (!tbody) return;
    tbody.innerHTML = '';
    generarModulos().forEach(mod => {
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
                    e.preventDefault();
                    td.classList.remove('sobre-drop');
                    const mat = e.dataTransfer.getData('text/plain');
                    if (mat) window.asignarCelda(dia, mod.ini, mod.fin, mat);
                };
                const encontrada = bloquesAsignados.find(b => b.dia === dia && b.hora_inicio === mod.ini);
                if (encontrada) {
                    td.innerHTML = `<div class="bloque-asignado"><span>${encontrada.materia}</span><button type="button" class="btn-quitar-celda" onclick="quitarCelda('${dia}','${mod.ini}')">×</button></div>`;
                }
                tr.appendChild(td);
            });
        }
        tbody.appendChild(tr);
    });
    if (guardar && typeof window.guardarEnServidor === 'function') window.guardarEnServidor();
};

window.asignarCelda = function(dia, ini, fin, materia) {
    bloquesAsignados = bloquesAsignados.filter(b => !(b.dia === dia && b.hora_inicio === ini));
    bloquesAsignados.push({ dia, materia, hora_inicio: ini, hora_fin: fin });
    window.recalcularCuadricula(true);
};

window.quitarCelda = function(dia, ini) {
    bloquesAsignados = bloquesAsignados.filter(b => !(b.dia === dia && b.hora_inicio === ini));
    window.recalcularCuadricula(true);
};

if (document.getElementById('constructorHorario')) window.recalcularCuadricula(false);