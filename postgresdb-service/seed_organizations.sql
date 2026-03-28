-- ===========================================================
-- SEED 2: Реальные организации г. Оренбург (5 каждого типа)
-- + Сотрудники по 3–4 на учреждение
-- + Обновление allowed_organizations для тестового партнёра
-- Источник координат: 2ГИС / Яндекс Карты (март 2026)
-- ===========================================================

DO $$
DECLARE

    -- ── АПТЕКИ ──────────────────────────────────────────────────────────
    ph1 UUID;  -- Планета здоровья
    ph2 UUID;  -- Вита
    ph3 UUID;  -- Апрель
    ph4 UUID;  -- Магнит Аптека
    ph5 UUID;  -- Фармаимпекс

    -- ── БОЛЬНИЦЫ ────────────────────────────────────────────────────────
    ho1 UUID;  -- ООКБ им. Войнова
    ho2 UUID;  -- ГКБ №1
    ho3 UUID;  -- ГКБ им. Пирогова
    ho4 UUID;  -- ОКБ №2
    ho5 UUID;  -- Центр хирургии и травматологии

    -- ── МЕДИЦИНСКИЕ ЦЕНТРЫ ──────────────────────────────────────────────
    mc1 UUID;  -- Wellness Town
    mc2 UUID;  -- Моя Наука
    mc3 UUID;  -- Консилиум
    mc4 UUID;  -- Медикал Он Груп
    mc5 UUID;  -- Oxymed

BEGIN

