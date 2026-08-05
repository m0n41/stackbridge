# Тестовое задание: собственная аутентификация и авторизация

Django + DRF + PostgreSQL. `django.contrib.auth` и `contrib.admin` отключены,
всё написано с нуля.

## Запуск

Нужен PostgreSQL. База и пароль настраиваются в `.env` (см. `.env.example`).

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed
python manage.py runserver
```

### Тестовые аккаунты

Пароль у всех — `Passw0rd!`.

| email               | id | роль    |
|---------------------|----|---------|
| admin@test.com      | 1  | admin   |
| manager@test.com    | 2  | manager |
| user1@test.com      | 3  | user    |
| user2@test.com      | 4  | user    |

## Аутентификация

Пароли — bcrypt (12 раундов), максимум 64 символа. Пароль в базе не хранится
в открытом виде, соль генерируется на каждый пароль отдельно.

Логин выдаёт JWT (HS256, TTL 60 минут). В payload:

```json
{
  "sub": "3",
  "jti": "f9bed8dc-...",
  "iat": 1785935453,
  "exp": 1785939053
}
```

`jti` — id записи в таблице `sessions`. Это нужно, чтобы logout работал:
чистый JWT нельзя отозвать до истечения `exp`, поэтому при logout мы просто
проставляем `revoked_at` в сессии, и следующий запрос с тем же токеном
получит 401.

Middleware (`apps/accounts/middleware.py`) на каждом запросе:
- читает `Authorization: Bearer <token>`;
- проверяет подпись и `exp`;
- проверяет сессию (не отозвана, не истекла);
- проверяет `is_active` у пользователя;
- кладёт объект в `request.auth_user`.

Мягкое удаление (`DELETE /api/users/me`) ставит `is_active=False`
и вызывает `revoke_all_sessions` — иначе выданный ранее токен продолжил бы
работать.

## Авторизация

### Таблицы

- **roles** — `code`, `name` (admin / manager / user / guest).
- **business_elements** — `code`, `name` (users / products / shops / orders / access_rules).
- **access_roles_rules** — правило доступа для пары (роль, элемент). 7 булевых
  флагов: `read`, `read_all`, `create`, `update`, `update_all`, `delete`,
  `delete_all`. Уникально по (role, element).

### Смысл флагов

| Флаг                    | Что даёт                                              |
|-------------------------|-------------------------------------------------------|
| `read_permission`       | читать свои объекты (`obj.owner_id == user.id`)       |
| `read_all_permission`   | читать любые объекты                                  |
| `create_permission`     | создавать (owner = сам пользователь)                  |
| `update_permission`     | редактировать свои                                    |
| `update_all_permission` | редактировать любые                                   |
| `delete_permission`     | удалять свои                                          |
| `delete_all_permission` | удалять любые                                         |

Все флаги по умолчанию `False` — если правила для пары нет, доступа нет.

### Алгоритм проверки

Функция `check_access(role_id, element_code, action, is_owner=None)` в
`apps/access/engine.py`:

1. Нет правила → `False`.
2. `{action}_all_permission = True` → `True`.
3. `{action}_permission = True`:
   - `is_owner=None` (список) → `True`, отдаём отфильтрованный по владельцу список;
   - `is_owner=True` → `True`;
   - `is_owner=False` → `False`.
4. Иначе `False`.

### 401 vs 403

| Ситуация                                                | Код |
|---------------------------------------------------------|-----|
| Нет заголовка Authorization                             | 401 |
| Токен битый / просрочен                                 | 401 |
| Сессия отозвана (logout)                                | 401 |
| Пользователь деактивирован                              | 401 |
| Пользователь опознан, но правило запрещает              | 403 |
| Есть право «на свои», объект чужой                      | 403 |

### Матрица прав (seed)

`+` = `True`, `.` = `False`.

| роль    | элемент       | r | r_all | c | u | u_all | d | d_all |
|---------|---------------|:-:|:-----:|:-:|:-:|:-----:|:-:|:-----:|
| admin   | все элементы  | + | +     | + | + | +     | + | +     |
| manager | users         | + | +     | . | + | .     | . | .     |
| manager | products      | + | +     | + | + | +     | + | .     |
| manager | shops         | + | +     | . | . | .     | . | .     |
| manager | orders        | + | +     | + | + | +     | . | .     |
| manager | access_rules  | + | +     | . | . | .     | . | .     |
| user    | users         | + | .     | . | + | .     | + | .     |
| user    | products      | + | +     | . | . | .     | . | .     |
| user    | shops         | + | +     | . | . | .     | . | .     |
| user    | orders        | + | .     | + | + | .     | + | .     |
| user    | access_rules  | . | .     | . | . | .     | . | .     |
| guest   | products/shops| + | +     | . | . | .     | . | .     |
| guest   | остальные     | . | .     | . | . | .     | . | .     |

## API

### Аутентификация и профиль

| Метод   | URL                     | Что делает                       |
|---------|-------------------------|----------------------------------|
| POST    | `/api/auth/register`    | Регистрация                      |
| POST    | `/api/auth/login`       | Логин, выдача токена             |
| POST    | `/api/auth/logout`      | Отзыв текущей сессии             |
| GET     | `/api/users/me`         | Свой профиль                     |
| PATCH   | `/api/users/me`         | Обновить ФИО                     |
| DELETE  | `/api/users/me`         | Мягкое удаление                  |

### Бизнес-объекты

Для `products`, `orders`, `shops`:

| Метод   | URL                       |
|---------|---------------------------|
| GET     | `/api/{resource}/`        |
| POST    | `/api/{resource}/`        |
| GET     | `/api/{resource}/<id>`    |
| PATCH   | `/api/{resource}/<id>`    |
| DELETE  | `/api/{resource}/<id>`    |

### Админский API

| Метод                | URL                                  |
|----------------------|--------------------------------------|
| GET                  | `/api/admin/roles/`                  |
| GET                  | `/api/admin/business-elements/`      |
| GET / POST           | `/api/admin/access-rules/`           |
| GET / PATCH / DELETE | `/api/admin/access-rules/<id>`       |

## Примеры

Логин:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user1@test.com\",\"password\":\"Passw0rd!\"}"
```

Свой профиль:

```bash
curl -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8000/api/users/me
```

Список заказов — user видит только свои, admin все:

```bash
curl -H "Authorization: Bearer $TOKEN_USER1" http://127.0.0.1:8000/api/orders/
curl -H "Authorization: Bearer $TOKEN_ADMIN" http://127.0.0.1:8000/api/orders/
```

Попытка залезть в чужой заказ:

```bash
curl -H "Authorization: Bearer $TOKEN_USER1" http://127.0.0.1:8000/api/orders/3
# 403
```

Админ меняет правило доступа:

```bash
curl -X PATCH http://127.0.0.1:8000/api/admin/access-rules/14 \
  -H "Authorization: Bearer $TOKEN_ADMIN" \
  -H "Content-Type: application/json" \
  -d "{\"read_permission\": false}"
```

## Тесты

```bash
python manage.py test tests.test_engine
```

## Структура

```
config/            settings, корневой роутинг
apps/accounts/     пользователи, роли, сессии, login/logout, middleware
apps/access/       правила доступа, движок, админский API
apps/business/     mock-объекты (products / orders / shops)
tests/             тесты
```
