/**
 * organizations_detail.js — детальная страница организации
 * Загружает сотрудников и отзывы динамически; строит карусель и Yandex карту.
 */

const ORG_DATA  = window.ORG_DATA  || {};
const ORG_API   = (window.ORG_API  || 'http://localhost:5003').replace(/\/$/, '');

function escHtml(s) {
    return String(s ?? '')
        .replace(/&/g, '&amp;').replace(/</g, '&lt;')
        .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function starsHtml(rating) {
    const s = '★'.repeat(rating) + '☆'.repeat(5 - rating);
    return `<span class="stars">${s}</span>`;
}

// ============================================================
// Carousel
// ============================================================

(function initCarousel() {
    const track = document.getElementById('carousel-track');
    if (!track) return;
    const slides = track.querySelectorAll('.carousel__slide');
    if (slides.length <= 1) return;

    let current = 0;

    function goTo(idx) {
        current = (idx + slides.length) % slides.length;
        track.style.transform = `translateX(-${current * 100}%)`;
        document.querySelectorAll('.carousel__dot').forEach((d, i) => {
            d.classList.toggle('active', i === current);
        });
    }

    document.getElementById('carousel-prev')?.addEventListener('click', () => goTo(current - 1));
    document.getElementById('carousel-next')?.addEventListener('click', () => goTo(current + 1));
    document.querySelectorAll('.carousel__dot').forEach(dot => {
        dot.addEventListener('click', () => goTo(parseInt(dot.dataset.idx)));
    });
})();

// ============================================================
// Yandex Map (JS API 2.1)
// ============================================================

(function initMap() {
    const lat = ORG_DATA.latitude;
    const lng = ORG_DATA.longitude;
    if (!lat || !lng || !window.YANDEX_KEY) return;

    const mapEl = document.getElementById('ymap');
    if (!mapEl) return;

    const waitForYmaps = setInterval(() => {
        if (typeof ymaps === 'undefined' || !ymaps.ready) return;
        clearInterval(waitForYmaps);

        ymaps.ready(() => {
            const map = new ymaps.Map(mapEl, {
                center: [lat, lng],
                zoom: 15,
                controls: ['zoomControl', 'fullscreenControl'],
            });
            map.geoObjects.add(
                new ymaps.Placemark([lat, lng], {
                    balloonContent: escHtml(ORG_DATA.name || ''),
                }, {
                    preset: 'islands#redDotIcon',
                })
            );
        });
    }, 100);
})();

// ============================================================
// Employees
// ============================================================

async function loadEmployees() {
    const section = document.getElementById('employees-section');
    const grid    = document.getElementById('employees-public-grid');
    if (!section || !grid) return;

    try {
        const res  = await fetch(`${ORG_API}/api/orgs/${ORG_DATA.id}/employees`);
        const data = await res.json();
        if (!data.length) return;

        section.style.display = '';
        grid.innerHTML = data.map(emp => `
            <div class="employee-pub-card">
                ${emp.photo_url
                    ? `<img class="employee-pub-card__photo" src="${escHtml(emp.photo_url)}" alt="${escHtml(emp.full_name)}">`
                    : '<div class="employee-pub-card__no-photo">👤</div>'}
                <div class="employee-pub-card__name">${escHtml(emp.full_name)}</div>
                <div class="employee-pub-card__spec">${escHtml(emp.specialization)}</div>
                ${emp.experience_years != null
                    ? `<div class="employee-pub-card__exp">Стаж: ${emp.experience_years} лет</div>`
                    : ''}
            </div>
        `).join('');
    } catch { /* silent */ }
}

// ============================================================
// Reviews
// ============================================================

async function loadReviews() {
    const container = document.getElementById('reviews-public');
    if (!container) return;

    try {
        const res  = await fetch(`${ORG_API}/api/orgs/${ORG_DATA.id}/reviews`);
        const data = await res.json();

        if (!data.count) {
            container.innerHTML = '<p style="color:var(--text-muted)">Отзывов пока нет</p>';
            return;
        }

        container.innerHTML = data.items.map(r => {
            const date = r.created_at ? new Date(r.created_at).toLocaleDateString('ru-RU') : '';
            return `<div class="review-card">
                <div class="review-card__header">
                    <strong>${escHtml(r.user_name)}</strong>
                    ${starsHtml(r.rating)}
                    <small style="color:var(--text-muted)">${date}</small>
                </div>
                ${r.comment ? `<p class="review-card__text">${escHtml(r.comment)}</p>` : ''}
            </div>`;
        }).join('');
    } catch { /* silent */ }
}

// ============================================================
// Init
// ============================================================

loadEmployees();
loadReviews();