-- ============================================================
--  АПТЕКИ
-- ============================================================

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'pharmacy'::organization_type,
    'Планета здоровья',
    'г. Оренбург, ул. Володарского, 20/1',
    51.768369, 55.103104,
    '{
        "mon":{"open":"08:00","close":"22:00","closed":false},
        "tue":{"open":"08:00","close":"22:00","closed":false},
        "wed":{"open":"08:00","close":"22:00","closed":false},
        "thu":{"open":"08:00","close":"22:00","closed":false},
        "fri":{"open":"08:00","close":"22:00","closed":false},
        "sat":{"open":"09:00","close":"21:00","closed":false},
        "sun":{"open":"09:00","close":"20:00","closed":false}
    }'::jsonb,
    '[
        {"name":"Измерение артериального давления","description":"Бесплатно"},
        {"name":"Консультация фармацевта","description":"Без записи"},
        {"name":"Хранение термолабильных препаратов","description":"Для клиентов аптеки"}
    ]'::jsonb,
    '{
        "description":"Сеть аптек «Планета здоровья» — один из крупнейших аптечных ретейлеров России. Широкий ассортимент лекарственных препаратов, БАДов, медицинских изделий и косметики. Квалифицированные фармацевты готовы помочь с выбором.",
        "paid_services":[
            {"name":"Экспресс-тест на глюкозу","price":150,"currency":"₽"},
            {"name":"Экспресс-тест на холестерин","price":200,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ph1;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'pharmacy'::organization_type,
    'Вита Центральная',
    'г. Оренбург, ул. Салмышская, 56А',
    51.816826, 55.172188,
    '{
        "mon":{"open":"08:00","close":"21:00","closed":false},
        "tue":{"open":"08:00","close":"21:00","closed":false},
        "wed":{"open":"08:00","close":"21:00","closed":false},
        "thu":{"open":"08:00","close":"21:00","closed":false},
        "fri":{"open":"08:00","close":"21:00","closed":false},
        "sat":{"open":"09:00","close":"20:00","closed":false},
        "sun":{"open":"10:00","close":"18:00","closed":false}
    }'::jsonb,
    '[
        {"name":"Консультация фармацевта","description":"Ежедневно"},
        {"name":"Заказ редких препаратов","description":"Доставка 1–3 дня"}
    ]'::jsonb,
    '{
        "description":"Аптека «Вита» входит в федеральную сеть и предлагает более 10 000 наименований лекарств, витаминов, медицинских изделий и товаров для здоровья по конкурентным ценам.",
        "paid_services":[
            {"name":"Доставка препаратов на дом","price":250,"currency":"₽"},
            {"name":"Измерение уровня сахара","price":100,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ph2;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'pharmacy'::organization_type,
    'Апрель',
    'г. Оренбург, ул. Салмышская, 16/2',
    51.837677, 55.145626,
    '{
        "mon":{"open":"08:00","close":"22:00","closed":false},
        "tue":{"open":"08:00","close":"22:00","closed":false},
        "wed":{"open":"08:00","close":"22:00","closed":false},
        "thu":{"open":"08:00","close":"22:00","closed":false},
        "fri":{"open":"08:00","close":"22:00","closed":false},
        "sat":{"open":"09:00","close":"21:00","closed":false},
        "sun":{"open":"09:00","close":"21:00","closed":false}
    }'::jsonb,
    '[
        {"name":"Консультация фармацевта","description":"Без записи"},
        {"name":"Программа лояльности","description":"Скидки для пенсионеров и льготников"}
    ]'::jsonb,
    '{
        "description":"Аптека «Апрель» — современная аптека с широким ассортиментом и программой лояльности. Специализируется на доступных дженериках и брендовых препаратах от ведущих производителей.",
        "paid_services":[
            {"name":"Экспресс-тест на беременность","price":80,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ph3;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'pharmacy'::organization_type,
    'Магнит Аптека',
    'г. Оренбург, пр. Победы, 166',
    51.815859, 55.144581,
    '{
        "mon":{"open":"08:00","close":"23:00","closed":false},
        "tue":{"open":"08:00","close":"23:00","closed":false},
        "wed":{"open":"08:00","close":"23:00","closed":false},
        "thu":{"open":"08:00","close":"23:00","closed":false},
        "fri":{"open":"08:00","close":"23:00","closed":false},
        "sat":{"open":"08:00","close":"23:00","closed":false},
        "sun":{"open":"09:00","close":"22:00","closed":false}
    }'::jsonb,
    '[
        {"name":"Консультация фармацевта","description":"Ежедневно"},
        {"name":"Скидка 5% для держателей карты Магнит","description":"При предъявлении карты"}
    ]'::jsonb,
    '{
        "description":"Аптечная сеть федерального ретейлера «Магнит». Низкие цены, ежедневные акции, широкий выбор безрецептурных препаратов. Удобное расположение в торговой зоне.",
        "paid_services":[]
    }'::jsonb,
    true
) RETURNING id INTO ph4;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'pharmacy'::organization_type,
    'Фармаимпекс',
    'г. Оренбург, пр. Гагарина, 29Б',
    51.774841, 55.184822,
    '{
        "mon":{"open":"08:00","close":"21:00","closed":false},
        "tue":{"open":"08:00","close":"21:00","closed":false},
        "wed":{"open":"08:00","close":"21:00","closed":false},
        "thu":{"open":"08:00","close":"21:00","closed":false},
        "fri":{"open":"08:00","close":"21:00","closed":false},
        "sat":{"open":"09:00","close":"20:00","closed":false},
        "sun":{"open":"10:00","close":"18:00","closed":false}
    }'::jsonb,
    '[
        {"name":"Консультация провизора","description":"Без записи"},
        {"name":"Приём рецептов льготных категорий","description":"Федеральные и региональные льготники"}
    ]'::jsonb,
    '{
        "description":"«Фармаимпекс» — региональная аптечная сеть Оренбуржья. Работает с льготными категориями граждан, располагает широким ассортиментом рецептурных и безрецептурных препаратов.",
        "paid_services":[
            {"name":"Индивидуальное изготовление препаратов","price":350,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ph5;


-- ============================================================
--  БОЛЬНИЦЫ
-- ============================================================

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'hospital'::organization_type,
    'Оренбургская областная клиническая больница им. В.И. Войнова',
    'г. Оренбург, ул. Аксакова, 23',
    51.774286, 55.120582,
    '{
        "mon":{"open":"08:00","close":"20:00","closed":false},
        "tue":{"open":"08:00","close":"20:00","closed":false},
        "wed":{"open":"08:00","close":"20:00","closed":false},
        "thu":{"open":"08:00","close":"20:00","closed":false},
        "fri":{"open":"08:00","close":"20:00","closed":false},
        "sat":{"open":"09:00","close":"15:00","closed":false},
        "sun":{"open":"00:00","close":"00:00","closed":true}
    }'::jsonb,
    '[
        {"name":"Скорая медицинская помощь","description":"Круглосуточно"},
        {"name":"Консультации по ОМС","description":"При наличии полиса ОМС"},
        {"name":"Диагностика (МРТ, КТ, УЗИ)","description":"По направлению"},
        {"name":"Лабораторные анализы","description":"По направлению лечащего врача"}
    ]'::jsonb,
    '{
        "description":"ГАУЗ «Оренбургская областная клиническая больница имени В.И. Войнова» — ведущее многопрофильное медицинское учреждение Оренбургской области. Оказывает специализированную и высокотехнологичную медицинскую помощь жителям региона по 40+ клиническим специальностям.",
        "paid_services":[
            {"name":"МРТ (1 зона)","price":3200,"currency":"₽"},
            {"name":"КТ органов грудной клетки","price":2800,"currency":"₽"},
            {"name":"Консультация узкого специалиста","price":1500,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ho1;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'hospital'::organization_type,
    'Городская клиническая больница №1',
    'г. Оренбург, пр. Гагарина, 23',
    51.774863, 55.177433,
    '{
        "mon":{"open":"08:00","close":"20:00","closed":false},
        "tue":{"open":"08:00","close":"20:00","closed":false},
        "wed":{"open":"08:00","close":"20:00","closed":false},
        "thu":{"open":"08:00","close":"20:00","closed":false},
        "fri":{"open":"08:00","close":"20:00","closed":false},
        "sat":{"open":"09:00","close":"14:00","closed":false},
        "sun":{"open":"00:00","close":"00:00","closed":true}
    }'::jsonb,
    '[
        {"name":"Экстренная госпитализация","description":"Круглосуточно"},
        {"name":"Плановая госпитализация","description":"По направлению"},
        {"name":"УЗИ","description":"По записи"},
        {"name":"ЭКГ","description":"Без записи"}
    ]'::jsonb,
    '{
        "description":"ГАУЗ «Городская клиническая больница №1» — одна из крупнейших городских больниц Оренбурга. Специализируется на терапии, хирургии, кардиологии и неврологии. Оснащена современным диагностическим оборудованием.",
        "paid_services":[
            {"name":"УЗИ органов брюшной полости","price":1200,"currency":"₽"},
            {"name":"ЭКГ с расшифровкой","price":500,"currency":"₽"},
            {"name":"Консультация кардиолога","price":1800,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ho2;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'hospital'::organization_type,
    'Городская клиническая больница им. Н.И. Пирогова',
    'г. Оренбург, пр. Победы, 140В',
    51.798781, 55.138244,
    '{
        "mon":{"open":"08:00","close":"20:00","closed":false},
        "tue":{"open":"08:00","close":"20:00","closed":false},
        "wed":{"open":"08:00","close":"20:00","closed":false},
        "thu":{"open":"08:00","close":"20:00","closed":false},
        "fri":{"open":"08:00","close":"20:00","closed":false},
        "sat":{"open":"09:00","close":"15:00","closed":false},
        "sun":{"open":"00:00","close":"00:00","closed":true}
    }'::jsonb,
    '[
        {"name":"Скорая помощь (приём)","description":"Круглосуточно"},
        {"name":"Хирургическое отделение","description":"Плановые и экстренные операции"},
        {"name":"Реанимация","description":"Круглосуточно"},
        {"name":"Эндоскопия","description":"По записи, пн–пт"}
    ]'::jsonb,
    '{
        "description":"ГАУЗ «Городская клиническая больница имени Н.И. Пирогова» — многопрофильный стационар Оренбурга с богатой историей. Специализируется на хирургии, травматологии и реаниматологии. Располагает современным операционным блоком и отделением интенсивной терапии.",
        "paid_services":[
            {"name":"Лапароскопическая операция (без анестезии)","price":25000,"currency":"₽"},
            {"name":"Эндоскопия ЖКТ","price":2500,"currency":"₽"},
            {"name":"Анализ крови расширенный","price":900,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ho3;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'hospital'::organization_type,
    'Оренбургская областная клиническая больница №2',
    'г. Оренбург, ул. Невельская, 24',
    51.785381, 55.108973,
    '{
        "mon":{"open":"08:00","close":"20:00","closed":false},
        "tue":{"open":"08:00","close":"20:00","closed":false},
        "wed":{"open":"08:00","close":"20:00","closed":false},
        "thu":{"open":"08:00","close":"20:00","closed":false},
        "fri":{"open":"08:00","close":"20:00","closed":false},
        "sat":{"open":"08:00","close":"14:00","closed":false},
        "sun":{"open":"00:00","close":"00:00","closed":true}
    }'::jsonb,
    '[
        {"name":"Психиатрическая помощь","description":"По направлению психиатра"},
        {"name":"Наркологическая помощь","description":"Анонимно и по ОМС"},
        {"name":"Скорая психиатрическая помощь","description":"Круглосуточно"},
        {"name":"Дневной стационар","description":"Пн–Пт 08:00–16:00"}
    ]'::jsonb,
    '{
        "description":"ГАУЗ «Оренбургская областная клиническая больница №2» оказывает специализированную психиатрическую и наркологическую медицинскую помощь жителям Оренбургской области как на стационарной, так и на амбулаторной основе.",
        "paid_services":[
            {"name":"Психологическое тестирование","price":800,"currency":"₽"},
            {"name":"Индивидуальная психотерапия (60 мин)","price":2000,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ho4;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'hospital'::organization_type,
    'Областной клинический центр хирургии и травматологии',
    'г. Оренбург, пр. Гагарина, 27/11',
    51.774463, 55.179861,
    '{
        "mon":{"open":"08:00","close":"20:00","closed":false},
        "tue":{"open":"08:00","close":"20:00","closed":false},
        "wed":{"open":"08:00","close":"20:00","closed":false},
        "thu":{"open":"08:00","close":"20:00","closed":false},
        "fri":{"open":"08:00","close":"20:00","closed":false},
        "sat":{"open":"08:00","close":"14:00","closed":false},
        "sun":{"open":"00:00","close":"00:00","closed":true}
    }'::jsonb,
    '[
        {"name":"Высокотехнологичная хирургия","description":"Плановые операции"},
        {"name":"Травматология и ортопедия","description":"Экстренная и плановая помощь"},
        {"name":"Реабилитация после операций","description":"Стационарно"},
        {"name":"Рентгенография","description":"Круглосуточно в стационаре"}
    ]'::jsonb,
    '{
        "description":"ГАУЗ «Оренбургский областной клинический центр хирургии и травматологии» — специализированный хирургический центр региона. Выполняет высокотехнологичные операции по эндопротезированию суставов, нейрохирургии и сосудистой хирургии.",
        "paid_services":[
            {"name":"Эндопротезирование тазобедренного сустава","price":85000,"currency":"₽"},
            {"name":"Артроскопия коленного сустава","price":35000,"currency":"₽"},
            {"name":"Консультация хирурга","price":1500,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO ho5;


-- ============================================================
--  МЕДИЦИНСКИЕ ЦЕНТРЫ
-- ============================================================

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'med_center'::organization_type,
    'Wellness Town',
    'г. Оренбург, ул. Восточная, 42/2',
    51.781339, 55.153650,
    '{
        "mon":{"open":"08:00","close":"21:00","closed":false},
        "tue":{"open":"08:00","close":"21:00","closed":false},
        "wed":{"open":"08:00","close":"21:00","closed":false},
        "thu":{"open":"08:00","close":"21:00","closed":false},
        "fri":{"open":"08:00","close":"21:00","closed":false},
        "sat":{"open":"09:00","close":"18:00","closed":false},
        "sun":{"open":"10:00","close":"16:00","closed":false}
    }'::jsonb,
    '[
        {"name":"Консультация терапевта","description":"По записи и без записи"},
        {"name":"УЗИ любых органов","description":"По записи"},
        {"name":"Общеклинические анализы","description":"Результат в день сдачи"},
        {"name":"ЭКГ","description":"Без записи"}
    ]'::jsonb,
    '{
        "description":"Медицинский центр Wellness Town — современная многопрофильная клиника в центре Оренбурга. Предлагает широкий спектр диагностических и лечебных услуг: от первичного приёма терапевта до сложных лабораторных исследований. Работает без выходных.",
        "paid_services":[
            {"name":"УЗИ органов малого таза","price":1400,"currency":"₽"},
            {"name":"Комплексный анализ крови","price":1800,"currency":"₽"},
            {"name":"Приём гинеколога","price":2000,"currency":"₽"},
            {"name":"Приём уролога","price":1800,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO mc1;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'med_center'::organization_type,
    'Моя Наука',
    'г. Оренбург, ул. Чкалова, 51/1',
    51.770389, 55.135927,
    '{
        "mon":{"open":"08:00","close":"20:00","closed":false},
        "tue":{"open":"08:00","close":"20:00","closed":false},
        "wed":{"open":"08:00","close":"20:00","closed":false},
        "thu":{"open":"08:00","close":"20:00","closed":false},
        "fri":{"open":"08:00","close":"20:00","closed":false},
        "sat":{"open":"09:00","close":"17:00","closed":false},
        "sun":{"open":"00:00","close":"00:00","closed":true}
    }'::jsonb,
    '[
        {"name":"Лабораторная диагностика","description":"Более 500 видов анализов"},
        {"name":"УЗИ-диагностика","description":"Все виды, включая 3D/4D"},
        {"name":"Педиатрия","description":"Приём детей от 0 лет"}
    ]'::jsonb,
    '{
        "description":"Медицинский центр «Моя Наука» — диагностическая клиника экспертного класса. Специализируется на лабораторной и инструментальной диагностике. Использует оборудование ведущих мировых производителей. Результаты анализов онлайн в личном кабинете.",
        "paid_services":[
            {"name":"Гормональный профиль (щитовидная железа)","price":2200,"currency":"₽"},
            {"name":"УЗИ 3D/4D при беременности","price":3500,"currency":"₽"},
            {"name":"Анализ на TORCH-инфекции","price":2800,"currency":"₽"},
            {"name":"Приём педиатра","price":1600,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO mc2;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'med_center'::organization_type,
    'Консилиум',
    'г. Оренбург, ул. Просторная, 21/3',
    51.837271, 55.160693,
    '{
        "mon":{"open":"09:00","close":"20:00","closed":false},
        "tue":{"open":"09:00","close":"20:00","closed":false},
        "wed":{"open":"09:00","close":"20:00","closed":false},
        "thu":{"open":"09:00","close":"20:00","closed":false},
        "fri":{"open":"09:00","close":"20:00","closed":false},
        "sat":{"open":"09:00","close":"16:00","closed":false},
        "sun":{"open":"00:00","close":"00:00","closed":true}
    }'::jsonb,
    '[
        {"name":"Приём узких специалистов","description":"По записи"},
        {"name":"Физиотерапия","description":"Курсовое лечение"},
        {"name":"Массаж лечебный","description":"Направление врача или самостоятельно"}
    ]'::jsonb,
    '{
        "description":"Многопрофильный медицинский центр «Консилиум» в Северном микрорайоне Оренбурга. Команда опытных врачей-специалистов, современное диагностическое оборудование, уютная атмосфера и внимательный персонал.",
        "paid_services":[
            {"name":"Приём невролога","price":1700,"currency":"₽"},
            {"name":"Приём кардиолога","price":1700,"currency":"₽"},
            {"name":"Физиотерапия (1 процедура)","price":600,"currency":"₽"},
            {"name":"Лечебный массаж спины (30 мин)","price":900,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO mc3;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'med_center'::organization_type,
    'Медикал Он Груп',
    'г. Оренбург, пр. Победы, 75/1',
    51.782705, 55.115311,
    '{
        "mon":{"open":"08:00","close":"21:00","closed":false},
        "tue":{"open":"08:00","close":"21:00","closed":false},
        "wed":{"open":"08:00","close":"21:00","closed":false},
        "thu":{"open":"08:00","close":"21:00","closed":false},
        "fri":{"open":"08:00","close":"21:00","closed":false},
        "sat":{"open":"09:00","close":"18:00","closed":false},
        "sun":{"open":"10:00","close":"16:00","closed":false}
    }'::jsonb,
    '[
        {"name":"Телемедицина","description":"Онлайн-консультации 24/7"},
        {"name":"Чек-ап (комплексное обследование)","description":"Мужской и женский"},
        {"name":"Вакцинация","description":"Взрослым и детям"}
    ]'::jsonb,
    '{
        "description":"Международная сеть медицинских центров Medical On Group представлена в Оренбурге полноформатной клиникой. Обеспечивает медицинскую помощь мирового уровня: диагностика, лечение, телемедицина и корпоративное обслуживание.",
        "paid_services":[
            {"name":"Чек-ап «Сердце и сосуды»","price":6500,"currency":"₽"},
            {"name":"Чек-ап «Онкомаркеры»","price":4800,"currency":"₽"},
            {"name":"Вакцинация от гриппа","price":1200,"currency":"₽"},
            {"name":"Приём терапевта","price":2200,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO mc4;

INSERT INTO organization (id, org_type, name, address, latitude, longitude,
                          working_hours, services, additional_data, is_active)
VALUES (
    uuid_generate_v4(),
    'med_center'::organization_type,
    'Oxymed',
    'г. Оренбург, ул. Диагностики, 21',
    51.816227, 55.169773,
    '{
        "mon":{"open":"08:00","close":"20:00","closed":false},
        "tue":{"open":"08:00","close":"20:00","closed":false},
        "wed":{"open":"08:00","close":"20:00","closed":false},
        "thu":{"open":"08:00","close":"20:00","closed":false},
        "fri":{"open":"08:00","close":"20:00","closed":false},
        "sat":{"open":"09:00","close":"17:00","closed":false},
        "sun":{"open":"00:00","close":"00:00","closed":true}
    }'::jsonb,
    '[
        {"name":"Кислородная терапия","description":"Показана при хронических заболеваниях"},
        {"name":"Спирометрия","description":"Оценка функции внешнего дыхания"},
        {"name":"Пульмонология","description":"Приём по записи"}
    ]'::jsonb,
    '{
        "description":"Медицинский центр Oxymed специализируется на лечении заболеваний органов дыхания: бронхиальной астмы, ХОБЛ, пневмонии, апноэ сна. Применяет методы кислородной терапии, небулайзерного лечения и дыхательной реабилитации.",
        "paid_services":[
            {"name":"Приём пульмонолога","price":2000,"currency":"₽"},
            {"name":"Спирометрия с бронхолитической пробой","price":1800,"currency":"₽"},
            {"name":"Кислородная терапия (1 час)","price":1200,"currency":"₽"},
            {"name":"Небулайзерная терапия (1 процедура)","price":500,"currency":"₽"}
        ]
    }'::jsonb,
    true
) RETURNING id INTO mc5;


