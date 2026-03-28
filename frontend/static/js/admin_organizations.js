/**
 * admin_organizations.js
 * Один файл для всех трёх admin-страниц организаций.
 */

const ORG_TYPE     = window.ORG_TYPE    || 'pharmacy';
const ORG_API      = (window.ORG_API    || 'http://localhost:5003').replace(/\/$/, '');
const MEDIA_API    = (window.MEDIA_API  || 'http://localhost:5007').replace(/\/$/, '');
const USER_ROLE    = window.USER_ROLE   || 'guest';
const USER_ORG_IDS = window.USER_ORG_IDS || [];

const CAN_MANAGE_ALL = ['admin', 'manager'].includes(USER_ROLE);
const IS_PARTNER     = USER_ROLE === 'partner';

// ── Утилиты ───────────────────────────────────────────────────────────────────

function escHtml(s) {
    return String(s ?? '')
        .replace(/&/g, '&amp;').replace(/</g, '&lt;')
        .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function starsHtml(avg) {
    if (!avg) return '<span style="color:var(--text-muted)">—</span>';
    const full = Math.round(avg);
    let s = '';
    for (let i = 1; i <= 5; i++) s += i <= full ? '★' : '☆';
    return `<span class="stars">${s}</span> <small>${avg}</small>`;
}

async function apiFetch(url, opts = {}) {
    const defaults = { credentials: 'include', headers: { 'Content-Type': 'application/json' } };
    const res = await fetch(url, {
        ...defaults, ...opts,
        headers: { ...defaults.headers, ...(opts.headers || {}) },
    });
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
}

function showToast(msg, type = 'success') {
    const el = document.createElement('div');
    el.className = `toast toast--${type}`;
    el.textContent = msg;
    document.getElementById('toast-container').appendChild(el);
    setTimeout(() => { el.style.opacity = '0'; el.style.transition = 'opacity 0.4s'; }, 2700);
    setTimeout(() => el.remove(), 3200);
}

function openModal(id)  { document.getElementById(id)?.classList.add('open'); }
function closeModal(id) { document.getElementById(id)?.classList.remove('open'); }

function canEditOrg(org) {
    if (CAN_MANAGE_ALL) return true;
    if (IS_PARTNER) return USER_ORG_IDS.includes(org.id);
    return false;
}

function pickFile(accept) {
    return new Promise(resolve => {
        const inp = document.createElement('input');
        inp.type = 'file'; inp.accept = accept;
        inp.onchange = () => resolve(inp.files[0] || null);
        inp.click();
    });
}

// ── State ─────────────────────────────────────────────────────────────────────

const state = { search: '', orgs: [], currentOrg: null, editingEmpId: null };

// ── Загрузка / рендер таблицы ─────────────────────────────────────────────────

async function loadOrgs() {
    const params = new URLSearchParams({ org_type: ORG_TYPE });
    if (state.search) params.set('search', state.search);
    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/?${params}`);
    if (!ok) { showToast('Ошибка загрузки данных', 'error'); return; }
    state.orgs = data;
    renderStats();
    renderTable();
}

function renderStats() {
    const total  = state.orgs.length;
    const active = state.orgs.filter(o => o.is_active).length;
    document.getElementById('stat-total').textContent    = total;
    document.getElementById('stat-active').textContent   = active;
    document.getElementById('stat-inactive').textContent = total - active;
}

function renderTable() {
    const tbody = document.getElementById('orgs-body');
    if (!state.orgs.length) {
        tbody.innerHTML = '<tr><td colspan="6" class="table-empty">Нет записей</td></tr>';
        return;
    }
    tbody.innerHTML = state.orgs.map(org => {
        const canEdit = canEditOrg(org);

        const logo = org.logo_url
            ? `<img src="${escHtml(org.logo_url)}"
                    style="width:44px;height:44px;object-fit:cover;border-radius:6px;" alt="">`
            : `<div style="width:44px;height:44px;border-radius:6px;
                           background:var(--bg);border:1px solid var(--border);"></div>`;

        const activeCell = CAN_MANAGE_ALL
            ? `<label class="toggle-switch" title="${org.is_active ? 'Деактивировать' : 'Активировать'}">
                   <input type="checkbox" class="toggle-active" data-id="${escHtml(org.id)}"
                          ${org.is_active ? 'checked' : ''}>
                   <span class="toggle-track"></span>
                   <span class="toggle-thumb"></span>
               </label>`
            : (org.is_active
                ? '<span class="badge badge--success">Да</span>'
                : '<span class="badge">Нет</span>');

        const actions = canEdit
            ? `<button class="btn btn--outline btn--sm" data-action="manage" data-id="${escHtml(org.id)}">Управление</button>
               ${CAN_MANAGE_ALL
                   ? `<button class="btn btn--danger btn--sm" data-action="delete" data-id="${escHtml(org.id)}">Удалить</button>`
                   : ''}`
            : '—';

        return `<tr>
            <td>${logo}</td>
            <td><strong>${escHtml(org.name)}</strong></td>
            <td style="color:var(--text-muted);font-size:13px">${escHtml(org.address)}</td>
            <td>${starsHtml(org.avg_rating)} <small style="color:var(--text-muted)">(${org.review_count})</small></td>
            <td>${activeCell}</td>
            <td style="white-space:nowrap">${actions}</td>
        </tr>`;
    }).join('');

    bindToggleEvents();
}

