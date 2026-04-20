-- ============================================================
-- Файл: 02_aggregations.sql
-- Назначение:
-- Агрегирующие SQL-запросы для мониторинга и аналитики
-- СУБД: PostgreSQL
-- ============================================================


-- ============================================================
-- 1. Общее количество заявок в системе
-- ============================================================

SELECT
    COUNT(*) AS total_requests
FROM requests_app_request;


-- ============================================================
-- 2. Количество заявок по статусам
-- ============================================================

SELECT
    s.name AS status_name,
    COUNT(r.id) AS request_count
FROM references_requeststatus AS s
LEFT JOIN requests_app_request AS r
    ON r.status_id = s.id
GROUP BY s.id, s.name
ORDER BY request_count DESC, s.name ASC;


-- ============================================================
-- 3. Количество заявок по приоритетам
-- ============================================================

SELECT
    p.name AS priority_name,
    COUNT(r.id) AS request_count
FROM references_requestpriority AS p
LEFT JOIN requests_app_request AS r
    ON r.priority_id = p.id
GROUP BY p.id, p.name
ORDER BY request_count DESC, p.name ASC;


-- ============================================================
-- 4. Количество заявок по категориям
-- ============================================================

SELECT
    cat.name AS category_name,
    COUNT(r.id) AS request_count
FROM references_requestcategory AS cat
LEFT JOIN requests_app_request AS r
    ON r.category_id = cat.id
GROUP BY cat.id, cat.name
ORDER BY request_count DESC, cat.name ASC;


-- ============================================================
-- 5. Количество заявок по контрагентам
-- ============================================================

SELECT
    c.company_name AS contractor_name,
    COUNT(r.id) AS request_count
FROM contractors_contractor AS c
LEFT JOIN requests_app_request AS r
    ON r.contractor_id = c.id
GROUP BY c.id, c.company_name
ORDER BY request_count DESC, c.company_name ASC;


-- ============================================================
-- 6. Только контрагенты, у которых есть заявки
-- ============================================================

SELECT
    c.company_name AS contractor_name,
    COUNT(r.id) AS request_count
FROM contractors_contractor AS c
INNER JOIN requests_app_request AS r
    ON r.contractor_id = c.id
GROUP BY c.id, c.company_name
ORDER BY request_count DESC, c.company_name ASC;


-- ============================================================
-- 7. Количество заявок по исполнителям
-- В auth_user используется стандартная таблица Django,
-- если не внедрена кастомная модель пользователя.
-- ============================================================

SELECT
    COALESCE(u.username, 'Не назначен') AS executor_name,
    COUNT(r.id) AS request_count
FROM requests_app_request AS r
LEFT JOIN auth_user AS u
    ON r.assigned_to_id = u.id
GROUP BY COALESCE(u.username, 'Не назначен')
ORDER BY request_count DESC, executor_name ASC;


-- ============================================================
-- 8. Количество заявок, созданных каждым пользователем
-- ============================================================

SELECT
    u.username AS created_by_user,
    COUNT(r.id) AS request_count
FROM auth_user AS u
LEFT JOIN requests_app_request AS r
    ON r.created_by_id = u.id
GROUP BY u.id, u.username
ORDER BY request_count DESC, u.username ASC;


-- ============================================================
-- 9. Количество открытых и закрытых заявок
-- ============================================================

SELECT
    CASE
        WHEN r.closed_at IS NULL THEN 'Открытые'
        ELSE 'Закрытые'
    END AS request_state,
    COUNT(*) AS request_count
FROM requests_app_request AS r
GROUP BY
    CASE
        WHEN r.closed_at IS NULL THEN 'Открытые'
        ELSE 'Закрытые'
    END
ORDER BY request_state ASC;


-- ============================================================
-- 10. Количество просроченных заявок
-- Просроченная:
-- - deadline < текущего времени
-- - closed_at IS NULL
-- ============================================================

SELECT
    COUNT(*) AS overdue_requests_count
FROM requests_app_request AS r
WHERE r.deadline < CURRENT_TIMESTAMP
  AND r.closed_at IS NULL;


-- ============================================================
-- 11. Список контрагентов с количеством просроченных заявок
-- ============================================================

SELECT
    c.company_name AS contractor_name,
    COUNT(r.id) AS overdue_requests_count
FROM contractors_contractor AS c
INNER JOIN requests_app_request AS r
    ON r.contractor_id = c.id
WHERE r.deadline < CURRENT_TIMESTAMP
  AND r.closed_at IS NULL