-- ============================================================
--  СОТРУДНИКИ
-- ============================================================

-- Аптека Планета здоровья
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ph1, 'Попова',    'Светлана', 'Ивановна',   'Фармацевт', 12),
    (uuid_generate_v4(), ph1, 'Зайцев',    'Дмитрий',  'Олегович',   'Фармацевт', 7),
    (uuid_generate_v4(), ph1, 'Кузнецова', 'Марина',   'Сергеевна',  'Провизор',  18);

-- Аптека Вита
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ph2, 'Белова',  'Ольга',    'Павловна',   'Провизор',  9),
    (uuid_generate_v4(), ph2, 'Соколов', 'Антон',    'Викторович', 'Фармацевт', 4),
    (uuid_generate_v4(), ph2, 'Новикова','Екатерина','Дмитриевна', 'Фармацевт', 6);

-- Аптека Апрель
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ph3, 'Морозова','Анна',      'Юрьевна',    'Провизор',  14),
    (uuid_generate_v4(), ph3, 'Титов',   'Роман',     'Александрович','Фармацевт',3);

-- Аптека Магнит
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ph4, 'Орлова',  'Наталья',  'Геннадьевна','Фармацевт', 8),
    (uuid_generate_v4(), ph4, 'Федоров', 'Павел',    'Михайлович', 'Фармацевт', 2);

