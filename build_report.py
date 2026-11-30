import html as html_lib
from pathlib import Path

base = r"D:\PhPLabs\colloquium"


def read(path: str) -> str:
    return Path(base + path).read_text(encoding="utf-8")


def esc(text: str) -> str:
    return html_lib.escape(text, quote=False)


def code_block(text: str, path: str | None = None) -> str:
    title = '<div class="code-title">' + esc(path) + "</div>" if path else ""
    return title + '<pre class="code">' + esc(text) + "</pre>"


before_store = """public function store(Request $request): RedirectResponse
{
    $validated = $request->validate([
        'name' => ['required', 'string', 'min:3', 'max:255'],
        'sku' => ['required', 'string', 'max:64', 'unique:products,sku'],
        'price' => ['required', 'numeric', 'min:0'],
        'stock_qty' => ['required', 'integer', 'min:0'],
        'category_id' => ['required', 'integer', 'exists:categories,id'],
        'description' => ['nullable', 'string', 'max:2000'],
        'is_active' => ['nullable', 'boolean'],
    ]);

    $validated['user_id'] = auth()->id();

    Product::create($validated);

    return redirect()
        ->route('shop.index')
        ->with('success', 'Товар успішно створено!');
}"""

web_controller = read(r"\app\Http\Controllers\Web\ProductController.php")
product_model = read(r"\app\Models\Product.php")
customer_model = read(r"\app\Models\Customer.php")
api_controller = read(r"\app\Http\Controllers\Api\ProductApiController.php")
tests_file = read(r"\tests\Feature\ProductWebAndApiConsistencyTest.php")
blade_create = read(r"\resources\views\shop/create.blade.php")
blade_edit = read(r"\resources\views\shop/edit.blade.php")
web_routes = read(r"\routes\web.php")
api_routes = read(r"\routes/api.php")
product_service = read(r"\app\Services\ProductService.php")
product_dto = read(r"\app\DTOs\ProductDTO.php")
store_req = read(r"\app\Http\Requests\StoreProductRequest.php")
update_req = read(r"\app\Http\Requests\UpdateProductRequest.php")
product_resource = read(r"\app\Http\Resources\ProductResource.php")
product_policy = read(r"\app\Policies\ProductPolicy.php")
system_controller = read(r"\app\Http\Controllers\SystemController.php")

