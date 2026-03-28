/**
 * organizations_list.js — публичный список организаций
 */

const ORG_TYPE    = window.ORG_TYPE    || 'pharmacy';
const ORG_API     = (window.ORG_API    || 'http://localhost:5003').replace(/\/$/, '');
const DETAIL_BASE = window.DETAIL_BASE || '#';

function escHtml(s) {
    return String(s ?? '')
        .replace(/&/g, '&amp;').replace(/</g, '&lt;')
        .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function starsHtml(avg) {
    if (!avg) return '<span style="color:var(--text-muted)">нет оценок</span>';
    const full = Math.round(avg);
    let s = '';
    for (let i = 1; i <= 5; i++) s += i <= full ? '★' : '☆';
    return `<span class="stars">${s}</span> <span style="font-size:13px;color:var(--text-muted)">${avg}</span>`;
}

function detailUrl(orgId) {
    return DETAIL_BASE.replace('_ID_', orgId);
}

async function loadOrgs(search = '') {
    const grid = document.getElementById('cards-grid');
    grid.innerHTML = '<p style="color:var(--text-muted);text-align:center;padding:48px 0">Загрузка...</p>';

    const params = new URLSearchParams({ org_type: ORG_TYPE, is_active: 'true' });
    if (search) params.set('search', search);

    try {
        const res  = await fetch(`${ORG_API}/api/orgs/?${params}`);
        const data = await res.json();

        if (!data.length) {
            grid.innerHTML = '<p style="color:var(--text-muted);text-align:center;padding:48px 0">Ничего не найдено</p>';
            return;
        }

        grid.innerHTML = data.map(org => {
            const logoHtml = org.logo_url
                ? `<img class="org-card__logo" src="${escHtml(org.logo_url)}" alt="${escHtml(org.name)}">`
                : '<div class="org-card__logo org-card__logo--empty">🏥</div>';

            return `<a class="org-card" href="${escHtml(detailUrl(org.id))}">
                ${logoHtml}
                <div class="org-card__body">
                    <div class="org-card__name">${escHtml(org.name)}</div>
                    <div class="org-card__address">📍 ${escHtml(org.address)}</div>
                    <div class="org-card__rating">${starsHtml(org.avg_rating)}
                        ${org.review_count ? `<span style="font-size:12px;color:var(--text-muted)">(${org.review_count})</span>` : ''}
                    </div>
                </div>
                <div class="org-card__arrow">&rsaquo;</div>
            </a>`;
        }).join('');
    } catch {
        grid.innerHTML = '<p style="color:var(--danger);text-align:center;padding:48px 0">Ошибка загрузки данных</p>';
    }
}

let searchTimer;
document.getElementById('search')?.addEventListener('input', e => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => loadOrgs(e.target.value.trim()), 300);
});

loadOrgs();