-- Аптека Фармаимпекс
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ph5, 'Гусева',  'Людмила',  'Николаевна', 'Провизор',  22),
    (uuid_generate_v4(), ph5, 'Козлов',  'Сергей',   'Андреевич',  'Фармацевт', 5),
    (uuid_generate_v4(), ph5, 'Смирнова','Тамара',   'Васильевна', 'Фармацевт', 11);

-- ООКБ им. Войнова
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ho1, 'Романов',  'Виктор',   'Александрович','Кардиолог',       25),
    (uuid_generate_v4(), ho1, 'Петрова',  'Ирина',    'Сергеевна',    'Нейрохирург',     18),
    (uuid_generate_v4(), ho1, 'Лебедев',  'Илья',     'Олегович',     'Анестезиолог',    12),
    (uuid_generate_v4(), ho1, 'Соловьёва','Галина',   'Петровна',     'Терапевт',        30);

-- ГКБ №1
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ho2, 'Громов',   'Алексей',  'Вячеславович', 'Хирург',          15),
    (uuid_generate_v4(), ho2, 'Фролова',  'Надежда',  'Ивановна',     'Терапевт',        20),
    (uuid_generate_v4(), ho2, 'Борисов',  'Николай',  'Петрович',     'Кардиолог',       17),
    (uuid_generate_v4(), ho2, 'Захарова', 'Елена',    'Михайловна',   'Невролог',        10);