body = """<h2>1. Титульна сторінка</h2>
<h1>КОЛОКВІУМ</h1>
<p class="tp-topic"><strong>Архітектурний аудит та оптимізація вебзастосунку на базі PHP/Laravel</strong></p>
<p class="tp-line">Варіант №6</p>
<p class="tp-line">Дисципліна: «Технології розробки програмного забезпечення»</p>
<p class="tp-line">Виконав: Гавриленко Олексій (Al-Hav-ic)</p>
<p class="tp-line">Студент групи КН-41</p>
<p class="tp-line">Карпатський національний університет</p>
<p class="tp-line">м. Івано-Франківськ</p>
<p class="tp-line">GitHub: <a href="https://github.com/Al-Hav-ic/colloquium-arch-audit">https://github.com/Al-Hav-ic/colloquium-arch-audit</a></p>

<h2>2. Мета роботи та характеристика предметної галузі</h2>
<p>Мета колоквіуму — провести архітектурний аудит вебзастосунку «Система продажу товарів у супермаркеті», застосувати вичерпніші патерни архітектури (Service Layer, DTO, FormRequest, JsonResource, Policies) та механізми оптимізації продуктивності (кешування маршрутів, eager loading), а також сформувати науково-практичний звіт.</p>
<p>Предметна галузь — інформаційна система продажу товарів у супермаркеті на стеку PHP 8.2 / Laravel 12 / Blade / Eloquent / SQLite. Ключові сутності бази даних: <strong>User</strong>, <strong>Customer</strong>, <strong>Product</strong>, <strong>Category</strong>, <strong>Order</strong>, <strong>OrderItem</strong> (допоміжно — Discount, Payment, Cart, CartItem, Review).</p>
<p>Ролі користувачів: <strong>гість</strong> (перегляд каталогу та товарів), <strong>покупець</strong> (оформлення замовлення), <strong>адміністратор</strong> (управління товарами та довідниками), <strong>модератор</strong> (одобрення відгуків).</p>
<p>Основні прецеденти, взяті з лабораторної роботи №2: переглянути каталог, переглянути товар, додати товар, оформити замовлення, застосувати знижку.</p>

<h2>3. Відповіді на теоретично-практичні питання (варіант 6)</h2>

<h3>Питання 1. Принцип єдиної відповідальності (SRP) у трирівневій архітектурі</h3>
<p>У трирівневій архітектурі вебзастосунку (презентатор/контролер → сервісний шар/бізнес → модель/інфраструктура) принцип SRP застосовується на кожному з рівнів. <strong>«Тонкий» контролер</strong> має лише одну відповідальність — приймати HTTP-запит, делегувати бізнес-логіку та формувати HTTP-відповідь; усі дії бізнес-логіки виносяться у сервісний шар.</p>
<p>Після рефакторингу в колоквіумі в «тонкому» контролері Web-контролера залишаються 4 чіткі обов'язки:</p>
<ol>
<li>Прийняти HTTP-запит (через FormRequest).</li>
<li>Делегувати бізнес-логіку сервісному шару (Service).</li>
<li>Сформувати HTTP-відповідь (через Redirect або JsonResource).</li>
<li>Повернути статус-код і дані.</li>
</ol>
<p><strong>До рефакторингу (лаб. 5, store):</strong></p>
@@BEFORE@@
<p><strong>Після рефакторингу (колоквіум):</strong></p>
@@WEBCTL@@
<p>У «до»-версії метод <code>store</code> поєднував три відповідальності: валідацію, масове створення (Mass Assignment) та побудову відповіді-редиректа — займало понад 20 рядків і робило контролер відповідальним за бізнес-правила. Після рефакторингу метод скоротився до 6 рядків (DTO + Service + redirect), а validation, creation та policy винесені в окремі класи.</p>

<h3>Питання 2. Захист від масового призначення та приведення типів</h3>
<p>Ризик Mass Assignment: коли в <code>Model::create($array)</code> передається довільний масив, Laravel записує в таблицю всі ключі, присутні в <code>$fillable</code>. Якщо список відкритий (не заданий), зловмисник може передати призначення <code>is_admin</code> та інші службові поля.</p>
<p>Властивість <code>$fillable</code> визначає білий список полів, що дозволені для масового призначення; масив або метод <code>$casts</code> перетворює типи при читанні/записі (decimal→float, boolean, integer), що запобігає помилкам типів.</p>
<p><strong>Модель Product:</strong></p>
@@PRODUCT@@
<p><strong>Модель Customer:</strong></p>
@@CUSTOMER@@

<h3>Питання 3. Наскрізне тестування єдності бізнес-логіки Web + API</h3>
<p>Ціль — довести, що вебформа та REST API викликають <strong>один і той самий</strong> сервісний шар і формують <strong>ідентичний стан</strong> у базі даних. Реальна реалізація колоквіуму: <code>Api.ProductApiController</code> тепер використовує той самий <code>ProductService</code>, що й веб-контролер, а самі запити проходять через <code>StoreProductRequest</code> / <code>UpdateProductRequest</code> та <code>ProductDTO</code>.</p>
<p>Фрагмент тесту (<code>tests/Feature/ProductWebAndApiConsistencyTest.php</code>):</p>
@@TESTS@@

<h3>Питання 4. Серверний рендеринг (SSR) та захист HTML-форм</h3>
<p>Blade-рушій забезпечує серверний рендеринг (SSR) та захист від XSS через автоматичне екранування (<code>{{ }}</code> використовує <code>htmlspecialchars</code>). Захист від CSRF надає директива <code>@csrf</code>, яка генерує приховане поле токена; підміна HTTP-методу через <code>@method('PUT')</code> дозволяє використовувати HTML-форму з методом POST для маршрутів PUT/PATCH/DELETE (Laravel читає поле <code>_method</code> і маршрутизує запит).</p>
<p><strong>Форма створення (resources/views/shop/create.blade.php):</strong></p>
@@BLADE_CREATE@@
<p><strong>Форма редагування (resources/views/shop/edit.blade.php):</strong></p>
@@BLADE_EDIT@@

<h2>4. Візуальний архітектурний аудит (UML-діаграма класів)</h2>
<p>Процедура генерації діаграми: <code>composer require andyabih/laravel-to-uml --dev</code>; <code>php artisan vendor:publish --provider="Andyabih\\LaravelToUML\\LaravelToUMLServiceProvider"</code>; <code>APP_ENV=local</code>, <code>APP_DEBUG=true</code>; <code>php artisan optimize:clear</code>; <code>php artisan serve</code>; відкрити <code>http://127.0.0.1:8000/uml</code>; експортувати зображення.</p>
<p>Рис. 1 — UML-діаграма класів інформаційної системи «Супермаркет» (Product vertical slice, нормалізований вивід рушія <code>nomnoml</code>).</p>
@@UML_IMG@@
<p>Аналіз текстового графа залежностей: ланцюжок <code>Controller → FormRequest → Service → Model</code> простежується, а для API та Web використовується одна спільна ланцюжина (<code>Api.ProductApiController → StoreProductRequest → ProductDTO → ProductService → Product</code>).</p>
@@GRAPH@@

<h2>5. Аудит системи маршрутизації та оптимізації кешування</h2>
<h3>4.1. Лістинг routes/web.php</h3>
@@WEBROUTES@@
<h3>4.2. Лістинг routes/api.php</h3>
@@APIROUTES@@
<h3>4.3. Перелік активних маршрутів</h3>
<p>Рис. 2 — Результат виконання команди <code>php artisan route:list --except-vendor -v</code> (частина 1 з 4).</p>
@@RL1@@
<p>Рис. 3 — Результат виконання команди <code>php artisan route:list --except-vendor -v</code> (частина 2 з 4).</p>
@@RL2@@
<p>Рис. 4 — Результат виконання команди <code>php artisan route:list --except-vendor -v</code> (частина 3 з 4).</p>
@@RL3@@
<p>Рис. 5 — Результат виконання команди <code>php artisan route:list --except-vendor -v</code> (частина 4 з 4).</p>
@@RL4@@
<h3>4.4. Перевірка кешування маршрутів</h3>
<p>Рис. 6 — Вивід команди <code>php artisan route:cache</code>.</p>
@@RLCACHE@@
<p>Рис. 7 — Вивід команди <code>php artisan route:clear</code>.</p>
@@RLCLEAR@@
<p>Компіляція маршрутів у файл <code>bootstrap/cache/routes-v7.php</code> дозволяє Laravel завантажувати готову карту маршрутів замість повторного парсингу при кожному запиті. Анонімні функції (<code>Closure</code>) не серіалізуються в кеш і тому блокують кешування — у цьому проєкті усі маршрути використовують методи контролерів.</p>

<h2>6. Загальні висновки</h2>
<p>Впровадження Service Layer, DTO, FormRequest, JsonResource та Policies забезпечує принцип SRP, захищає від Mass Assignment, дозволяє одноразово тестувати бізнес-логіку Web і API та одночасно керувати доступом. Blade-рушій забезпечує SSR з захистом від XSS/CSRF, а механізми кешування маршрутів і eager loading оптимізують продуктивність вебзастосунку.</p>
"""

