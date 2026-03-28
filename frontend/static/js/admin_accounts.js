/* ================================================================
   admin_accounts.js — управление учётными записями
   Прямые запросы к identity-service. Кука identity_sid пробрасывается
   браузеру при логине → отправляется на localhost:5001 автоматически
   (RFC 6265: порт не учитывается в cookie domain matching).
================================================================ */

const IDENTITY_SERVICE = 'http://localhost:5001';

// ── Утилиты ───────────────────────────────────────────────────────────────────

async function apiFetch(path, options = {}) {
    const resp = await fetch(IDENTITY_SERVICE + path, {
        credentials: 'include',
        headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
        ...options,
    });
    const data = await resp.json().catch(() => ({}));
    return { ok: resp.ok, status: resp.status, data };
}

function showToast(msg, type = 'success') {
    const el = document.createElement('div');
    el.className = `toast toast--${type}`;
    el.textContent = msg;
    document.getElementById('toast-container').appendChild(el);
    setTimeout(() => { el.style.opacity = '0'; el.style.transition = 'opacity 0.4s'; }, 2700);
    setTimeout(() => el.remove(), 3200);
}

function openModal(id) { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }
function closeAllModals() {
    document.querySelectorAll('.modal.open').forEach(m => m.classList.remove('open'));
}

function clearErrors(prefix) {
    document.querySelectorAll(`[id^="${prefix}-err-"]`).forEach(el => { el.textContent = ''; });
    const errBox = document.getElementById(`${prefix}-error`);
    if (errBox) { errBox.style.display = 'none'; errBox.textContent = ''; }
}

function setError(prefix, field, msg) {
    const el = document.getElementById(`${prefix}-err-${field}`);
    if (el) { el.textContent = msg; }
}

function showFormError(prefix, msg) {
    const el = document.getElementById(`${prefix}-error`);
    if (el) { el.style.display = ''; el.textContent = msg; }
}

function validateEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v); }

const ROLE_LABELS = { manager: 'Менеджер', partner: 'Партнёр', medical_staff: 'Медперсонал' };
const ROLE_BADGES = { manager: 'badge--manager', partner: 'badge--partner', medical_staff: 'badge--medical' };

function roleBadge(role) {
    return `<span class="badge ${ROLE_BADGES[role] || ''}">${ROLE_LABELS[role] || role}</span>`;
}

function formatDate(iso) {
    if (!iso) return '—';
    return new Date(iso).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric' });
}

// ── Состояние фильтров ────────────────────────────────────────────────────────

const state = { role: '', search: '', active: '', searchTimer: null };

// ── Статистика ────────────────────────────────────────────────────────────────

async function loadStats() {
    const { ok, data } = await apiFetch('/api/admin/stats');
    if (!ok) return;
    ['manager', 'partner', 'medical_staff'].forEach(role => {
        const s = data.stats?.[role] || {};
        const card = document.getElementById(`stat-${role}`);
        if (!card) return;
        card.querySelector('.stat-card__num').textContent = s.total ?? '—';
        document.getElementById(`stat-${role}-sub`).textContent =
            s.total !== undefined ? `${s.active} активных` : '';
    });
}

// ── Таблица пользователей ─────────────────────────────────────────────────────

async function loadUsers() {
    const tbody = document.getElementById('users-tbody');
    tbody.innerHTML = '<tr><td colspan="7" class="table-empty">Загрузка…</td></tr>';

    const params = new URLSearchParams();
    if (state.role)   params.set('role', state.role);
    if (state.search) params.set('search', state.search);
    if (state.active) params.set('is_active', state.active);

    const { ok, data } = await apiFetch('/api/admin/users?' + params.toString());

    if (!ok) {
        tbody.innerHTML = '<tr><td colspan="7" class="table-empty">Ошибка загрузки</td></tr>';
        return;
    }

    const users = data.users || [];
    if (!users.length) {
        tbody.innerHTML = '<tr><td colspan="7" class="table-empty">Нет учётных записей</td></tr>';
        return;
    }

    tbody.innerHTML = users.map(u => renderRow(u)).join('');
    bindToggleEvents();
}