-- ГКБ им. Пирогова
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ho3, 'Ершов',    'Константин','Дмитриевич', 'Хирург',          22),
    (uuid_generate_v4(), ho3, 'Крылова',  'Светлана', 'Олеговна',    'Реаниматолог',    14),
    (uuid_generate_v4(), ho3, 'Воронов',  'Андрей',   'Юрьевич',     'Травматолог',     19);

-- ОКБ №2
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ho4, 'Мельникова','Валентина','Фёдоровна',  'Психиатр',        28),
    (uuid_generate_v4(), ho4, 'Лазарев',  'Денис',    'Александрович','Нарколог',       11),
    (uuid_generate_v4(), ho4, 'Фёдорова', 'Марина',   'Анатольевна', 'Психотерапевт',   16);

-- Центр хирургии и травматологии
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), ho5, 'Степанов', 'Вадим',    'Игоревич',   'Ортопед-травматолог', 20),
    (uuid_generate_v4(), ho5, 'Никитина', 'Оксана',   'Валерьевна', 'Сосудистый хирург',   13),
    (uuid_generate_v4(), ho5, 'Макаров',  'Сергей',   'Леонидович', 'Нейрохирург',         17),
    (uuid_generate_v4(), ho5, 'Белкина',  'Юлия',     'Борисовна',  'Анестезиолог',        9);