html_doc = """<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<title>Колоквіум — Архітектурний аудит та оптимізація вебзастосунку на базі PHP/Laravel</title>
<style>
body { font-family: "Times New Roman", serif; font-size: 12pt; line-height: 1.5; margin: 2cm; }
h1 { font-size: 16pt; text-align: center; }
h2 { font-size: 14pt; margin-top: 18pt; }
h3 { font-size: 12pt; margin-top: 12pt; }
p { text-align: justify; }
.tp-topic { text-align: center; font-size: 15pt; font-weight: bold; margin-top: 3cm; }
.tp-line { text-align: center; font-size: 13pt; margin: 2pt 0; }
.code-title { font-weight: bold; font-size: 10pt; margin-top: 8pt; }
.code { font-family: Consolas, monospace; font-size: 9pt; background: #f4f4f4; padding: 8px; border: 1px solid #ccc; white-space: pre; overflow-x: auto; }
img { max-width: 100%; height: auto; display: block; margin: 10pt auto; }
.caption { text-align: center; font-style: italic; font-size: 10pt; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; }
th, td { border: 1px solid #000; padding: 4pt; font-size: 10pt; }
th { background: #eee; }
ul, ol { margin: 4pt 0; }
</style>
</head>
<body>
@@BODY@@
</body>
</html>
"""

body = body.replace("@@BEFORE@@", code_block(before_store, "До: app/Http/Controllers/Web/ProductController.php — store() (лаб. 5)"))
body = body.replace("@@WEBCTL@@", code_block(web_controller, "Після: app/Http/Controllers/Web/ProductController.php (store/update/destroy)"))
body = body.replace("@@PRODUCT@@", code_block(product_model, "app/Models/Product.php ($fillable, $casts)"))
body = body.replace("@@CUSTOMER@@", code_block(customer_model, "app/Models/Customer.php ($fillable, $casts)"))
body = body.replace("@@TESTS@@", code_block(tests_file, "tests/Feature/ProductWebAndApiConsistencyTest.php"))
body = body.replace("@@BLADE_CREATE@@", code_block(blade_create, "resources/views/shop/create.blade.php"))
body = body.replace("@@BLADE_EDIT@@", code_block(blade_edit, "resources/views/shop/edit.blade.php"))
body = body.replace("@@WEBROUTES@@", code_block(web_routes, "routes/web.php"))
body = body.replace("@@APIROUTES@@", code_block(api_routes, "routes/api.php"))
body = body.replace("@@UML_IMG@@", '<img src="uml-diagram.png" alt="UML diagram">')
body = body.replace("@@GRAPH@@", code_block(
    "Web.ProductController -> StoreProductRequest -> ProductService -> Product\n"
    "Api.ProductApiController -> StoreProductRequest -> ProductDTO -> ProductService -> Product\n"
    "ProductService -> ProductDTO -> Product\n"
    "ProductPolicy -> User\n"
    "ProductPolicy -> Product",
    "Текстовий граф залежностей (Product vertical slice)",
))
body = body.replace("@@RL1@@", '<img src="docs/audit/route-list-1.png" alt="route list part 1">')
body = body.replace("@@RL2@@", '<img src="docs/audit/route-list-2.png" alt="route list part 2">')
body = body.replace("@@RL3@@", '<img src="docs/audit/route-list-3.png" alt="route list part 3">')
body = body.replace("@@RL4@@", '<img src="docs/audit/route-list-4.png" alt="route list part 4">')
body = body.replace("@@RLCACHE@@", '<img src="docs/audit/route-cache.png" alt="route cache">')
body = body.replace("@@RLCLEAR@@", '<img src="docs/audit/route-clear.png" alt="route clear">')

html_doc = html_doc.replace("@@BODY@@", body)

out = base + r"\report.html"
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(html_doc)
print("report.html written")
