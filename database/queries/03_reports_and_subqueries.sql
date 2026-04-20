-- ============================================================
-- Файл: 03_reports_and_subqueries.sql
-- Назначение:
-- Сложные SQL-запросы для отчётов, подзапросов и аналитики
-- СУБД: PostgreSQL
-- ============================================================


-- ============================================================
-- 1. Подробный отчёт по всем заявкам
-- Включает:
-- - контрагента
-- - категорию
-- - приоритет
-- - статус
-- - автора
-- - исполнителя
-- - количество комментариев
-- - количество вложений
-- ============================================================

SELECT
    r.id,
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    cat.name AS category_name,
    p.name AS priority_name,
    s.name AS status_name,
    creator.username AS created_by_username,
    executor.username AS assigned_to_username,
    r.created_at,
    r.deadline,
    r.closed_at,
    COUNT(DISTINCT rc.id) AS comments_count,
    COUNT(DISTINCT ra.id) AS attachments_count
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requestcategory AS cat
    ON r.category_id = cat.id
INNER JOIN references_requestpriority AS p
    ON r.priority_id = p.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
INNER JOIN auth_user AS creator
    ON r.created_by_id = creator.id
LEFT JOIN auth_user AS executor
    ON r.assigned_to_id = executor.id
LEFT JOIN requests_app_requestcomment AS rc
    ON rc.request_id = r.id
LEFT JOIN requests_app_requestattachment AS ra
    ON ra.request_id = r.id
GROUP BY
    r.id,
    r.registration_number,
    r.title,
    c.company_name,
    cat.name,
    p.name,
    s.name,
    creator.username,
    executor.username,
    r.created_at,
    r.deadline,
    r.closed_at
ORDER BY r.created_at DESC;


-- ============================================================
-- 2. Отчёт по заявкам с вычисляемым состоянием через CASE
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    s.name AS status_name,
    r.created_at,
    r.deadline,
    r.closed_at,
    CASE
        WHEN r.closed_at IS NOT NULL THEN 'Закрыта'
        WHEN r.deadline IS NOT NULL AND r.deadline < CURRENT_TIMESTAMP THEN 'Просрочена'
        WHEN r.assigned_to_id IS NULL THEN 'Без исполнителя'
        ELSE 'В работе'
    END AS calculated_state
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
ORDER BY r.created_at DESC;


-- ============================================================
-- 3. Заявки с последним изменением статуса
-- Используем подзапрос с MAX(changed_at)
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    s.name AS current_status_name,
    hist.changed_at AS last_status_change_at,
    changed_by.username AS last_changed_by
FROM requests_app_request AS r
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
LEFT JOIN requests_app_requesthistory AS hist
    ON hist.request_id = r.id
   AND hist.changed_at = (
       SELECT MAX(h2.changed_at)
       FROM requests_app_requesthistory AS h2
       WHERE h2.request_id = r.id
   )
LEFT JOIN auth_user AS changed_by
    ON hist.changed_by_id = changed_by.id
ORDER BY r.created_at DESC;


-- ============================================================
-- 4. Заявки с количеством комментариев выше среднего
-- Используется подзапрос в HAVING
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    COUNT(rc.id) AS comments_count
FROM requests_app_request AS r
LEFT JOIN requests_app_requestcomment AS rc
    ON rc.request_id = r.id
GROUP BY r.id, r.registration_number, r.title
HAVING COUNT(rc.id) > (
    SELECT AVG(comment_count)
    FROM (
        SELECT COUNT(rc2.id) AS comment_count
        FROM requests_app_request AS r2
        LEFT JOIN requests_app_requestcomment AS rc2
            ON rc2.request_id = r2.id
        GROUP BY r2.id
    ) AS stats
)
ORDER BY comments_count DESC, r.registration_number ASC;


-- ============================================================
-- 5. Заявки без комментариев
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    r.created_at
FROM requests_app_request AS r
LEFT JOIN requests_app_requestcomment AS rc
    ON rc.request_id = r.id