-- Wellness Town
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), mc1, 'Волкова',  'Анастасия','Романовна',  'Гинеколог',       11),
    (uuid_generate_v4(), mc1, 'Сидоров',  'Артём',    'Викторович', 'Уролог',          8),
    (uuid_generate_v4(), mc1, 'Семёнова', 'Ксения',   'Андреевна',  'Терапевт',        6),
    (uuid_generate_v4(), mc1, 'Васильев', 'Игорь',    'Сергеевич',  'УЗИ-диагност',    14);

-- Моя Наука
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), mc2, 'Павлова',  'Юлия',     'Геннадьевна','Акушер-гинеколог',13),
    (uuid_generate_v4(), mc2, 'Козлова',  'Дарья',    'Олеговна',   'Педиатр',         7),
    (uuid_generate_v4(), mc2, 'Антонов',  'Михаил',   'Юрьевич',    'УЗИ-диагност',    10);

-- Консилиум
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), mc3, 'Тихонова', 'Вера',     'Александровна','Невролог',      19),
    (uuid_generate_v4(), mc3, 'Калинин',  'Евгений',  'Петрович',   'Кардиолог',       15),
    (uuid_generate_v4(), mc3, 'Егорова',  'Оксана',   'Ивановна',   'Физиотерапевт',   8);

