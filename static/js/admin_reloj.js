let relojHora = 7, relojMinuto = 0, relojAMPM = 'AM', relojModo = 'hora', relojDestino = 'entrada';

const formatear12H = val24 => {
    const [h24, m] = (val24 || '07:00').split(':').map(Number);
    const ap = h24 >= 12 ? 'PM' : 'AM';
    return `${String(h24 % 12 || 12).padStart(2, '0')}:${String(m).padStart(2, '0')} ${ap}`;
};

window.abrirRelojAlarma = function(destino = 'entrada') {
    relojDestino = destino;
    const mapa = { entrada: 'cfgEntrada', salida: 'cfgSalida', receso: 'cfgRecesoIni' };
    const actual = document.getElementById(mapa[destino])?.value || '07:00';
    const [h24, mm] = actual.split(':').map(Number);
    relojAMPM = h24 >= 12 ? 'PM' : 'AM';
    relojHora = h24 % 12 || 12;
    relojMinuto = mm;
    relojModo = 'hora';
    actualizarDisplayReloj();
    dibujarEsferaReloj();
    const modal = document.getElementById('modalReloj');
    if (modal) { modal.classList.add('activo'); modal.style.display = 'flex'; }
};

window.cambiarModoReloj = function(modo) { relojModo = modo; actualizarDisplayReloj(); dibujarEsferaReloj(); };
window.seleccionarAMPM = function(periodo) { relojAMPM = periodo; actualizarDisplayReloj(); };

function actualizarDisplayReloj() {
    const dispH = document.getElementById('dispHora'), dispM = document.getElementById('dispMinuto');
    if (!dispH || !dispM) return;
    dispH.innerText = String(relojHora).padStart(2, '0');
    dispM.innerText = String(relojMinuto).padStart(2, '0');
    dispH.classList.toggle('activo', relojModo === 'hora');
    dispM.classList.toggle('activo', relojModo === 'minuto');
    const paso = document.getElementById('relojPasoTexto');
    if (paso) paso.innerText = relojModo === 'hora' ? 'Paso 1: Selecciona la Hora' : 'Paso 2: Selecciona los Minutos';
    document.getElementById('btnAM')?.classList.toggle('activo', relojAMPM === 'AM');
    document.getElementById('btnPM')?.classList.toggle('activo', relojAMPM === 'PM');
}

function dibujarEsferaReloj() {
    const esfera = document.getElementById('esferaReloj'), manecilla = document.getElementById('manecillaReloj');
    if (!esfera || !manecilla) return;
    esfera.querySelectorAll('.reloj-numero').forEach(n => n.remove());
    const radio = 94, centro = 120;
    if (relojModo === 'hora') {
        for (let h = 1; h <= 12; h++) {
            const angulo = (h * 30 - 90) * (Math.PI / 180);
            const item = document.createElement('div');
            item.className = 'reloj-numero' + (h === relojHora ? ' seleccionado' : '');
            item.style.left = (centro + radio * Math.cos(angulo)) + 'px';
            item.style.top = (centro + radio * Math.sin(angulo)) + 'px';
            item.innerText = h;
            item.onclick = () => { relojHora = h; relojModo = 'minuto'; actualizarDisplayReloj(); dibujarEsferaReloj(); };
            esfera.appendChild(item);
        }
        manecilla.style.transform = `translateX(-50%) rotate(${(relojHora % 12) * 30}deg)`;
    } else {
        [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55].forEach((m, idx) => {
            const angulo = (idx * 30 - 90) * (Math.PI / 180);
            const item = document.createElement('div');
            item.className = 'reloj-numero' + (m === relojMinuto ? ' seleccionado' : '');
            item.style.left = (centro + radio * Math.cos(angulo)) + 'px';
            item.style.top = (centro + radio * Math.sin(angulo)) + 'px';
            item.innerText = String(m).padStart(2, '0');
            item.onclick = () => { relojMinuto = m; actualizarDisplayReloj(); dibujarEsferaReloj(); };
            esfera.appendChild(item);
        });
        manecilla.style.transform = `translateX(-50%) rotate(${relojMinuto * 6}deg)`;
    }
}

window.confirmarHoraAlarma = function() {
    let hora24 = relojHora;
    if (relojAMPM === 'PM' && hora24 !== 12) hora24 += 12;
    if (relojAMPM === 'AM' && hora24 === 12) hora24 = 0;
    const val24 = `${String(hora24).padStart(2, '0')}:${String(relojMinuto).padStart(2, '0')}`;
    const mapa = { entrada: 'cfgEntrada', salida: 'cfgSalida', receso: 'cfgRecesoIni' };
    const idCampo = mapa[relojDestino];
    const inputEl = document.getElementById(idCampo);
    const textoEl = document.getElementById('txt_' + idCampo);
    if (inputEl) inputEl.value = val24;
    if (textoEl) textoEl.innerText = formatear12H(val24);
    cerrarModal('modalReloj');
    if (typeof window.recalcularCuadricula === 'function') window.recalcularCuadricula(true);
};

window.cerrarModal = idModal => {
    const m = document.getElementById(idModal);
    if (m) { m.classList.remove('activo'); m.style.display = 'none'; }
};
window.cerrarModalFondo = (e, idModal) => { if (e.target.id === idModal) cerrarModal(idModal); };

['cfgEntrada', 'cfgSalida', 'cfgRecesoIni'].forEach(id => {
    const el = document.getElementById(id), txt = document.getElementById('txt_' + id);
    if (el && txt) txt.innerText = formatear12H(el.value);
});