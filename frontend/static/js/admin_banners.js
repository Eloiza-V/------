/* ================================================================
   admin_banners.js — управление рекламными баннерами
   Прямые запросы к сервисам через CORS.
================================================================ */

const AD_SERVICE   = 'http://localhost:5006';
const MINIO_SERVICE = 'http://localhost:5007';

// ── Утилиты ───────────────────────────────────────────────────────────────────

async function apiFetch(path, options = {}) {
    const resp = await fetch(AD_SERVICE + path, {
        headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
        ...options,
    });
    const data = await resp.json().catch(() => ({}));
    return { ok: resp.ok, status: resp.status, data };
}

async function uploadImage(file, prefix) {
    const fd = new FormData();
    fd.append('file', file);
    fd.append('prefix', prefix);
    const resp = await fetch(MINIO_SERVICE + '/api/media/upload', { method: 'POST', body: fd });
    if (!resp.ok) return null;
    return await resp.json(); // {object_name, url}
}

function showToast(msg, type = 'success') {
    const el = document.createElement('div');
    el.className = `toast toast--${type}`;
    el.textContent = msg;
    document.getElementById('toast-container').appendChild(el);
    setTimeout(() => { el.style.opacity = '0'; el.style.transition = 'opacity 0.4s'; }, 2700);
    setTimeout(() => el.remove(), 3200);
}

function openModal(id)  { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }
function closeAllModals() {
    document.querySelectorAll('.modal.open').forEach(m => m.classList.remove('open'));
}

// ── Drop-zone helper ──────────────────────────────────────────────────────────

function initDropZone(dropId, fileId, previewId) {
    const drop = document.getElementById(dropId);
    const file = document.getElementById(fileId);
    const preview = document.getElementById(previewId);

    drop.addEventListener('click', () => file.click());
    drop.addEventListener('dragover', e => { e.preventDefault(); drop.classList.add('drag-over'); });
    drop.addEventListener('dragleave', () => drop.classList.remove('drag-over'));
    drop.addEventListener('drop', e => {
        e.preventDefault();
        drop.classList.remove('drag-over');
        const f = e.dataTransfer.files[0];
        if (f) setPreview(file, preview, f);
    });
    file.addEventListener('change', () => {
        if (file.files[0]) setPreview(file, preview, file.files[0]);
    });
}

function setPreview(fileInput, previewEl, file) {
    const dt = new DataTransfer();
    dt.items.add(file);
    fileInput.files = dt.files;
    const reader = new FileReader();
    reader.onload = e => { previewEl.src = e.target.result; previewEl.style.display = 'block'; };
    reader.readAsDataURL(file);
}

// ── Статистика ────────────────────────────────────────────────────────────────

async function loadStats() {
    const { ok, data } = await apiFetch('/api/banners/stats');
    if (!ok) return;
    document.getElementById('stat-total').textContent   = data.total   ?? '—';
    document.getElementById('stat-active').textContent  = data.active  ?? '—';
    document.getElementById('stat-inactive').textContent = data.inactive ?? '—';
    document.getElementById('stat-clicks').textContent  = data.total_clicks ?? '—';
}

// ── Список баннеров ───────────────────────────────────────────────────────────

async function loadBanners() {
    const gridActive   = document.getElementById('grid-active');
    const gridInactive = document.getElementById('grid-inactive');
    gridActive.innerHTML   = '<div class="section-empty">Загрузка…</div>';
    gridInactive.innerHTML = '<div class="section-empty">Загрузка…</div>';

    const { ok, data } = await apiFetch('/api/banners/');
    if (!ok) {
        gridActive.innerHTML   = '<div class="section-empty">Ошибка загрузки</div>';
        gridInactive.innerHTML = '<div class="section-empty">Ошибка загрузки</div>';
        return;
    }

    const banners = data.banners || [];
    const active   = banners.filter(b => b.is_active);
    const inactive = banners.filter(b => !b.is_active);

    document.getElementById('count-active').textContent   = active.length;
    document.getElementById('count-inactive').textContent = inactive.length;

    gridActive.innerHTML   = active.length   ? active.map(renderCard).join('')   : '<div class="section-empty">Нет активных баннеров</div>';
    gridInactive.innerHTML = inactive.length ? inactive.map(renderCard).join('') : '<div class="section-empty">Нет неактивных баннеров</div>';
}

function renderCard(b) {
    const inactive = b.is_active ? '' : ' banner-card--inactive';
    const imgBlock = b.image_url
        ? `<img class="banner-card__preview" src="${escHtml(b.image_url)}" alt="Баннер">`
        : `<div class="banner-card__preview-placeholder">Нет изображения</div>`;
    const toggleBtn = b.is_active
        ? `<button class="btn btn--outline btn--sm" onclick="toggleBanner('${b.id}')">Деактивировать</button>`
        : `<button class="btn btn--primary btn--sm" onclick="toggleBanner('${b.id}')">Активировать</button>`;
    return `
    <div class="banner-card${inactive}" id="card-${b.id}">
        ${imgBlock}
        <div class="banner-card__body">
            <div class="banner-card__link">${escHtml(b.link_url)}</div>
            ${b.description ? `<div class="banner-card__desc">${escHtml(b.description)}</div>` : ''}
            <div class="banner-card__meta">
                <span> Кликов: ${b.clicks_count}</span>
            </div>
            <div class="banner-card__actions">
                <button class="btn btn--outline btn--sm" onclick='openEditModal(${JSON.stringify(b).replace(/'/g, "&#39;")})'>Редактировать</button>
                ${toggleBtn}
                <button class="btn btn--danger btn--sm" onclick="openDeleteModal('${b.id}')">Удалить</button>
            </div>
        </div>
    </div>`;
}