-- Медикал Он Груп
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), mc4, 'Зубков',   'Владимир', 'Сергеевич',  'Терапевт',        12),
    (uuid_generate_v4(), mc4, 'Панова',   'Мария',    'Алексеевна', 'Эндокринолог',    9),
    (uuid_generate_v4(), mc4, 'Щербаков', 'Дмитрий',  'Николаевич', 'Кардиолог',       16),
    (uuid_generate_v4(), mc4, 'Журавлёва','Ирина',    'Вячеславовна','Онколог',        21);

-- Oxymed
INSERT INTO employee (id, organization_id, last_name, first_name, patronymic, specialization, experience_years)
VALUES
    (uuid_generate_v4(), mc5, 'Рябова',   'Татьяна',  'Борисовна',  'Пульмонолог',     18),
    (uuid_generate_v4(), mc5, 'Кириллов', 'Максим',   'Андреевич',  'Пульмонолог',     7),
    (uuid_generate_v4(), mc5, 'Орехова',  'Ангелина', 'Сергеевна',  'Аллерголог',      10);


-- ============================================================
--  Обновление allowed_organizations для тестового партнёра
--  partner@test.ru получает доступ к ph1, ho1, mc1
-- ============================================================

UPDATE "user"
SET allowed_organizations = jsonb_build_array(ph1::text, ho1::text, mc1::text)
WHERE email = 'partner@test.ru';


END $$;