// ── Toggle active ─────────────────────────────────────────────────────────────

function bindToggleEvents() {
    document.querySelectorAll('.toggle-active').forEach(el => {
        el.addEventListener('change', () => handleToggle(el));
    });
}

async function handleToggle(checkbox) {
    checkbox.disabled = true;
    const { ok, data } = await apiFetch(
        `${ORG_API}/api/orgs/${checkbox.dataset.id}/toggle-active`, { method: 'PATCH' }
    );
    checkbox.disabled = false;
    if (!ok) {
        checkbox.checked = !checkbox.checked;
        showToast(data.error || 'Ошибка', 'error');
        return;
    }
    showToast('Статус изменён');
    checkbox.closest('.toggle-switch').title = checkbox.checked ? 'Деактивировать' : 'Активировать';
    const org = state.orgs.find(o => o.id === checkbox.dataset.id);
    if (org) org.is_active = checkbox.checked;
    renderStats();
}

// ── Create modal ──────────────────────────────────────────────────────────────

function openCreateModal() {
    ['c-name', 'c-address', 'c-lat', 'c-lng'].forEach(id => {
        document.getElementById(id).value = '';
    });
    ['c-err-name', 'c-err-address'].forEach(id => {
        document.getElementById(id).textContent = '';
    });
    document.getElementById('c-error').style.display = 'none';
    openModal('modal-create');
}

document.getElementById('form-create')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const name    = document.getElementById('c-name').value.trim();
    const address = document.getElementById('c-address').value.trim();
    document.getElementById('c-err-name').textContent    = '';
    document.getElementById('c-err-address').textContent = '';
    document.getElementById('c-error').style.display     = 'none';

    let valid = true;
    if (!name)    { document.getElementById('c-err-name').textContent    = 'Обязательное поле'; valid = false; }
    if (!address) { document.getElementById('c-err-address').textContent = 'Обязательное поле'; valid = false; }
    if (!valid) return;

    const payload = {
        org_type:  ORG_TYPE, name, address,
        latitude:  parseFloat(document.getElementById('c-lat').value)  || null,
        longitude: parseFloat(document.getElementById('c-lng').value) || null,
    };
    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/`, { method: 'POST', body: JSON.stringify(payload) });
    if (!ok) {
        const errEl = document.getElementById('c-error');
        errEl.textContent = data.error || 'Ошибка создания';
        errEl.style.display = '';
        return;
    }
    closeModal('modal-create');
    showToast('Организация создана');
    await loadOrgs();
});

// ── Manage modal (tabbed) ─────────────────────────────────────────────────────

async function openManageModal(org) {
    let data = org;
    const res = await apiFetch(`${ORG_API}/api/orgs/${org.id}`);
    if (res.ok && res.data) {
        data = res.data;
    } else {
        // если api не отвечает, сохраняем хотя бы минимальный набор из списка
        data = { ...org, org_type: ORG_TYPE };
    }

    state.currentOrg = data;
    document.getElementById('manage-title').textContent = data.name || '';

    const servicesTab = document.querySelector('.manage-tab[data-tab="services"]');
    const svcImportGroup = document.getElementById('svc-import-group');
    const svcPharmacyNote = document.getElementById('svc-pharmacy-note');
    const svcServicesArea = document.getElementById('svc-services-area');
    const isPharmacy = data.org_type === 'pharmacy';

    if (servicesTab) {
        servicesTab.style.display = isPharmacy ? 'none' : '';
    }
    if (svcImportGroup) {
        svcImportGroup.style.display = isPharmacy ? 'none' : '';
    }
    if (svcPharmacyNote) {
        svcPharmacyNote.style.display = isPharmacy ? '' : 'none';
    }
    if (svcServicesArea) {
        svcServicesArea.style.display = isPharmacy ? 'none' : '';
    }

    switchTab('info');
    fillInfoTab(data);
    openModal('modal-manage');
}

// Tab switching
document.querySelectorAll('.manage-tab').forEach(btn => {
    btn.addEventListener('click', () => switchTab(btn.dataset.tab));
});

function switchTab(tab) {
    document.querySelectorAll('.manage-tab').forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
    document.querySelectorAll('.tab-pane').forEach(p => {
        p.style.display = p.id === `tab-${tab}` ? '' : 'none';
    });
    if (tab === 'logo')      initLogoTab();
    if (tab === 'gallery')   initGalleryTab();
    if (tab === 'schedule')  initScheduleTab();
    if (tab === 'services')  initServicesTab();
    if (tab === 'employees') loadEmployeesTab();
    if (tab === 'reviews')   loadReviewsTab();
}

// ── Tab: Основное ─────────────────────────────────────────────────────────────

function fillInfoTab(org) {
    document.getElementById('e-name').value    = org.name      ?? '';
    document.getElementById('e-address').value = org.address   ?? '';
    document.getElementById('e-lat').value     = org.latitude  ?? '';
    document.getElementById('e-lng').value     = org.longitude ?? '';
    document.getElementById('e-err-name').textContent    = '';
    document.getElementById('e-err-address').textContent = '';
    document.getElementById('e-error').style.display     = 'none';
}

document.getElementById('form-edit')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!state.currentOrg) return;
    const name    = document.getElementById('e-name').value.trim();
    const address = document.getElementById('e-address').value.trim();
    document.getElementById('e-err-name').textContent    = '';
    document.getElementById('e-err-address').textContent = '';
    document.getElementById('e-error').style.display     = 'none';

    let valid = true;
    if (!name)    { document.getElementById('e-err-name').textContent    = 'Обязательное поле'; valid = false; }
    if (!address) { document.getElementById('e-err-address').textContent = 'Обязательное поле'; valid = false; }
    if (!valid) return;

    const payload = {
        name, address,
        latitude:  parseFloat(document.getElementById('e-lat').value)  || null,
        longitude: parseFloat(document.getElementById('e-lng').value) || null,
    };
    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}`, {
        method: 'PUT', body: JSON.stringify(payload),
    });
    if (!ok) {
        const errEl = document.getElementById('e-error');
        errEl.textContent = data.error || 'Ошибка сохранения';
        errEl.style.display = '';
        return;
    }
    showToast('Сохранено');
    Object.assign(state.currentOrg, { name, address,
        latitude:  payload.latitude,
        longitude: payload.longitude,
    });
    document.getElementById('manage-title').textContent = name;
    await loadOrgs();
});

