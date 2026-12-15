function copiarPin(pin, elemento) {
    navigator.clipboard.writeText(pin);
    const original = elemento.innerText;
    elemento.innerText = '¡Copiado!';
    setTimeout(() => { elemento.innerText = original; }, 1000);
}

const canvas = document.getElementById('graficaSemanal');
if (canvas) {
    new Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: JSON.parse(canvas.dataset.etiquetas),
            datasets: [
                { label: 'Presentes', data: JSON.parse(canvas.dataset.presentes), backgroundColor: '#10b981', borderRadius: 8 },
                { label: 'Retardos', data: JSON.parse(canvas.dataset.retardos), backgroundColor: '#f59e0b', borderRadius: 8 },
                { label: 'Ausentes', data: JSON.parse(canvas.dataset.ausentes), backgroundColor: '#f43f5e', borderRadius: 8 }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { position: 'top' } },
            scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
        }
    });
}