function renderRow(u) {
    const isPartner = u.role === 'partner';
    const orgBtn = isPartner
        ? `<button class="btn-icon" title="Организации" onclick="openOrgModal('${u.id}')">🏢</button>`
        : '';
    return `
    <tr data-id="${u.id}" data-role="${u.role}">
        <td><span style="font-weight:500">${u.last_name} ${u.first_name}</span>${u.patronymic ? ' ' + u.patronymic : ''}</td>
        <td>${u.email}</td>
        <td>${u.phone_number || '—'}</td>
        <td>${roleBadge(u.role)}</td>
        <td>
            <label class="toggle-switch" title="${u.is_active ? 'Деактивировать' : 'Активировать'}">
                <input type="checkbox" class="toggle-active" data-id="${u.id}" ${u.is_active ? 'checked' : ''}>
                <span class="toggle-track"></span>
                <span class="toggle-thumb"></span>
            </label>
        </td>
        <td>${formatDate(u.created_at)}</td>
        <td>
            <div class="actions-cell">
                <button class="btn-icon" title="Права доступа" onclick="openPermModal('${u.id}', '${u.role}')">🔑</button>
                ${orgBtn}
                <button class="btn-icon" title="Редактировать" onclick="openEditModal(${JSON.stringify(u).replace(/"/g, '&quot;')})">✏️</button>
                <button class="btn-icon" title="Сменить пароль" onclick="openPassModal('${u.id}')">🔒</button>
                <button class="btn-icon btn-icon--danger" title="Удалить" onclick="openDeleteModal('${u.id}', '${u.last_name} ${u.first_name}')">🗑</button>
            </div>
        </td>
    </tr>`;
}

function bindToggleEvents() {
    document.querySelectorAll('.toggle-active').forEach(el => {
        el.addEventListener('change', () => toggleActive(el.dataset.id, el));
    });
}

// ── Toggle активности ─────────────────────────────────────────────────────────

async function toggleActive(id, checkbox) {
    checkbox.disabled = true;
    const { ok, data } = await apiFetch(`/api/admin/users/${id}/toggle-active`, { method: 'PUT' });
    checkbox.disabled = false;
    if (ok) {
        showToast(data.message || 'Статус обновлён');
        loadStats();
    } else {
        checkbox.checked = !checkbox.checked; // откатываем
        showToast(data.error || 'Ошибка', 'error');
    }
}

// ── Фильтры ───────────────────────────────────────────────────────────────────

document.querySelectorAll('.role-tab').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.role-tab').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        state.role = btn.dataset.role;
        loadUsers();
    });
});

document.getElementById('search-input').addEventListener('input', e => {
    clearTimeout(state.searchTimer);
    state.searchTimer = setTimeout(() => {
        state.search = e.target.value.trim();
        loadUsers();
    }, 300);
});

document.getElementById('active-filter').addEventListener('change', e => {
    state.active = e.target.value;
    loadUsers();
});

// ── Модал: Создать ────────────────────────────────────────────────────────────

document.getElementById('btn-create').addEventListener('click', () => {
    clearErrors('c');
    ['c-last_name','c-first_name','c-patronymic','c-email','c-phone','c-role','c-password','c-password2']
        .forEach(id => { const el = document.getElementById(id); if (el) el.value = ''; });
    openModal('modal-create');
});

