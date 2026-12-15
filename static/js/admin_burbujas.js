const PALETA_MATERIAS = [
    'linear-gradient(135deg, #6366f1 0%, #ec4899 100%)',
    'linear-gradient(135deg, #06b6d4 0%, #2563eb 100%)',
    'linear-gradient(135deg, #312e81 0%, #4f46e5 100%)',
    'linear-gradient(135deg, #7c3aed 0%, #db2777 100%)',
    'linear-gradient(135deg, #0284c7 0%, #4f46e5 100%)'
];

let listaBurbujas = (document.getElementById('materiasTextoOculto')?.value || '')
    .split(',').map(s => s.trim()).filter(Boolean);

const colorDeMateria = mat => {
    const idx = listaBurbujas.indexOf(mat);
    return idx >= 0 ? PALETA_MATERIAS[idx % PALETA_MATERIAS.length] : '';
};

function aplicarColorSelect(sel) {
    const tiene = sel.value !== '';
    sel.classList.toggle('con-materia', tiene);
    sel.style.background = tiene ? colorDeMateria(sel.value) : '';
}

function pintarBurbujas() {
    const cont = document.getElementById('contenedorBurbujas');
    const oculto = document.getElementById('materiasTextoOculto');
    if (!cont || !oculto) return;
    oculto.value = listaBurbujas.join(',');
    cont.innerHTML = listaBurbujas.length
        ? listaBurbujas.map((m, i) => `<span class="burbuja-materia" style="background:${colorDeMateria(m)}">${m}<button type="button" class="btn-quitar-burbuja" onclick="quitarBurbuja(${i})">×</button></span>`).join('')
        : '<span style="color:#4f46e5;font-size:13px;font-weight:600;">Escribe una materia en la barra de arriba para agregarla.</span>';
    document.querySelectorAll('.select-celda-horario').forEach(sel => {
        const val = sel.value;
        sel.innerHTML = '<option value="" style="color:#312e81;background:#fff;">+ Asignar</option>' +
            listaBurbujas.map(m => `<option value="${m}" style="color:#1e1b4b;background:#fff;" ${m === val ? 'selected' : ''}>${m}</option>`).join('');
        aplicarColorSelect(sel);
    });
}

function agregarBurbuja() {
    const inp = document.getElementById('inputBurbujaMateria');
    const mat = (inp?.value || '').trim();
    if (!mat) return;
    if (!listaBurbujas.includes(mat)) listaBurbujas.push(mat);
    inp.value = '';
    pintarBurbujas();
}

function quitarBurbuja(idx) {
    listaBurbujas.splice(idx, 1);
    pintarBurbujas();
}

document.addEventListener('change', e => {
    if (e.target.classList.contains('select-celda-horario')) aplicarColorSelect(e.target);
});

pintarBurbujas();