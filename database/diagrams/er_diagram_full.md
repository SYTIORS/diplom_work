# Итоговая ER-диаграмма базы данных

## 1. Справочники

### accounts_role
Справочник ролей пользователей.

Поля:
- id (PK)
- code
- name
- description
- is_active
- created_at
- updated_at

---

### references_request_category
Справочник категорий заявок.

Поля:
- id (PK)
- code
- name
- description
- sort_order
- is_active
- created_at
- updated_at

---

### references_request_priority
Справочник приоритетов заявок.

Поля:
- id (PK)
- code
- name
- description
- sort_order
- level_value
- color
- is_active
- created_at
- updated_at

---

### references_request_status
Справочник статусов заявок.

Поля:
- id (PK)
- code
- name
- description
- sort_order
- color
- is_final
- is_active
- created_at
- updated_at

---

## 2. Основные сущности

### contractors_contractor
Таблица контрагентов.

Поля:
- id (PK)
- company_name
- contractor_code
- tax_number
- address
- phone
- email
- contact_person
- is_active
- created_at
- updated_at

---

### requests_request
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

### requests_request_history
История изменения статусов.

Поля:
- id (PK)
- request_id (FK -> requests_request.id)
- changed_by_id
- old_status_id (FK -> references_request_status.id)
- new_status_id (FK -> references_request_status.id)
- comment
- changed_at

---

### requests_request_comment
Комментарии к заявке.

Поля:
- id (PK)
- request_id (FK -> requests_request.id)
- author_id
- text
- created_at

---

### requests_request_attachment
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

### accounts_profile
Профиль пользователя.

Поля:
- id (PK)
- user_id
- role_id (FK -> accounts_role.id)
- middle_name
- phone
- department
- position
- is_active
- created_at
- updated_at

---

## 3. Связи

### accounts_role -> accounts_profile
Одна роль может быть назначена многим пользователям.

Связь:
- accounts_role (1)
- accounts_profile (M)

---

### contractors_contractor -> requests_request
Один контрагент может иметь много заявок.

Связь:
- contractors_contractor (1)
- requests_request (M)

---

### references_request_category -> requests_request
Одна категория используется во многих заявках.

Связь:
- references_request_category (1)
- requests_request (M)

---

### references_request_priority -> requests_request
Один приоритет используется во многих заявках.

Связь:
- references_request_priority (1)
- requests_request (M)

---

### references_request_status -> requests_request
Один статус может быть у многих заявок.

Связь:
- references_request_status (1)
- requests_request (M)

---

### references_request_status -> requests_request_history
Статусы участвуют в истории изменений.

Связь:
- references_request_status (1)
- requests_request_history (M)

---

### requests_request -> requests_request_history
Одна заявка имеет много записей истории.

Связь:
- requests_request (1)
- requests_request_history (M)

---

### requests_request -> requests_request_comment
Одна заявка имеет много комментариев.

Связь:
- requests_request (1)
- requests_request_comment (M)

---

### requests_request -> requests_request_attachment
Одна заявка имеет много вложений.

Связь:
- requests_request (1)
- requests_request_attachment (M)

---

## 4. Логика пользователей

В дипломной SQL-логике пользователь представлен так:

- базовый пользователь системы существует отдельно;
- расширение его данных хранится в `accounts_profile`;
- роль пользователя задаётся через `accounts_role`.

В реальном Django-проекте это будет реализовано так:

- используется встроенная модель `User` или кастомный пользователь;
- `accounts_profile.user` — связь `OneToOneField` с пользователем;
- `accounts_profile.role` — связь `ForeignKey` на `Role`.

Поля в таблицах заявок:
- created_by_id
- assigned_to_id
- changed_by_id
- author_id
- uploaded_by_id

в SQL-части пока хранятся как идентификаторы пользователя.

На уровне Django они будут преобразованы в нормальные внешние ключи к модели пользователя.