// ── Tab: Логотип ──────────────────────────────────────────────────────────────

function initLogoTab() {
    const cur = document.getElementById('logo-current');
    cur.innerHTML = state.currentOrg.logo_url
        ? `<img src="${escHtml(state.currentOrg.logo_url)}"
                style="max-height:120px;border-radius:var(--radius);" alt="logo">`
        : '<p style="color:var(--text-muted)">Логотип не задан</p>';
    document.getElementById('logo-preview').style.display = 'none';
    document.getElementById('logo-error').style.display   = 'none';
    document.getElementById('logo-file').value            = '';
    document.getElementById('logo-file')._pendingFile     = null;
}

(function setupLogoDropZone() {
    const drop    = document.getElementById('logo-drop');
    const fileIn  = document.getElementById('logo-file');
    const preview = document.getElementById('logo-preview');
    const prevImg = document.getElementById('logo-preview-img');

    function loadFile(file) {
        if (!file?.type.startsWith('image/')) return;
        const reader = new FileReader();
        reader.onload = ev => { prevImg.src = ev.target.result; preview.style.display = ''; };
        reader.readAsDataURL(file);
        fileIn._pendingFile = file;
    }
    drop.addEventListener('dragover', e => { e.preventDefault(); drop.classList.add('drop-zone--active'); });
    drop.addEventListener('dragleave', () => drop.classList.remove('drop-zone--active'));
    drop.addEventListener('drop', e => { e.preventDefault(); drop.classList.remove('drop-zone--active'); loadFile(e.dataTransfer.files[0]); });
    fileIn.addEventListener('change', () => loadFile(fileIn.files[0]));
})();

document.getElementById('btn-logo-upload')?.addEventListener('click', async () => {
    const file = document.getElementById('logo-file')._pendingFile;
    const errEl = document.getElementById('logo-error');
    errEl.style.display = 'none';
    if (!file || !state.currentOrg) return;

    const fd = new FormData();
    fd.append('file', file);
    fd.append('prefix', `organizations/${state.currentOrg.id}/logos`);
    const upRes = await fetch(`${MEDIA_API}/api/media/upload`, { method: 'POST', body: fd });
    if (!upRes.ok) { errEl.textContent = 'Ошибка загрузки файла'; errEl.style.display = ''; return; }
    const { object_name } = await upRes.json();

    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/logo`, {
        method: 'PUT', body: JSON.stringify({ object_name }),
    });
    if (!ok) { errEl.textContent = data.error || 'Ошибка'; errEl.style.display = ''; return; }
    showToast('Логотип обновлён');
    state.currentOrg.logo_url = data.logo_url;
    initLogoTab();
    await loadOrgs();
});

document.getElementById('btn-logo-delete')?.addEventListener('click', async () => {
    if (!state.currentOrg) return;
    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/logo`, { method: 'DELETE' });
    if (!ok) { showToast(data.error || 'Ошибка', 'error'); return; }
    showToast('Логотип удалён');
    state.currentOrg.logo_url = null;
    initLogoTab();
    await loadOrgs();
});