WHERE rc.id IS NULL
ORDER BY r.created_at DESC;


-- ============================================================
-- 6. Заявки без истории изменений
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    r.created_at
FROM requests_app_request AS r
LEFT JOIN requests_app_requesthistory AS rh
    ON rh.request_id = r.id
WHERE rh.id IS NULL
ORDER BY r.created_at DESC;


-- ============================================================
-- 7. Отчёт по срокам закрытия заявок
-- Сколько часов заняло закрытие
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    r.created_at,
    r.closed_at,
    ROUND(EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 3600.0, 2) AS resolution_hours,
    ROUND(EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 86400.0, 2) AS resolution_days
FROM requests_app_request AS r
WHERE r.closed_at IS NOT NULL
ORDER BY resolution_hours DESC;


-- ============================================================
-- 8. Среднее время закрытия заявок по приоритетам
-- ============================================================

SELECT
    p.name AS priority_name,
    ROUND(AVG(EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 3600.0), 2) AS avg_resolution_hours,
    ROUND(AVG(EXTRACT(EPOCH FROM (r.closed_at - r.created_at)) / 86400.0), 2) AS avg_resolution_days
FROM requests_app_request AS r
INNER JOIN references_requestpriority AS p
    ON r.priority_id = p.id
WHERE r.closed_at IS NOT NULL
GROUP BY p.id, p.name
ORDER BY avg_resolution_hours DESC, p.name ASC;


-- ============================================================
-- 9. Заявки, закрытые с нарушением срока
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    r.deadline,
    r.closed_at,
    ROUND(EXTRACT(EPOCH FROM (r.closed_at - r.deadline)) / 3600.0, 2) AS overdue_hours
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
WHERE r.deadline IS NOT NULL
  AND r.closed_at IS NOT NULL
  AND r.closed_at > r.deadline
ORDER BY overdue_hours DESC;


-- ============================================================
-- 10. Заявки, срок которых наступит в ближайшие 3 дня
-- И которые ещё не закрыты
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    r.deadline,
    s.name AS status_name
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
WHERE r.closed_at IS NULL
  AND r.deadline IS NOT NULL
  AND r.deadline BETWEEN CURRENT_TIMESTAMP AND (CURRENT_TIMESTAMP + INTERVAL '3 days')
ORDER BY r.deadline ASC;


-- ============================================================
-- 11. Последний комментарий по каждой заявке
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    rc.text AS last_comment_text,
    rc.created_at AS last_comment_created_at,
    author.username AS last_comment_author
FROM requests_app_request AS r
LEFT JOIN requests_app_requestcomment AS rc
    ON rc.request_id = r.id
   AND rc.created_at = (
       SELECT MAX(rc2.created_at)
       FROM requests_app_requestcomment AS rc2
       WHERE rc2.request_id = r.id
   )
LEFT JOIN auth_user AS author
    ON rc.author_id = author.id
ORDER BY r.created_at DESC;


-- ============================================================
-- 12. Исполнители и их загрузка по состояниям
-- CASE + GROUP BY
-- ============================================================

SELECT
    COALESCE(u.username, 'Не назначен') AS executor_name,
    COUNT(r.id) AS total_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NULL) AS open_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NOT NULL) AS closed_requests,
    COUNT(*) FILTER (
        WHERE r.deadline IS NOT NULL
          AND r.deadline < CURRENT_TIMESTAMP
          AND r.closed_at IS NULL
    ) AS overdue_requests
FROM requests_app_request AS r
LEFT JOIN auth_user AS u
    ON r.assigned_to_id = u.id
GROUP BY COALESCE(u.username, 'Не назначен')
ORDER BY total_requests DESC, executor_name ASC;


-- ============================================================
-- 13. Отчёт по переходам статусов
-- Сколько раз происходил переход из одного статуса в другой
-- ============================================================

SELECT
    COALESCE(old_s.name, 'NULL') AS old_status_name,
    COALESCE(new_s.name, 'NULL') AS new_status_name,
    COUNT(rh.id) AS transition_count