document.getElementById('c-submit').addEventListener('click', async () => {
    clearErrors('c');
    const last_name   = document.getElementById('c-last_name').value.trim();
    const first_name  = document.getElementById('c-first_name').value.trim();
    const email       = document.getElementById('c-email').value.trim();
    const phone       = document.getElementById('c-phone').value.trim();
    const role        = document.getElementById('c-role').value;
    const password    = document.getElementById('c-password').value;
    const password2   = document.getElementById('c-password2').value;

    let valid = true;
    if (!last_name)  { setError('c','last_name','Обязательное поле'); valid = false; }
    if (!first_name) { setError('c','first_name','Обязательное поле'); valid = false; }
    if (!email || !validateEmail(email)) { setError('c','email','Введите корректный email'); valid = false; }
    if (!role)       { setError('c','role','Выберите роль'); valid = false; }
    if (password.length < 8) { setError('c','password','Минимум 8 символов'); valid = false; }
    if (password !== password2) { setError('c','password2','Пароли не совпадают'); valid = false; }
    if (!valid) return;

    const btn = document.getElementById('c-submit');
    btn.disabled = true;
    const { ok, data } = await apiFetch('/api/admin/users', {
        method: 'POST',
        body: JSON.stringify({ last_name, first_name, email, role, password,
            phone_number: phone || null }),
    });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-create');
        showToast(data.message || 'Учётная запись создана');
        loadUsers(); loadStats();
    } else {
        showFormError('c', data.error || 'Ошибка при создании');
    }
});

// ── Модал: Редактировать ──────────────────────────────────────────────────────

function openEditModal(u) {
    clearErrors('e');
    document.getElementById('e-user_id').value   = u.id;
    document.getElementById('e-last_name').value  = u.last_name || '';
    document.getElementById('e-first_name').value = u.first_name || '';
    document.getElementById('e-patronymic').value  = u.patronymic || '';
    document.getElementById('e-email').value       = u.email || '';
    document.getElementById('e-phone').value       = u.phone_number || '';
    openModal('modal-edit');
}

document.getElementById('e-submit').addEventListener('click', async () => {
    clearErrors('e');
    const id        = document.getElementById('e-user_id').value;
    const last_name  = document.getElementById('e-last_name').value.trim();
    const first_name = document.getElementById('e-first_name').value.trim();
    const email      = document.getElementById('e-email').value.trim();
    const phone      = document.getElementById('e-phone').value.trim();

    let valid = true;
    if (!last_name)  { setError('e','last_name','Обязательное поле'); valid = false; }
    if (!first_name) { setError('e','first_name','Обязательное поле'); valid = false; }
    if (!email || !validateEmail(email)) { setError('e','email','Введите корректный email'); valid = false; }
    if (!valid) return;

    const btn = document.getElementById('e-submit');
    btn.disabled = true;
    const { ok, data } = await apiFetch(`/api/admin/users/${id}`, {
        method: 'PUT',
        body: JSON.stringify({ last_name, first_name, email,
            phone_number: phone || null,
            patronymic: document.getElementById('e-patronymic').value.trim() || null }),
    });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-edit');
        showToast(data.message || 'Данные обновлены');
        loadUsers();
    } else {
        showFormError('e', data.error || 'Ошибка');
    }
});

// ── Модал: Сменить пароль ─────────────────────────────────────────────────────

function openPassModal(id) {
    clearErrors('p');
    document.getElementById('p-user_id').value  = id;
    document.getElementById('p-password').value  = '';
    document.getElementById('p-password2').value = '';
    openModal('modal-password');
}

document.getElementById('p-submit').addEventListener('click', async () => {
    clearErrors('p');
    const id       = document.getElementById('p-user_id').value;
    const password  = document.getElementById('p-password').value;
    const password2 = document.getElementById('p-password2').value;

    let valid = true;
    if (password.length < 8) { setError('p','password','Минимум 8 символов'); valid = false; }
    if (password !== password2) { setError('p','password2','Пароли не совпадают'); valid = false; }
    if (!valid) return;

    const btn = document.getElementById('p-submit');
    btn.disabled = true;
    const { ok, data } = await apiFetch(`/api/admin/users/${id}/password`, {
        method: 'PUT',
        body: JSON.stringify({ new_password: password }),
    });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-password');
        showToast(data.message || 'Пароль обновлён');
    } else {
        showFormError('p', data.error || 'Ошибка');
    }
});

// ── Модал: Права доступа ──────────────────────────────────────────────────────

