# Colloquium — Архітектурний аудит та оптимізація вебзастосунку на базі PHP/Laravel

[![PHP CI](https://github.com/Al-Hav-ic/colloquium-arch-audit/actions/workflows/php-ci.yml/badge.svg?branch=main)](https://github.com/Al-Hav-ic/colloquium-arch-audit/actions/workflows/php-ci.yml)

Колоквіум, **варіант №6**. Предметна область — інформаційна система продажу
товарів у супермаркеті (Laravel 12 + Blade + Sanctum + SQLite).

**Студент:** Гавриленко Олексій (Al-Hav-ic), група КН-41.

## Звітні матеріали

| Файл | Призначення |
|---|---|
| [`report.pdf`](report.pdf) | Звіт у PDF (титульна сторінка, 5 розділів, лістинги, рисунки) |
| [`report.docx`](report.docx) | Редакційна версія звіту в DOCX |
| [`uml-diagram.png`](uml-diagram.png) | UML-діаграма класів окремим файлом (висока роздільність) |
| [`docs/uml/uml-source.nomnoml`](docs/uml/uml-source.nomnoml) | Повне nomnoml-джерело діаграми |
| [`docs/uml/package-source.nomnoml`](docs/uml/package-source.nomnoml) | Сирий вивід пакета `andyabih/laravel-to-uml` |
| [`docs/audit/`](docs/audit) | Повні виводи `route:list`, `route:cache`, `route:clear`, тестів і PNG-скріншоти |

## Архітектурні патерни (варіант 6)

- **Thin controller / SRP:** `app/Http/Controllers/Web/ProductController.php`,
  `app/Http/Controllers/Api/ProductApiController.php` — приймання запиту,
  авторизація, делегування сервісу, формування відповіді.
- **Service Layer:** `app/Services/ProductService.php` — єдина точка
  створення/оновлення товару для Web і API.
- **DTO:** `app/DTOs/ProductDTO.php` — типізований контракт бізнес-даних.
- **FormRequest:** `app/Http/Requests/StoreProductRequest.php`,
  `UpdateProductRequest.php` — валідація до контролера.
- **JsonResource:** `app/Http/Resources/ProductResource.php` — стабільний
  JSON-контракт API.
- **Policy:** `app/Policies/ProductPolicy.php` — власник може змінювати товар,
  інші отримують 403.
- **Mass Assignment / casts:** `app/Models/Product.php`, `Customer.php` —
  `$fillable` і `$casts`.
- **SSR/XSS/CSRF:** Blade-шаблони `resources/views/shop/*.blade.php`,
  `@csrf`, `@method('PUT')`, екранування `{{ }}`.

## Швидкий запуск

```powershell
composer install
copy .env.example .env
php artisan key:generate
php artisan migrate:fresh --seed
php artisan serve
```

Демо-акаунти після сідування:

| Email | Пароль | Роль |
|---|---|---|
| `owner@lab.test` | `password123` | власник товарів |
| `neighbour@lab.test` | `password123` | інший користувач (перевірка 403) |

Основні сторінки: `/` (каталог), `/shop`, `/login`, `/manage/...`,
`/api/v1/products`, `/docs` (Swagger UI).

## UML-діаграма

```powershell
composer require andyabih/laravel-to-uml --dev
php artisan vendor:publish --provider="Andyabih\LaravelToUML\LaravelToUMLServiceProvider"
php artisan optimize:clear
php artisan serve
# відкрити http://127.0.0.1:8000/uml
```

Для читабельної діаграми в звіті використано нормалізоване nomnoml-джерело
`docs/uml/uml-source.nomnoml` (той самий рушій `nomnoml`, що й у пакеті):
виключено службові класи лаб. 1–4, виправлено напрями зв'язків
`belongsToMany(...)->withTimestamps()` і залишено ключовий зріз Product.

## Аудит маршрутизації

```powershell
php artisan route:list --except-vendor -v
php artisan route:cache
php artisan route:clear
```

У `routes/web.php` та `routes/api.php` немає Closure-маршрутів: `/health`,
`/system-info` винесено в `SystemController`, `/api/v1/user` — в
`Api\AuthController::user()`. Це дозволяє повністю серіалізувати карту
маршрутів у `bootstrap/cache/routes-v7.php`.

## Тести

```powershell
php artisan test
```

Очікуваний результат: **40 passed (136 assertions)**. Ключові тести:

- `tests/Feature/ProductWebAndApiConsistencyTest.php` — Web і API викликають
  один `ProductService::create()` та формують ідентичний стан БД.
- `tests/Feature/PersistenceProtectionTest.php` — `$fillable`/`$casts` і
  захист від підміни `user_id`.
- `tests/Feature/ProductApiSecurityTest.php` — Sanctum + ProductPolicy (403).

## CI

GitHub Actions workflow `.github/workflows/php-ci.yml`: Pint + PHPUnit на
кожен push/PR у `main`.
