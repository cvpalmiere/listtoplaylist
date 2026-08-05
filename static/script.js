document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('playlist-form');
    const btnCreate = document.getElementById('btn-create');

    if (form) {
        form.addEventListener('submit', function() {
            btnCreate.disabled = true;
            btnCreate.textContent = 'Processando...';
        });
    }

    document.querySelectorAll('.coverflow-wrap').forEach(function(coverflow) {
        const slides = Array.from(coverflow.querySelectorAll('.cover-slide'));
        if (!slides.length) return;

        slides.forEach(function(s) {
            if (s.dataset.src) {
                s.style.backgroundImage = "url('" + s.dataset.src + "')";
            }
        });

        const order = ['pos-left', 'pos-center', 'pos-right'];
        setInterval(function() {
            const classes = slides.map(s => order.find(o => s.classList.contains(o)));
            slides.forEach((s, i) => {
                s.classList.remove(...order);
                const current = classes[i];
                const next = current === 'pos-right' ? 'pos-left'
                            : current === 'pos-left' ? 'pos-center'
                            : 'pos-right';
                s.classList.add(next);
            });
        }, 2600);
    });

    const coverArt = document.getElementById('cover-art');
    if (coverArt && coverArt.dataset.src) {
        coverArt.style.backgroundImage = "url('" + coverArt.dataset.src + "')";
    }

    const wrap = document.getElementById('cover-wrap');
    const art = document.getElementById('cover-art');
    if (wrap && art) {
        wrap.addEventListener('mousemove', function(e) {
            const r = wrap.getBoundingClientRect();
            const x = (e.clientX - r.left) / r.width - 0.5;
            const y = (e.clientY - r.top) / r.height - 0.5;
            art.style.transform = `rotateX(${-y * 16}deg) rotateY(${x * 16}deg) scale(1.03)`;
        });
        wrap.addEventListener('mouseleave', function() {
            art.style.transform = 'rotateX(6deg) rotateY(-10deg)';
        });
    }
});