-- ===========================================================
-- SEED: тестовые пользователи (по одному на каждую роль)
-- Пароль для всех: Test1234!
-- ===========================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

DO $$
DECLARE
    h TEXT := 'scrypt:32768:8:1$9RNAGCLo1v2hNNxd$3e4b8d89769d7a870454b28b937b2131d19f034dcb644ecab8d93c7fc1e179734bcaf32e8b71f3484301066025980756ffe02768264d2c80f6657958a7d1c9b0';
BEGIN

INSERT INTO "user" (id, email, phone_number, password_hash, first_name, last_name, patronymic,
                    role, is_active, is_2fa_enabled, permissions, allowed_organizations,
                    code_attempts, created_at)
VALUES
    (uuid_generate_v4(), 'admin@test.ru',   NULL, h, 'Иван',    'Тестов',  NULL, 'admin',        true, false, '{}', '[]', 0, NOW()),
    (uuid_generate_v4(), 'manager@test.ru', NULL, h, 'Пётр',    'Тестов',  NULL, 'manager',      true, false, '{}', '[]', 0, NOW()),
    (uuid_generate_v4(), 'partner@test.ru', NULL, h, 'Анна',    'Тестова', NULL, 'partner',      true, false, '{}', '[]', 0, NOW()),
    (uuid_generate_v4(), 'medical@test.ru', NULL, h, 'Мария',   'Тестова', NULL, 'medical_staff',true, false, '{}', '[]', 0, NOW()),
    (uuid_generate_v4(), 'user@test.ru',    NULL, h, 'Алексей', 'Тестов',  NULL, 'user',         true, false, '{}', '[]', 0, NOW())
ON CONFLICT (email) DO NOTHING;

END $$;