// ── Tab: Галерея ──────────────────────────────────────────────────────────────

async function initGalleryTab() {
    document.getElementById('gallery-error').style.display    = 'none';
    document.getElementById('gallery-progress').style.display = 'none';
    document.getElementById('gallery-file').value             = '';
    await renderGalleryGrid();
}

async function renderGalleryGrid() {
    const grid = document.getElementById('gallery-grid');
    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}`);
    if (!ok) { grid.innerHTML = '<p style="color:var(--text-muted)">Ошибка загрузки</p>'; return; }

    const photos = data.photo_urls        || [];
    const names  = data.photo_object_names || [];
    if (!photos.length) {
        grid.innerHTML = '<p style="color:var(--text-muted)">Фотографий нет</p>';
        return;
    }
    grid.innerHTML = photos.map((url, i) => `
        <div class="gallery-item">
            <img src="${escHtml(url)}" alt="photo ${i + 1}">
            <button class="gallery-item__remove" data-name="${escHtml(names[i])}" title="Удалить">&times;</button>
        </div>`).join('');

    grid.querySelectorAll('.gallery-item__remove').forEach(btn => {
        btn.addEventListener('click', async () => {
            const { ok: ok2, data: d2 } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/photos`, {
                method: 'DELETE', body: JSON.stringify({ object_name: btn.dataset.name }),
            });
            if (!ok2) { showToast(d2.error || 'Ошибка', 'error'); return; }
            showToast('Фото удалено');
            await renderGalleryGrid();
        });
    });
}

(function setupGalleryDropZone() {
    const drop   = document.getElementById('gallery-drop');
    const fileIn = document.getElementById('gallery-file');
    const prog   = document.getElementById('gallery-progress');
    const errEl  = document.getElementById('gallery-error');

    async function uploadPhoto(file) {
        if (!file || !state.currentOrg) return;
        prog.style.display = ''; errEl.style.display = 'none';

        const fd = new FormData();
        fd.append('file', file);
        fd.append('prefix', `organizations/${state.currentOrg.id}/photos`);
        const upRes = await fetch(`${MEDIA_API}/api/media/upload`, { method: 'POST', body: fd });
        if (!upRes.ok) { prog.style.display = 'none'; errEl.textContent = 'Ошибка загрузки'; errEl.style.display = ''; return; }
        const { object_name } = await upRes.json();

        const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/photos`, {
            method: 'POST', body: JSON.stringify({ object_name }),
        });
        prog.style.display = 'none';
        if (!ok) { errEl.textContent = data.error || 'Ошибка'; errEl.style.display = ''; return; }
        fileIn.value = '';
        showToast('Фото добавлено');
        await renderGalleryGrid();
    }

    drop.addEventListener('dragover', e => { e.preventDefault(); drop.classList.add('drop-zone--active'); });
    drop.addEventListener('dragleave', () => drop.classList.remove('drop-zone--active'));
    drop.addEventListener('drop', e => { e.preventDefault(); drop.classList.remove('drop-zone--active'); uploadPhoto(e.dataTransfer.files[0]); });
    fileIn.addEventListener('change', () => uploadPhoto(fileIn.files[0]));
})();

// ── Tab: Расписание ───────────────────────────────────────────────────────────

const DAYS = [
    { key: 'mon', label: 'Понедельник' }, { key: 'tue', label: 'Вторник' },
    { key: 'wed', label: 'Среда' },       { key: 'thu', label: 'Четверг' },
    { key: 'fri', label: 'Пятница' },     { key: 'sat', label: 'Суббота' },
    { key: 'sun', label: 'Воскресенье' },
];

function initScheduleTab() {
    const hours = state.currentOrg.working_hours || {};
    const tbody = document.getElementById('schedule-body');
    tbody.innerHTML = DAYS.map(d => {
        const day    = hours[d.key] || {};
        const closed = day.closed ?? false;
        return `<tr data-day="${d.key}">
            <td><strong>${d.label}</strong></td>
            <td><label class="toggle-switch">
                <input type="checkbox" class="day-closed" ${closed ? 'checked' : ''}>
                <span class="toggle-track"></span>
                <span class="toggle-thumb"></span>
            </label></td>
            <td><input type="time" class="form-control day-open"  value="${day.open  ?? '09:00'}" ${closed ? 'disabled' : ''}></td>
            <td><input type="time" class="form-control day-close" value="${day.close ?? '18:00'}" ${closed ? 'disabled' : ''}></td>
        </tr>`;
    }).join('');

    tbody.querySelectorAll('.day-closed').forEach(chk => {
        chk.addEventListener('change', () => {
            const row = chk.closest('tr');
            row.querySelector('.day-open').disabled  = chk.checked;
            row.querySelector('.day-close').disabled = chk.checked;
        });
    });
}

document.getElementById('btn-schedule-save')?.addEventListener('click', async () => {
    if (!state.currentOrg) return;
    const hours = {};
    document.querySelectorAll('#schedule-body tr').forEach(row => {
        const closed = row.querySelector('.day-closed').checked;
        hours[row.dataset.day] = {
            closed,
            open:  row.querySelector('.day-open').value,
            close: row.querySelector('.day-close').value,
        };
    });
    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/working-hours`, {
        method: 'PATCH', body: JSON.stringify({ working_hours: hours }),
    });
    if (!ok) { showToast(data.error || 'Ошибка', 'error'); return; }
    showToast('Расписание сохранено');
    state.currentOrg.working_hours = hours;
});

