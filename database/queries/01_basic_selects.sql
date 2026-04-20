-- ============================================================
-- Файл: 01_basic_selects.sql
-- Назначение:
-- Базовые SQL-запросы для дипломного проекта
-- "Автоматизированная информационная система регистрации
--  и мониторинга заявок от контрагентов"
-- СУБД: PostgreSQL
-- ============================================================


-- ============================================================
-- 1. Просмотр всех контрагентов
-- ============================================================

SELECT
    c.id,
    c.company_name,
    c.contractor_code,
    c.tax_number,
    c.email,
    c.phone,
    c.contact_person,
    c.is_active,
    c.created_at
FROM contractors_contractor AS c
ORDER BY c.company_name ASC;


-- ============================================================
-- 2. Просмотр только активных контрагентов
-- ============================================================

SELECT
    c.id,
    c.company_name,
    c.contractor_code,
    c.tax_number,
    c.email,
    c.phone
FROM contractors_contractor AS c
WHERE c.is_active = TRUE
ORDER BY c.company_name ASC;


-- ============================================================
-- 3. Поиск контрагента по названию
-- ============================================================

SELECT
    c.id,
    c.company_name,
    c.contractor_code,
    c.tax_number,
    c.email
FROM contractors_contractor AS c
WHERE c.company_name ILIKE '%тех%'
ORDER BY c.company_name ASC;


-- ============================================================
-- 4. Просмотр всех заявок
-- ============================================================

SELECT
    r.id,
    r.registration_number,
    r.title,
    r.description,
    r.created_at,
    r.updated_at,
    r.deadline,
    r.closed_at
FROM requests_app_request AS r
ORDER BY r.created_at DESC;


-- ============================================================
-- 5. Заявки, у которых установлен дедлайн
-- ============================================================

SELECT
    r.id,
    r.registration_number,
    r.title,
    r.deadline,
    r.created_at
FROM requests_app_request AS r
WHERE r.deadline IS NOT NULL
ORDER BY r.deadline ASC;


-- ============================================================
-- 6. Просроченные заявки
-- Условие:
-- - дедлайн уже прошёл
-- - заявка ещё не закрыта
-- ============================================================

SELECT
    r.id,
    r.registration_number,
    r.title,
    r.deadline,
    r.created_at,
    r.closed_at
FROM requests_app_request AS r
WHERE r.deadline < CURRENT_TIMESTAMP
  AND r.closed_at IS NULL
ORDER BY r.deadline ASC;


-- ============================================================
-- 7. Полная информация по заявкам с JOIN
-- Связи:
-- - заявка -> контрагент
-- - заявка -> категория
-- - заявка -> приоритет
-- - заявка -> статус
-- ============================================================

SELECT
    r.id,
    r.registration_number,
    r.title,
    r.description,
    c.company_name AS contractor_name,
    cat.name AS category_name,
    p.name AS priority_name,
    s.name AS status_name,
    r.created_at,
    r.deadline,
    r.closed_at
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requestcategory AS cat
    ON r.category_id = cat.id
INNER JOIN references_requestpriority AS p
    ON r.priority_id = p.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
ORDER BY r.created_at DESC;


-- ============================================================
-- 8. Список заявок только по конкретному статусу
-- Пример: "В работе"
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    s.name AS status_name,
    p.name AS priority_name,
    r.created_at,
    r.deadline
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
INNER JOIN references_requestpriority AS p
    ON r.priority_id = p.id
WHERE s.name = 'В работе'
ORDER BY r.created_at DESC;


-- ============================================================
-- 9. Список заявок по конкретному контрагенту
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    s.name AS status_name,
    r.created_at,
    r.deadline
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
WHERE c.company_name ILIKE '%строй%'
ORDER BY r.created_at DESC;


-- ============================================================
-- 10. Заявки, созданные за определённый период
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    s.name AS status_name,
    r.created_at
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
WHERE r.created_at::date BETWEEN DATE '2026-01-01' AND DATE '2026-12-31'
ORDER BY r.created_at DESC;


-- ============================================================
-- 11. Поиск по заявкам по ключевому слову
-- Ищем в:
-- - регистрационном номере
-- - заголовке
-- - описании
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    r.description,
    r.created_at
FROM requests_app_request AS r
WHERE r.registration_number ILIKE '%REQ%'
   OR r.title ILIKE '%ошибка%'
   OR r.description ILIKE '%ошибка%'
ORDER BY r.created_at DESC;


-- ============================================================
-- 12. Заявки без исполнителя
-- Поле assigned_to_id может быть NULL
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    s.name AS status_name,
    r.created_at
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
WHERE r.assigned_to_id IS NULL
ORDER BY r.created_at DESC;


-- ============================================================
-- 13. Справочник статусов
-- ============================================================

SELECT
    s.id,
    s.name
FROM references_requeststatus AS s
ORDER BY s.name ASC;


-- ============================================================
-- 14. Справочник приоритетов
-- ============================================================

SELECT
    p.id,
    p.name
FROM references_requestpriority AS p
ORDER BY p.name ASC;


-- ============================================================
-- 15. Справочник категорий
-- ============================================================

SELECT
    cat.id,
    cat.name
FROM references_requestcategory AS cat
ORDER BY cat.name ASC;