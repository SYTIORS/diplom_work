-- ============================================================
-- Файл: 04_views.sql
-- Назначение:
-- SQL-представления (VIEW) для dashboard, мониторинга и отчётов
-- СУБД: PostgreSQL
-- ============================================================


-- ============================================================
-- 0. Удаление представлений, если они уже существуют
-- Порядок важен: сначала зависимые, потом базовые
-- ============================================================

DROP VIEW IF EXISTS vw_dashboard_summary;
DROP VIEW IF EXISTS vw_status_distribution;
DROP VIEW IF EXISTS vw_priority_distribution;
DROP VIEW IF EXISTS vw_contractor_request_summary;
DROP VIEW IF EXISTS vw_executor_workload;
DROP VIEW IF EXISTS vw_overdue_requests;
DROP VIEW IF EXISTS vw_request_full_report;


-- ============================================================
-- 1. Полное представление по заявкам
-- Базовое представление, от которого потом можно строить отчёты
-- ============================================================

CREATE VIEW vw_request_full_report AS
SELECT
    r.id,
    r.registration_number,
    r.title,
    r.description,
    c.id AS contractor_id,
    c.company_name AS contractor_name,
    cat.id AS category_id,
    cat.name AS category_name,
    p.id AS priority_id,
    p.name AS priority_name,
    s.id AS status_id,
    s.name AS status_name,
    creator.id AS created_by_id,
    creator.username AS created_by_username,
    executor.id AS assigned_to_id,
    executor.username AS assigned_to_username,
    r.created_at,
    r.updated_at,
    r.deadline,
    r.closed_at,
    CASE
        WHEN r.closed_at IS NOT NULL THEN 'Закрыта'
        WHEN r.deadline IS NOT NULL AND r.deadline < CURRENT_TIMESTAMP THEN 'Просрочена'
        WHEN r.assigned_to_id IS NULL THEN 'Без исполнителя'
        ELSE 'Активна'
    END AS calculated_state,
    (
        SELECT COUNT(*)
        FROM requests_app_requestcomment rc
        WHERE rc.request_id = r.id
    ) AS comments_count,
    (
        SELECT COUNT(*)
        FROM requests_app_requestattachment ra
        WHERE ra.request_id = r.id
    ) AS attachments_count,
    (
        SELECT COUNT(*)
        FROM requests_app_requesthistory rh
        WHERE rh.request_id = r.id
    ) AS history_records_count,
    CASE
        WHEN r.closed_at IS NOT NULL
        THEN ROUND(EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 3600.0, 2)
        ELSE NULL
    END AS resolution_hours,
    CASE
        WHEN r.closed_at IS NOT NULL
        THEN ROUND(EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 86400.0, 2)
        ELSE NULL
    END AS resolution_days
FROM requests_app_request r
INNER JOIN contractors_contractor c
    ON r.contractor_id = c.id
INNER JOIN references_requestcategory cat
    ON r.category_id = cat.id
INNER JOIN references_requestpriority p
    ON r.priority_id = p.id
INNER JOIN references_requeststatus s
    ON r.status_id = s.id
INNER JOIN auth_user creator
    ON r.created_by_id = creator.id
LEFT JOIN auth_user executor
    ON r.assigned_to_id = executor.id;


-- ============================================================
-- 2. Представление по просроченным заявкам
-- ============================================================

CREATE VIEW vw_overdue_requests AS
SELECT
    v.id,
    v.registration_number,
    v.title,
    v.contractor_name,
    v.category_name,
    v.priority_name,
    v.status_name,
    v.created_by_username,
    v.assigned_to_username,
    v.created_at,
    v.deadline,
    v.calculated_state
FROM vw_request_full_report v
WHERE v.deadline IS NOT NULL
  AND v.deadline < CURRENT_TIMESTAMP
  AND v.closed_at IS NULL;


-- ============================================================
-- 3. Распределение заявок по статусам
-- ============================================================

CREATE VIEW vw_status_distribution AS
SELECT
    s.id AS status_id,
    s.name AS status_name,
    COUNT(r.id) AS request_count