// ── Tab: Услуги и описание ────────────────────────────────────────────────────

function initServicesTab() {
    const ad = state.currentOrg.additional_data || {};
    const isPharmacy = state.currentOrg?.org_type === 'pharmacy';

    document.getElementById('svc-description').value = ad.description || '';
    document.getElementById('svc-import-group').style.display = isPharmacy ? 'none' : '';
    document.getElementById('svc-pharmacy-note').style.display = isPharmacy ? '' : 'none';
    document.getElementById('svc-services-area').style.display = isPharmacy ? 'none' : '';

    if (isPharmacy) {
        renderServiceRows('free-services-list', [], false);
        renderServiceRows('paid-services-list', [], true);
    } else {
        renderServiceRows('free-services-list', state.currentOrg.services || [], false);
        renderServiceRows('paid-services-list', ad.paid_services || [], true);
    }

    document.getElementById('services-error').style.display = 'none';
}

function renderServiceRows(containerId, items, isPaid) {
    const container = document.getElementById(containerId);
    container.innerHTML = items.map(s => makeServiceRow(s, isPaid)).join('');
    container.querySelectorAll('.svc-remove-btn').forEach(btn => {
        btn.addEventListener('click', () => btn.closest('.service-row').remove());
    });
}

function makeServiceRow(s = {}, isPaid) {
    return `<div class="service-row">
        <input class="form-control svc-name" value="${escHtml(s.name ?? '')}" placeholder="Название" style="flex:1">
        ${isPaid
            ? `<input class="form-control svc-price" value="${escHtml(s.price ?? '')}" placeholder="Цена" style="width:80px">
               <input class="form-control svc-curr"  value="${escHtml(s.currency ?? '₽')}" placeholder="₽" style="width:46px">`
            : ''}
        <button type="button" class="btn btn--danger btn--sm svc-remove-btn">&times;</button>
    </div>`;
}

function addServiceRow(containerId, isPaid) {
    const container = document.getElementById(containerId);
    const div = document.createElement('div');
    div.innerHTML = makeServiceRow({}, isPaid);
    const row = div.firstElementChild;
    row.querySelector('.svc-remove-btn').addEventListener('click', () => row.remove());
    container.appendChild(row);
}

function collectRows(containerId, isPaid) {
    return [...document.querySelectorAll(`#${containerId} .service-row`)].map(row => {
        const item = { name: row.querySelector('.svc-name')?.value.trim() || '' };
        if (isPaid) {
            item.price    = row.querySelector('.svc-price')?.value.trim() || '';
            item.currency = row.querySelector('.svc-curr')?.value.trim()  || '₽';
        }
        return item;
    }).filter(s => s.name);
}

function normalizeServiceName(name) {
    return name ? String(name).trim() : '';
}

function parseCsvServices(text) {
    const rows = text.split(/\r?\n/).map(r => r.trim()).filter(Boolean);
    if (!rows.length) return [];

    const data = rows.map(row => {
        const cells = row.split(/\s*[,;]\s*/);
        if (cells.length < 1) return null;
        const name  = normalizeServiceName(cells[0]);
        const price = cells.length > 1 ? cells[1].trim().replace(',', '.') : '';
        return { name, price, currency: price ? '₽' : '' };
    }).filter(item => item && item.name);

    // Если первая строка заголовок (не число во второй колонке), убираем её.
    if (data[0] && data[0].name && data[0].price && !/^[\d.,]+$/.test(data[0].price)) {
        data.shift();
    }

    return data;
}