const PERM_GROUPS = {
    pharmacies:     'Аптеки',
    hospitals:      'Больницы',
    medical_centers:'Медицинские центры',
    pricelists:     'Прайс-листы',
    drugs:          'Препараты',
    drug_forms:     'Формы препаратов',
    articles:       'Статьи',
    employee_cards: 'Карточки сотрудников',
};

function permGroup(key) {
    for (const [prefix, label] of Object.entries(PERM_GROUPS)) {
        if (key.includes(prefix)) return label;
    }
    return 'Прочее';
}

async function openPermModal(id, role) {
    document.getElementById('perm-user_id').value = id;
    document.getElementById('perm-body').innerHTML = '<div class="table-empty">Загрузка…</div>';
    openModal('modal-permissions');

    const [permRes, availRes] = await Promise.all([
        apiFetch(`/api/admin/users/${id}/permissions`),
        apiFetch(`/api/admin/roles/${role}/permissions`),
    ]);

    if (!permRes.ok || !availRes.ok) {
        document.getElementById('perm-body').innerHTML =
            '<div class="table-empty">Ошибка загрузки прав</div>';
        return;
    }

    const current   = permRes.data.permissions || {};   // {key: {value, display_name}}
    const available = availRes.data.permissions || [];  // [{key, display_name}]

    // Группируем
    const groups = {};
    available.forEach(p => {
        const g = permGroup(p.key);
        if (!groups[g]) groups[g] = [];
        groups[g].push(p);
    });

    let html = '';
    for (const [groupName, perms] of Object.entries(groups)) {
        const groupId = 'pg-' + groupName.replace(/\s/g,'_');
        html += `
        <div class="perm-section">
            <div class="perm-section__header" onclick="togglePermGroup('${groupId}')">
                <span class="perm-section__title">${groupName}</span>
                <label class="perm-item" onclick="event.stopPropagation()">
                    <input type="checkbox" class="perm-group-all" data-group="${groupId}"
                        onchange="toggleAllInGroup('${groupId}', this.checked)">
                    <span class="perm-section__all">выбрать все</span>
                </label>
            </div>
            <div class="perm-section__items" id="${groupId}">`;
        perms.forEach(p => {
            const checked = current[p.key]?.value ? 'checked' : '';
            html += `
                <label class="perm-item">
                    <input type="checkbox" name="perm" value="${p.key}" ${checked}>
                    <span>${p.display_name}</span>
                </label>`;
        });
        html += `</div></div>`;
    }

    document.getElementById('perm-body').innerHTML = html || '<div class="table-empty">Нет доступных прав</div>';
    syncGroupAllCheckboxes();
}

function togglePermGroup(groupId) {
    const el = document.getElementById(groupId);
    if (el) el.style.display = el.style.display === 'none' ? '' : '';
}

function toggleAllInGroup(groupId, checked) {
    document.querySelectorAll(`#${groupId} input[type=checkbox]`)
        .forEach(cb => { cb.checked = checked; });
}

function syncGroupAllCheckboxes() {
    document.querySelectorAll('.perm-group-all').forEach(allCb => {
        const groupId = allCb.dataset.group;
        const items = Array.from(document.querySelectorAll(`#${groupId} input[type=checkbox]`));
        allCb.checked = items.length > 0 && items.every(cb => cb.checked);
    });
}

document.getElementById('perm-body').addEventListener('change', e => {
    if (e.target.name === 'perm') syncGroupAllCheckboxes();
});

document.getElementById('perm-submit').addEventListener('click', async () => {
    const id = document.getElementById('perm-user_id').value;
    const permissions = {};
    document.querySelectorAll('#perm-body input[name=perm]').forEach(cb => {
        permissions[cb.value] = cb.checked;
    });

    const btn = document.getElementById('perm-submit');
    btn.disabled = true;
    const { ok, data } = await apiFetch(`/api/admin/users/${id}/permissions`, {
        method: 'PUT',
        body: JSON.stringify(permissions),
    });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-permissions');
        showToast(data.message || 'Права обновлены');
    } else {
        showToast(data.error || 'Ошибка при сохранении', 'error');
    }
});