FROM references_requeststatus s
LEFT JOIN requests_app_request r
    ON r.status_id = s.id
GROUP BY s.id, s.name;


-- ============================================================
-- 4. Распределение заявок по приоритетам
-- ============================================================

CREATE VIEW vw_priority_distribution AS
SELECT
    p.id AS priority_id,
    p.name AS priority_name,
    COUNT(r.id) AS request_count
FROM references_requestpriority p
LEFT JOIN requests_app_request r
    ON r.priority_id = p.id
GROUP BY p.id, p.name;


-- ============================================================
-- 5. Сводка по контрагентам
-- ============================================================

CREATE VIEW vw_contractor_request_summary AS
SELECT
    c.id AS contractor_id,
    c.company_name AS contractor_name,
    COUNT(r.id) AS total_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NULL AND r.id IS NOT NULL) AS open_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NOT NULL) AS closed_requests,
    COUNT(*) FILTER (
        WHERE r.deadline IS NOT NULL
          AND r.deadline < CURRENT_TIMESTAMP
          AND r.closed_at IS NULL
    ) AS overdue_requests,
    COUNT(*) FILTER (WHERE r.assigned_to_id IS NULL AND r.id IS NOT NULL) AS unassigned_requests
FROM contractors_contractor c
LEFT JOIN requests_app_request r
    ON r.contractor_id = c.id
GROUP BY c.id, c.company_name;


-- ============================================================
-- 6. Загрузка исполнителей
-- ============================================================

CREATE VIEW vw_executor_workload AS
SELECT
    COALESCE(u.id, 0) AS executor_id,
    COALESCE(u.username, 'Не назначен') AS executor_name,
    COUNT(r.id) AS total_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NULL AND r.id IS NOT NULL) AS open_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NOT NULL) AS closed_requests,
    COUNT(*) FILTER (
        WHERE r.deadline IS NOT NULL
          AND r.deadline < CURRENT_TIMESTAMP
          AND r.closed_at IS NULL
    ) AS overdue_requests
FROM requests_app_request r
LEFT JOIN auth_user u
    ON r.assigned_to_id = u.id
GROUP BY COALESCE(u.id, 0), COALESCE(u.username, 'Не назначен');


-- ============================================================
-- 7. Итоговая сводка для dashboard
-- Одна строка с основными показателями системы
-- ============================================================

CREATE VIEW vw_dashboard_summary AS
SELECT
    COUNT(*) AS total_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NULL) AS open_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NOT NULL) AS closed_requests,
    COUNT(*) FILTER (
        WHERE r.deadline IS NOT NULL
          AND r.deadline < CURRENT_TIMESTAMP
          AND r.closed_at IS NULL
    ) AS overdue_requests,
    COUNT(*) FILTER (WHERE r.assigned_to_id IS NULL) AS unassigned_requests,
    ROUND(
        AVG(
            EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 3600.0
        ) FILTER (WHERE r.closed_at IS NOT NULL),
        2
    ) AS avg_resolution_hours
FROM requests_app_request r;


-- ============================================================
-- 8. Примеры SELECT из представлений
-- Эти запросы можно запускать после создания VIEW
-- ============================================================

-- 8.1 Полный отчёт по заявкам
SELECT *
FROM vw_request_full_report
ORDER BY created_at DESC;

-- 8.2 Только просроченные заявки
SELECT *
FROM vw_overdue_requests
ORDER BY deadline ASC;

-- 8.3 Распределение по статусам
SELECT *
FROM vw_status_distribution
ORDER BY request_count DESC, status_name ASC;

-- 8.4 Распределение по приоритетам
SELECT *
FROM vw_priority_distribution
ORDER BY request_count DESC, priority_name ASC;

-- 8.5 Сводка по контрагентам
SELECT *
FROM vw_contractor_request_summary
ORDER BY total_requests DESC, contractor_name ASC;

-- 8.6 Загрузка исполнителей
SELECT *
FROM vw_executor_workload
ORDER BY total_requests DESC, executor_name ASC;

-- 8.7 Главная сводка dashboard
SELECT *
FROM vw_dashboard_summary;