function parseServicesFile(file) {
    return new Promise(async (resolve, reject) => {
        const ext = file.name.split('.').pop().toLowerCase();

        if (ext === 'csv') {
            const text = await file.text();
            return resolve(parseCsvServices(text));
        }

        if (['xls', 'xlsx'].includes(ext)) {
            if (typeof XLSX === 'undefined') {
                return reject(new Error('XLSX parser not loaded.')); 
            }
            const ab = await file.arrayBuffer();
            const workbook = XLSX.read(ab, { type: 'array' });
            const sheet = workbook.Sheets[workbook.SheetNames[0]];
            if (!sheet) return resolve([]);
            const rows = XLSX.utils.sheet_to_json(sheet, { header: 1 });
            const lines = rows.map(cells => {
                const name = normalizeServiceName(cells[0]);
                let price = cells.length > 1 ? String(cells[1] ?? '').trim().replace(',', '.') : '';
                if (price && !/^[\d.,]+$/.test(price)) {
                    price = '';
                }
                return { name, price, currency: price ? '₽' : '' };
            }).filter(item => item.name);
            if (lines.length && lines[0] && lines[0].price && !/^[\d.,]+$/.test(lines[0].price)) {
                lines.shift();
            }
            return resolve(lines);
        }

        reject(new Error('Неподдерживаемый формат файла.')); 
    });
}

async function importServicesFromFile(file) {
    if (!file) return;
    if (!state.currentOrg) return;
    if (state.currentOrg.org_type === 'pharmacy') {
        showToast('Аптекам импорт услуг не нужен', 'error');
        return;
    }

    let services;
    try {
        services = await parseServicesFile(file);
    } catch (err) {
        showToast('Ошибка разбора файла: ' + err.message, 'error');
        return;
    }

    if (!services.length) {
        showToast('Файл не содержит строк с услугами', 'error');
        return;
    }

    const freeServices = [];
    const paidServices = [];

    services.forEach(s => {
        if (s.price) {
            paidServices.push({ name: s.name, price: s.price, currency: s.currency || '₽' });
        } else {
            freeServices.push({ name: s.name });
        }
    });

    const freeContainer = document.getElementById('free-services-list');
    const paidContainer = document.getElementById('paid-services-list');

    freeServices.forEach(item => {
        const div = document.createElement('div');
        div.innerHTML = makeServiceRow(item, false);
        const row = div.firstElementChild;
        row.querySelector('.svc-remove-btn').addEventListener('click', () => row.remove());
        freeContainer.appendChild(row);
    });

    paidServices.forEach(item => {
        const div = document.createElement('div');
        div.innerHTML = makeServiceRow(item, true);
        const row = div.firstElementChild;
        row.querySelector('.svc-remove-btn').addEventListener('click', () => row.remove());
        paidContainer.appendChild(row);
    });

    showToast(`Импортировано ${freeServices.length + paidServices.length} услуг`);
}

document.getElementById('btn-services-import')?.addEventListener('click', () => {
    document.getElementById('svc-file-input')?.click();
});

document.getElementById('svc-file-input')?.addEventListener('change', event => {
    const file = event.target.files?.[0];
    if (file) importServicesFromFile(file);
});

document.getElementById('btn-free-add')?.addEventListener('click', () => addServiceRow('free-services-list', false));
document.getElementById('btn-paid-add')?.addEventListener('click', () => addServiceRow('paid-services-list', true));

document.getElementById('btn-services-save')?.addEventListener('click', async () => {
    if (!state.currentOrg) return;
    const errEl = document.getElementById('services-error');
    errEl.style.display = 'none';

    const description   = document.getElementById('svc-description').value.trim();
    const isPharmacy = state.currentOrg?.org_type === 'pharmacy';
    const services      = isPharmacy ? [] : collectRows('free-services-list', false);
    const paid_services = isPharmacy ? [] : collectRows('paid-services-list', true);

    const r1 = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/description`, {
        method: 'PATCH', body: JSON.stringify({ description }),
    });

    const r2 = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/services`, {
        method: 'PATCH', body: JSON.stringify({ services, paid_services }),
    });

    if (!r1.ok || !r2.ok) {
        errEl.textContent = r1.data?.error || r2.data?.error || 'Ошибка сохранения';
        errEl.style.display = '';
        return;
    }

    showToast(isPharmacy ? 'Описание сохранено (аптеке услуги не нужны)' : 'Услуги и описание сохранены');

    if (!state.currentOrg.additional_data) {
        state.currentOrg.additional_data = {};
    }
    state.currentOrg.additional_data.description   = description;
    state.currentOrg.additional_data.paid_services = isPharmacy ? [] : paid_services;
    state.currentOrg.services = isPharmacy ? [] : services;
});