// ── Модал: Организации (партнёр) ──────────────────────────────────────────────

let allOrgs = [];

async function openOrgModal(id) {
    document.getElementById('org-user_id').value = id;
    document.getElementById('org-search').value  = '';
    document.getElementById('org-error').style.display = 'none';
    document.getElementById('org-list').innerHTML = '<div class="table-empty">Загрузка…</div>';
    openModal('modal-organizations');

    const [allRes, userRes] = await Promise.all([
        apiFetch('/api/admin/organizations'),
        apiFetch(`/api/admin/users/${id}/organizations`),
    ]);

    if (!allRes.ok) {
        document.getElementById('org-list').innerHTML = '<div class="table-empty">Ошибка загрузки</div>';
        return;
    }

    allOrgs = allRes.data.organizations || [];
    const selected = new Set((userRes.data.organizations || []).map(o => o.id));
    renderOrgList(allOrgs, selected);
}

function renderOrgList(orgs, selected) {
    const query = document.getElementById('org-search').value.toLowerCase();
    const filtered = query ? orgs.filter(o => o.name.toLowerCase().includes(query) || o.address.toLowerCase().includes(query)) : orgs;
    if (!filtered.length) {
        document.getElementById('org-list').innerHTML = '<div class="table-empty">Организации не найдены</div>';
        return;
    }
    document.getElementById('org-list').innerHTML = filtered.map(o => `
        <label class="org-item">
            <input type="checkbox" value="${o.id}" ${selected instanceof Set ? (selected.has(o.id) ? 'checked' : '') : ''}>
            <div>
                <div class="org-item__name">${o.name}</div>
                <div class="org-item__sub">${o.org_type} · ${o.address}</div>
            </div>
        </label>`).join('');
}

document.getElementById('org-search').addEventListener('input', () => {
    const selected = new Set(
        Array.from(document.querySelectorAll('#org-list input:checked')).map(cb => cb.value)
    );
    renderOrgList(allOrgs, selected);
});

document.getElementById('org-submit').addEventListener('click', async () => {
    const id = document.getElementById('org-user_id').value;
    const org_ids = Array.from(document.querySelectorAll('#org-list input:checked')).map(cb => cb.value);

    const btn = document.getElementById('org-submit');
    btn.disabled = true;
    const { ok, data } = await apiFetch(`/api/admin/users/${id}/organizations`, {
        method: 'PUT',
        body: JSON.stringify({ organization_ids: org_ids }),
    });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-organizations');
        showToast(data.message || 'Организации обновлены');
    } else {
        const errEl = document.getElementById('org-error');
        errEl.style.display = '';
        errEl.textContent = data.error || 'Ошибка';
    }
});

// ── Модал: Удалить ────────────────────────────────────────────────────────────

function openDeleteModal(id, name) {
    document.getElementById('d-user_id').value = id;
    document.getElementById('d-user_name').textContent = name;
    openModal('modal-delete');
}

document.getElementById('d-submit').addEventListener('click', async () => {
    const id = document.getElementById('d-user_id').value;
    const btn = document.getElementById('d-submit');
    btn.disabled = true;
    const { ok, data } = await apiFetch(`/api/admin/users/${id}`, { method: 'DELETE' });
    btn.disabled = false;

    if (ok) {
        closeModal('modal-delete');
        showToast(data.message || 'Пользователь удалён');
        loadUsers(); loadStats();
    } else {
        showToast(data.error || 'Ошибка при удалении', 'error');
    }
});

// ── Закрытие модалов ──────────────────────────────────────────────────────────

document.querySelectorAll('.modal').forEach(modal => {
    modal.querySelectorAll('[data-close]').forEach(el => {
        el.addEventListener('click', () => modal.classList.remove('open'));
    });
});

document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeAllModals();
});

// ── Инициализация ─────────────────────────────────────────────────────────────

loadStats();
loadUsers();