GROUP BY c.id, c.company_name
ORDER BY overdue_requests_count DESC, c.company_name ASC;


-- ============================================================
-- 12. Количество заявок без назначенного исполнителя
-- ============================================================

SELECT
    COUNT(*) AS unassigned_requests_count
FROM requests_app_request AS r
WHERE r.assigned_to_id IS NULL;


-- ============================================================
-- 13. Количество заявок по месяцам
-- Удобно для аналитики и графиков
-- ============================================================

SELECT
    DATE_TRUNC('month', r.created_at) AS month_start,
    COUNT(*) AS request_count
FROM requests_app_request AS r
GROUP BY DATE_TRUNC('month', r.created_at)
ORDER BY month_start ASC;


-- ============================================================
-- 14. Количество заявок по дням
-- ============================================================

SELECT
    r.created_at::date AS request_date,
    COUNT(*) AS request_count
FROM requests_app_request AS r
GROUP BY r.created_at::date
ORDER BY request_date ASC;


-- ============================================================
-- 15. Количество новых заявок по дням
-- Названия статусов можно скорректировать под твой справочник
-- ============================================================

SELECT
    r.created_at::date AS request_date,
    COUNT(*) AS new_requests_count
FROM requests_app_request AS r
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
WHERE s.name IN ('Новая', 'Новый', 'New')
GROUP BY r.created_at::date
ORDER BY request_date ASC;


-- ============================================================
-- 16. Количество закрытых заявок по дням закрытия
-- ============================================================

SELECT
    r.closed_at::date AS closed_date,
    COUNT(*) AS closed_requests_count
FROM requests_app_request AS r
WHERE r.closed_at IS NOT NULL
GROUP BY r.closed_at::date
ORDER BY closed_date ASC;


-- ============================================================
-- 17. Среднее количество заявок на одного контрагента
-- ============================================================

SELECT
    ROUND(AVG(contractor_request_count), 2) AS avg_requests_per_contractor
FROM (
    SELECT
        c.id,
        COUNT(r.id) AS contractor_request_count
    FROM contractors_contractor AS c
    LEFT JOIN requests_app_request AS r
        ON r.contractor_id = c.id
    GROUP BY c.id
) AS stats;


-- ============================================================
-- 18. Топ-5 контрагентов по числу заявок
-- ============================================================

SELECT
    c.company_name AS contractor_name,
    COUNT(r.id) AS request_count
FROM contractors_contractor AS c
INNER JOIN requests_app_request AS r
    ON r.contractor_id = c.id
GROUP BY c.id, c.company_name
ORDER BY request_count DESC, c.company_name ASC
LIMIT 5;


-- ============================================================
-- 19. Топ-5 исполнителей по числу назначенных заявок
-- ============================================================

SELECT
    u.username AS executor_name,
    COUNT(r.id) AS assigned_requests_count
FROM auth_user AS u
INNER JOIN requests_app_request AS r
    ON r.assigned_to_id = u.id
GROUP BY u.id, u.username
ORDER BY assigned_requests_count DESC, u.username ASC
LIMIT 5;


-- ============================================================
-- 20. Количество заявок по статусам и приоритетам
-- ============================================================

SELECT
    s.name AS status_name,
    p.name AS priority_name,
    COUNT(r.id) AS request_count
FROM requests_app_request AS r
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
INNER JOIN references_requestpriority AS p
    ON r.priority_id = p.id
GROUP BY s.id, s.name, p.id, p.name
ORDER BY s.name ASC, p.name ASC;


-- ============================================================
-- 21. Количество заявок по статусам за выбранный период
-- ============================================================

SELECT
    s.name AS status_name,
    COUNT(r.id) AS request_count
FROM references_requeststatus AS s
LEFT JOIN requests_app_request AS r
    ON r.status_id = s.id
   AND r.created_at::date BETWEEN DATE '2026-01-01' AND DATE '2026-12-31'
GROUP BY s.id, s.name
ORDER BY request_count DESC, s.name ASC;


-- ============================================================
-- 22. Мониторинговая сводка в одну строку
-- ============================================================

SELECT
    COUNT(*) AS total_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NULL) AS open_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NOT NULL) AS closed_requests,
    COUNT(*) FILTER (
        WHERE r.deadline < CURRENT_TIMESTAMP
          AND r.closed_at IS NULL
    ) AS overdue_requests,
    COUNT(*) FILTER (WHERE r.assigned_to_id IS NULL) AS unassigned_requests
FROM requests_app_request AS r;