FROM requests_app_requesthistory AS rh
LEFT JOIN references_requeststatus AS old_s
    ON rh.old_status_id = old_s.id
LEFT JOIN references_requeststatus AS new_s
    ON rh.new_status_id = new_s.id
GROUP BY
    COALESCE(old_s.name, 'NULL'),
    COALESCE(new_s.name, 'NULL')
ORDER BY transition_count DESC, old_status_name ASC, new_status_name ASC;


-- ============================================================
-- 14. Полный отчёт по заявкам за период
-- Можно использовать в дипломе как пример отчёта
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    cat.name AS category_name,
    p.name AS priority_name,
    s.name AS status_name,
    creator.username AS created_by_username,
    COALESCE(executor.username, 'Не назначен') AS assigned_to_username,
    r.created_at,
    r.deadline,
    r.closed_at,
    CASE
        WHEN r.closed_at IS NOT NULL THEN 'Закрыта'
        WHEN r.deadline IS NOT NULL AND r.deadline < CURRENT_TIMESTAMP THEN 'Просрочена'
        ELSE 'Активна'
    END AS report_state
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
INNER JOIN references_requestcategory AS cat
    ON r.category_id = cat.id
INNER JOIN references_requestpriority AS p
    ON r.priority_id = p.id
INNER JOIN references_requeststatus AS s
    ON r.status_id = s.id
INNER JOIN auth_user AS creator
    ON r.created_by_id = creator.id
LEFT JOIN auth_user AS executor
    ON r.assigned_to_id = executor.id
WHERE r.created_at::date BETWEEN DATE '2026-01-01' AND DATE '2026-12-31'
ORDER BY r.created_at DESC;


-- ============================================================
-- 15. Сводный отчёт по контрагентам
-- Показывает:
-- - общее число заявок
-- - число открытых
-- - число закрытых
-- - число просроченных
-- ============================================================

SELECT
    c.company_name AS contractor_name,
    COUNT(r.id) AS total_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NULL) AS open_requests,
    COUNT(*) FILTER (WHERE r.closed_at IS NOT NULL) AS closed_requests,
    COUNT(*) FILTER (
        WHERE r.deadline IS NOT NULL
          AND r.deadline < CURRENT_TIMESTAMP
          AND r.closed_at IS NULL
    ) AS overdue_requests
FROM contractors_contractor AS c
LEFT JOIN requests_app_request AS r
    ON r.contractor_id = c.id
GROUP BY c.id, c.company_name
ORDER BY total_requests DESC, contractor_name ASC;


-- ============================================================
-- 16. Сводный отчёт по заявкам с количеством комментариев,
-- вложений и записей истории в одной строке
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    c.company_name AS contractor_name,
    (
        SELECT COUNT(*)
        FROM requests_app_requestcomment AS rc
        WHERE rc.request_id = r.id
    ) AS comments_count,
    (
        SELECT COUNT(*)
        FROM requests_app_requestattachment AS ra
        WHERE ra.request_id = r.id
    ) AS attachments_count,
    (
        SELECT COUNT(*)
        FROM requests_app_requesthistory AS rh
        WHERE rh.request_id = r.id
    ) AS history_records_count
FROM requests_app_request AS r
INNER JOIN contractors_contractor AS c
    ON r.contractor_id = c.id
ORDER BY r.created_at DESC;


-- ============================================================
-- 17. Заявки, по которым было больше всего изменений статуса
-- ============================================================

SELECT
    r.registration_number,
    r.title,
    COUNT(rh.id) AS status_changes_count
FROM requests_app_request AS r
LEFT JOIN requests_app_requesthistory AS rh
    ON rh.request_id = r.id
GROUP BY r.id, r.registration_number, r.title
ORDER BY status_changes_count DESC, r.registration_number ASC;


-- ============================================================
-- 18. Обобщённая итоговая отчётная строка за период
-- ============================================================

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
FROM requests_app_request AS r
WHERE r.created_at::date BETWEEN DATE '2026-01-01' AND DATE '2026-12-31';