// ── Tab: Сотрудники ───────────────────────────────────────────────────────────

async function loadEmployeesTab() {
    const listEl = document.getElementById('employees-list');
    listEl.innerHTML = '<p style="color:var(--text-muted)">Загрузка...</p>';
    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/employees`);
    if (!ok) { listEl.innerHTML = '<p>Ошибка загрузки</p>'; return; }

    if (!data.length) {
        listEl.innerHTML = '<p style="color:var(--text-muted)">Сотрудников нет</p>';
        return;
    }

    listEl.innerHTML = `<div class="employee-cards">${data.map(emp => `
        <div class="employee-card">
            <div class="employee-card__photo">
                ${emp.photo_url
                    ? `<img src="${escHtml(emp.photo_url)}" alt="">`
                    : '<div class="employee-card__no-photo">👤</div>'}
                <button class="btn btn--outline btn--sm emp-photo-btn"
                        data-id="${escHtml(emp.id)}" title="Сменить фото"
                        style="margin-top:4px;width:100%;font-size:11px">📷 Фото</button>
            </div>
            <div class="employee-card__info">
                <strong>${escHtml(emp.full_name)}</strong>
                <span>${escHtml(emp.specialization)}</span>
                ${emp.experience_years != null ? `<small>${emp.experience_years} лет стажа</small>` : ''}
            </div>
            <div class="employee-card__actions">
                <button class="btn btn--outline btn--sm emp-edit-btn" data-id="${escHtml(emp.id)}" title="Редактировать">✏️</button>
                <button class="btn btn--danger  btn--sm emp-del-btn"  data-id="${escHtml(emp.id)}" title="Удалить">🗑</button>
            </div>
        </div>`).join('')}</div>`;

    const empMap = Object.fromEntries(data.map(e => [e.id, e]));
    listEl.querySelectorAll('.emp-edit-btn').forEach(btn => {
        btn.addEventListener('click', () => openEmpForm(empMap[btn.dataset.id]));
    });
    listEl.querySelectorAll('.emp-del-btn').forEach(btn => {
        btn.addEventListener('click', () => deleteEmployee(btn.dataset.id));
    });
    listEl.querySelectorAll('.emp-photo-btn').forEach(btn => {
        btn.addEventListener('click', () => uploadEmpPhoto(btn.dataset.id));
    });
}

function openEmpForm(emp = null) {
    state.editingEmpId = emp?.id ?? null;
    document.getElementById('emp-form-title').textContent  = emp ? 'Редактировать сотрудника' : 'Добавить сотрудника';
    document.getElementById('ef-last-name').value          = emp?.last_name       ?? '';
    document.getElementById('ef-first-name').value         = emp?.first_name      ?? '';
    document.getElementById('ef-patronymic').value         = emp?.patronymic      ?? '';
    document.getElementById('ef-specialization').value     = emp?.specialization  ?? '';
    document.getElementById('ef-experience').value         = emp?.experience_years ?? '';
    document.getElementById('emp-form-error').style.display = 'none';
    openModal('modal-employee-form');
}

document.getElementById('btn-emp-add')?.addEventListener('click', () => openEmpForm());
document.getElementById('btn-close-emp-form')?.addEventListener('click',  () => closeModal('modal-employee-form'));
document.getElementById('btn-cancel-emp-form')?.addEventListener('click', () => closeModal('modal-employee-form'));
document.getElementById('emp-form-overlay')?.addEventListener('click',    () => closeModal('modal-employee-form'));

document.getElementById('form-employee')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!state.currentOrg) return;
    const errEl = document.getElementById('emp-form-error');
    errEl.style.display = 'none';

    const payload = {
        last_name:        document.getElementById('ef-last-name').value.trim(),
        first_name:       document.getElementById('ef-first-name').value.trim(),
        patronymic:       document.getElementById('ef-patronymic').value.trim() || null,
        specialization:   document.getElementById('ef-specialization').value.trim(),
        experience_years: parseInt(document.getElementById('ef-experience').value) || null,
    };

    const url    = state.editingEmpId
        ? `${ORG_API}/api/orgs/${state.currentOrg.id}/employees/${state.editingEmpId}`
        : `${ORG_API}/api/orgs/${state.currentOrg.id}/employees`;
    const method = state.editingEmpId ? 'PUT' : 'POST';
    const { ok, data } = await apiFetch(url, { method, body: JSON.stringify(payload) });
    if (!ok) { errEl.textContent = data.error || 'Ошибка'; errEl.style.display = ''; return; }

    closeModal('modal-employee-form');
    showToast(state.editingEmpId ? 'Сотрудник обновлён' : 'Сотрудник добавлен');
    await loadEmployeesTab();
});

async function deleteEmployee(empId) {
    if (!confirm('Удалить сотрудника?')) return;
    const { ok, data } = await apiFetch(
        `${ORG_API}/api/orgs/${state.currentOrg.id}/employees/${empId}`, { method: 'DELETE' }
    );
    if (!ok) { showToast(data.error || 'Ошибка', 'error'); return; }
    showToast('Сотрудник удалён');
    await loadEmployeesTab();
}

async function uploadEmpPhoto(empId) {
    const file = await pickFile('image/jpeg,image/png,image/webp');
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    fd.append('prefix', `employees/${empId}`);
    const upRes = await fetch(`${MEDIA_API}/api/media/upload`, { method: 'POST', body: fd });
    if (!upRes.ok) { showToast('Ошибка загрузки фото', 'error'); return; }
    const { object_name } = await upRes.json();
    const { ok, data } = await apiFetch(
        `${ORG_API}/api/orgs/${state.currentOrg.id}/employees/${empId}/photo`,
        { method: 'PUT', body: JSON.stringify({ object_name }) }
    );
    if (!ok) { showToast(data.error || 'Ошибка', 'error'); return; }
    showToast('Фото обновлено');
    await loadEmployeesTab();
}

// ── Tab: Отзывы ───────────────────────────────────────────────────────────────

async function loadReviewsTab() {
    document.getElementById('reviews-summary').innerHTML = '<p style="color:var(--text-muted)">Загрузка...</p>';
    document.getElementById('reviews-list').innerHTML    = '';

    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${state.currentOrg.id}/reviews`);
    if (!ok) { document.getElementById('reviews-summary').innerHTML = '<p>Ошибка загрузки</p>'; return; }

    document.getElementById('reviews-summary').innerHTML = `
        <div style="display:flex;align-items:center;gap:12px">
            ${starsHtml(data.avg_rating)}
            <span style="color:var(--text-muted)">${data.count} отзыв${data.count === 1 ? '' : data.count < 5 ? 'а' : 'ов'}</span>
        </div>`;

    if (!data.items.length) {
        document.getElementById('reviews-list').innerHTML = '<p style="color:var(--text-muted);margin-top:12px">Отзывов нет</p>';
        return;
    }
    document.getElementById('reviews-list').innerHTML = data.items.map(r => {
        const stars = '★'.repeat(r.rating) + '☆'.repeat(5 - r.rating);
        const date  = r.created_at ? new Date(r.created_at).toLocaleDateString('ru-RU') : '';
        return `<div class="review-card">
            <div class="review-card__header">
                <strong>${escHtml(r.user_name)}</strong>
                <span class="stars">${stars}</span>
                <small style="color:var(--text-muted)">${date}</small>
            </div>
            ${r.comment ? `<p class="review-card__text">${escHtml(r.comment)}</p>` : ''}
        </div>`;
    }).join('');
}

