// Общие утилиты фронтенда

// Переключение тёмной темы
(function () {
    var btn = document.getElementById('themeToggle');
    if (!btn) return;
    btn.addEventListener('click', function () {
        var current = document.documentElement.getAttribute('data-theme') || 'light';
        var next = current === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem('theme', next);
        btn.title = next === 'dark' ? 'Светлая тема' : 'Тёмная тема';
    });
})();

// Авто-скрытие алертов через 5 секунд
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".alert--success").forEach(el => {
        setTimeout(() => {
            el.style.transition = "opacity 0.5s";
            el.style.opacity = "0";
            setTimeout(() => el.remove(), 500);
        }, 5000);
    });
});
