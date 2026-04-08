# ER-диаграмма

## Новые таблицы

### 1. requests_request
Главная таблица заявок.

Поля:
- id (PK)
- registration_number
- contractor_id (FK -> contractors_contractor.id)
- category_id (FK -> references_request_category.id)
- priority_id (FK -> references_request_priority.id)
- status_id (FK -> references_request_status.id)
- title
- description
- created_by_id
- assigned_to_id
- created_at
- updated_at
- deadline
- closed_at

---

### 2. requests_request_history
История изменения статусов заявки.

Поля:
- id (PK)
- request_id (FK -> requests_request.id)
- changed_by_id
- old_status_id (FK -> references_request_status.id)
- new_status_id (FK -> references_request_status.id)
- comment
- changed_at

---

### 3. requests_request_comment
Комментарии к заявке.

Поля:
- id (PK)
- request_id (FK -> requests_request.id)
- author_id
- text
- created_at

---

### 4. requests_request_attachment
Вложения к заявке.

Поля:
- id (PK)
- request_id (FK -> requests_request.id)
- original_name
- stored_file_name
- file_path
- file_size
- mime_type
- uploaded_by_id
- uploaded_at

---

## Связи

### contractors_contractor -> requests_request
Один контрагент может иметь много заявок.

Связь:
- contractors_contractor (1)
- requests_request (M)

---

### references_request_category -> requests_request
Одна категория может использоваться во многих заявках.

Связь:
- references_request_category (1)
- requests_request (M)

---

### references_request_priority -> requests_request
Один приоритет может использоваться во многих заявках.

Связь:
- references_request_priority (1)
- requests_request (M)

---

### references_request_status -> requests_request
Один статус может использоваться во многих заявках.

Связь:
- references_request_status (1)
- requests_request (M)

---

### requests_request -> requests_request_history
Одна заявка может иметь много записей истории.

Связь:
- requests_request (1)
- requests_request_history (M)

---

### requests_request -> requests_request_comment
Одна заявка может иметь много комментариев.

Связь:
- requests_request (1)
- requests_request_comment (M)

---

### requests_request -> requests_request_attachment
Одна заявка может иметь много вложений.

Связь:
- requests_request (1)
- requests_request_attachment (M)

---

## Логика удаления

### Для requests_request
Удаление заявки автоматически удаляет:
- историю,
- комментарии,
- вложения.

Это сделано через `ON DELETE CASCADE`.

---

### Для справочников и контрагентов
Удаление записей, на которые уже ссылаются заявки, запрещено через `ON DELETE RESTRICT`.

Это защищает систему от потери целостности данных.

---

## Почему user-поля пока без FK

Поля:
- created_by_id
- assigned_to_id
- changed_by_id
- author_id
- uploaded_by_id

пока заданы как обычные `BIGINT`, а не внешние ключи.

Причина:
- дальше система будет строиться вокруг Django user model;
- итоговая таблица пользователей должна быть согласована с Django;
- так мы не ломаем будущие миграции, но уже закладываем правильную структуру данных.

Позже эти поля будут отражены в Django-моделях как связи с пользователями.