// ── Delete modal ──────────────────────────────────────────────────────────────

function openDeleteModal(org) {
    document.getElementById('d-org-id').value         = org.id;
    document.getElementById('d-org-name').textContent = org.name;
    openModal('modal-delete');
}

document.getElementById('d-submit')?.addEventListener('click', async () => {
    const orgId = document.getElementById('d-org-id').value;
    const { ok, data } = await apiFetch(`${ORG_API}/api/orgs/${orgId}`, { method: 'DELETE' });
    if (!ok) { showToast(data.error || 'Ошибка удаления', 'error'); return; }
    closeModal('modal-delete');
    showToast('Организация удалена');
    await loadOrgs();
});

// ── Event delegation (таблица) ────────────────────────────────────────────────

document.getElementById('orgs-body')?.addEventListener('click', e => {
    const btn = e.target.closest('[data-action]');
    if (!btn) return;
    const org = state.orgs.find(o => o.id === btn.dataset.id);
    if (!org) return;
    if (btn.dataset.action === 'manage') openManageModal(org);
    if (btn.dataset.action === 'delete') openDeleteModal(org);
});

// ── Закрытие модалок (data-close) ─────────────────────────────────────────────

document.addEventListener('click', e => {
    if (e.target.hasAttribute('data-close')) {
        e.target.closest('.modal')?.classList.remove('open');
    }
});

// ── Поиск ────────────────────────────────────────────────────────────────────

let searchTimer;
document.getElementById('search')?.addEventListener('input', e => {
    clearTimeout(searchTimer);
    state.search = e.target.value.trim();
    searchTimer = setTimeout(loadOrgs, 300);
});

// ── Кнопка «Добавить» ─────────────────────────────────────────────────────────

document.getElementById('btn-create')?.addEventListener('click', openCreateModal);

// ── Init ──────────────────────────────────────────────────────────────────────

loadOrgs();
