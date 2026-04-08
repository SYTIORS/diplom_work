BEGIN;

INSERT INTO accounts_role (code, name, description)
VALUES
    ('admin', 'Администратор', 'Полный доступ к системе'),
    ('manager', 'Менеджер', 'Регистрирует и контролирует заявки'),
    ('executor', 'Исполнитель', 'Обрабатывает назначенные заявки'),
    ('viewer', 'Наблюдатель', 'Просматривает данные и отчёты')
ON CONFLICT (code) DO UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    updated_at = NOW();

INSERT INTO references_request_category (code, name, description, sort_order)
VALUES
    ('consultation', 'Консультация', 'Запрос консультации от контрагента', 1),
    ('technical_issue', 'Техническая проблема', 'Техническая неисправность или ошибка', 2),
    ('document_request', 'Запрос документов', 'Запрос документов или справок', 3),
    ('access_request', 'Запрос доступа', 'Запрос на предоставление доступа', 4),
    ('other', 'Прочее', 'Иные виды заявок', 5)
ON CONFLICT (code) DO UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    sort_order = EXCLUDED.sort_order,
    updated_at = NOW();

INSERT INTO references_request_priority (code, name, description, sort_order, level_value, color)
VALUES
    ('low', 'Низкий', 'Низкий приоритет обработки', 1, 1, '#6c757d'),
    ('medium', 'Средний', 'Стандартный приоритет обработки', 2, 2, '#0d6efd'),
    ('high', 'Высокий', 'Повышенный приоритет обработки', 3, 3, '#fd7e14'),
    ('critical', 'Критический', 'Максимальный приоритет обработки', 4, 4, '#dc3545')
ON CONFLICT (code) DO UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    sort_order = EXCLUDED.sort_order,
    level_value = EXCLUDED.level_value,
    color = EXCLUDED.color,
    updated_at = NOW();

INSERT INTO references_request_status (code, name, description, sort_order, color, is_final)
VALUES
    ('new', 'Новая', 'Заявка только зарегистрирована', 1, '#0d6efd', FALSE),
    ('in_progress', 'В работе', 'Заявка принята в обработку', 2, '#fd7e14', FALSE),
    ('waiting_info', 'Ожидает уточнения', 'Требуются дополнительные данные', 3, '#ffc107', FALSE),
    ('resolved', 'Решена', 'Работы по заявке завершены', 4, '#198754', FALSE),
    ('closed', 'Закрыта', 'Заявка полностью закрыта', 5, '#20c997', TRUE),
    ('cancelled', 'Отменена', 'Заявка отменена', 6, '#6c757d', TRUE)
ON CONFLICT (code) DO UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    sort_order = EXCLUDED.sort_order,
    color = EXCLUDED.color,
    is_final = EXCLUDED.is_final,
    updated_at = NOW();

COMMIT;