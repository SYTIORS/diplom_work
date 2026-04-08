# ER-диаграмма

## Таблицы

### 1. accounts_role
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

### 2. references_request_category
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

### 3. references_request_priority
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

### 4. references_request_status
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

### 5. contractors_contractor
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

## Связи на текущем этапе

Пока прямых внешних ключей между этими таблицами нет.

Но дальше:
- requests_request будет ссылаться на contractors_contractor
- requests_request будет ссылаться на:
  - references_request_category
  - references_request_priority
  - references_request_status

---

## Логика проектирования

1. Все справочники вынесены отдельно, чтобы:
   - не хранить статусы и приоритеты строками,
   - избежать дублирования,
   - упростить фильтрацию и отчёты.

2. Контрагенты вынесены в отдельную таблицу, чтобы:
   - одна компания могла иметь много заявок,
   - можно было вести отдельный реестр контрагентов,
   - можно было строить отчёты по контрагентам.

3. Во всех таблицах есть:
   - created_at
   - updated_at
   Это нужно для аудита, мониторинга и отчётности.