function escHtml(s) {
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// ── Создать ───────────────────────────────────────────────────────────────────

document.getElementById('btn-create').addEventListener('click', () => {
    document.getElementById('c-link_url').value    = '';
    document.getElementById('c-description').value = '';
    document.getElementById('c-file').value        = '';
    document.getElementById('c-preview').style.display = 'none';
    document.getElementById('c-err-image').textContent    = '';
    document.getElementById('c-err-link_url').textContent = '';
    document.getElementById('c-error').style.display = 'none';
    openModal('modal-create');
});

document.getElementById('c-submit').addEventListener('click', async () => {
    const link_url    = document.getElementById('c-link_url').value.trim();
    const description = document.getElementById('c-description').value.trim();
    const fileInput   = document.getElementById('c-file');

    document.getElementById('c-err-image').textContent    = '';
    document.getElementById('c-err-link_url').textContent = '';
    document.getElementById('c-error').style.display = 'none';

    let valid = true;
    if (!fileInput.files[0]) { document.getElementById('c-err-image').textContent = 'Выберите изображение'; valid = false; }
    if (!link_url)           { document.getElementById('c-err-link_url').textContent = 'Укажите ссылку'; valid = false; }
    if (!valid) return;

    const btn = document.getElementById('c-submit');
    btn.disabled = true;

    const uploaded = await uploadImage(fileInput.files[0], 'ads');
    if (!uploaded) {
        document.getElementById('c-error').style.display = '';
        document.getElementById('c-error').textContent = 'Ошибка загрузки изображения';
        btn.disabled = false;
        return;
    }

    const { ok, data } = await apiFetch('/api/banners/', {
        method: 'POST',
        body: JSON.stringify({ image_object_name: uploaded.object_name, link_url, description: description || null }),
    });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-create');
        showToast('Баннер создан');
        loadBanners(); loadStats();
    } else {
        document.getElementById('c-error').style.display = '';
        document.getElementById('c-error').textContent = data.error || 'Ошибка';
    }
});

// ── Редактировать ─────────────────────────────────────────────────────────────

function openEditModal(b) {
    document.getElementById('e-banner_id').value     = b.id;
    document.getElementById('e-current_image').value = b.image_object_name;
    document.getElementById('e-link_url').value      = b.link_url || '';
    document.getElementById('e-description').value   = b.description || '';
    document.getElementById('e-file').value = '';
    document.getElementById('e-preview').style.display = 'none';
    document.getElementById('e-err-link_url').textContent = '';
    document.getElementById('e-error').style.display = 'none';

    const curPreview = document.getElementById('e-current-preview');
    if (b.image_url) { curPreview.src = b.image_url; curPreview.style.display = 'block'; }
    else             { curPreview.style.display = 'none'; }

    openModal('modal-edit');
}

document.getElementById('e-submit').addEventListener('click', async () => {
    const id          = document.getElementById('e-banner_id').value;
    const link_url    = document.getElementById('e-link_url').value.trim();
    const description = document.getElementById('e-description').value.trim();
    const fileInput   = document.getElementById('e-file');

    document.getElementById('e-err-link_url').textContent = '';
    document.getElementById('e-error').style.display = 'none';

    if (!link_url) { document.getElementById('e-err-link_url').textContent = 'Укажите ссылку'; return; }

    const btn = document.getElementById('e-submit');
    btn.disabled = true;

    const body = { link_url, description: description || null };

    if (fileInput.files[0]) {
        const uploaded = await uploadImage(fileInput.files[0], 'ads');
        if (!uploaded) {
            document.getElementById('e-error').style.display = '';
            document.getElementById('e-error').textContent = 'Ошибка загрузки изображения';
            btn.disabled = false;
            return;
        }
        body.image_object_name = uploaded.object_name;
    }

    const { ok, data } = await apiFetch(`/api/banners/${id}`, {
        method: 'PUT',
        body: JSON.stringify(body),
    });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-edit');
        showToast('Баннер обновлён');
        loadBanners();
    } else {
        document.getElementById('e-error').style.display = '';
        document.getElementById('e-error').textContent = data.error || 'Ошибка';
    }
});

// ── Toggle активности ─────────────────────────────────────────────────────────

async function toggleBanner(id) {
    const { ok, data } = await apiFetch(`/api/banners/${id}/toggle`, { method: 'PATCH' });
    if (ok) {
        showToast(data.is_active ? 'Баннер активирован' : 'Баннер деактивирован');
        loadBanners(); loadStats();
    } else {
        showToast(data.error || 'Ошибка', 'error');
    }
}

// ── Удалить ───────────────────────────────────────────────────────────────────

function openDeleteModal(id) {
    document.getElementById('d-banner_id').value = id;
    openModal('modal-delete');
}

document.getElementById('d-submit').addEventListener('click', async () => {
    const id  = document.getElementById('d-banner_id').value;
    const btn = document.getElementById('d-submit');
    btn.disabled = true;
    const { ok, data } = await apiFetch(`/api/banners/${id}`, { method: 'DELETE' });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-delete');
        showToast('Баннер удалён');
        loadBanners(); loadStats();
    } else {
        showToast(data.error || 'Ошибка при удалении', 'error');
    }
});

// ── Модалы ────────────────────────────────────────────────────────────────────

document.querySelectorAll('.modal').forEach(modal => {
    modal.querySelectorAll('[data-close]').forEach(el => {
        el.addEventListener('click', () => modal.classList.remove('open'));
    });
});

document.addEventListener('keydown', e => { if (e.key === 'Escape') closeAllModals(); });

// ── Инициализация ─────────────────────────────────────────────────────────────

initDropZone('c-drop', 'c-file', 'c-preview');
initDropZone('e-drop', 'e-file', 'e-preview');

loadStats();
loadBanners();
