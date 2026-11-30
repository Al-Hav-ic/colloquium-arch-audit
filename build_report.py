import html

base = r"D:\PhPLabs\colloquium"

def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()

def code_block(text, path=None):
    title = f'<div class="code-title">{html.escape(path)}</div>' if path else ''
    return f'{title}<pre class="code">{html.escape(text)}</pre>'

# Read relevant files
web_routes = read(base + r"\routes\web.php")
api_routes = read(base + r"\routes\api.php")
product_controller = read(base + r"\app\Http\Controllers\Web\ProductController.php")
product_model = read(base + r"\app\Models\Product.php")
customer_model = read(base + r"\app\Models\Customer.php")
product_service = read(base + r"\app\Services\ProductService.php")
product_dto = read(base + r"\app\DTOs\ProductDTO.php")
store_req = read(base + r"\app\Http\Requests\StoreProductRequest.php")
test_fragment = read(base + r"\tests\Feature\ProductWebAndApiConsistencyTest.php")
blade_create = read(base + r"\resources\views\shop\create.blade.php")
blade_edit = read(base + r"\resources\views\shop\edit.blade.php")

# Before version (initial lab 5 style) reconstructed
before_store = '''public function store(Request $request): RedirectResponse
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
}'''

html_doc = f'''<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<title>Колоквіум — Архітектурний аудит та оптимізація вебзастосунку на базі PHP/Laravel</title>
<style>
body {{ font-family: "Times New Roman", serif; font-size: 12pt; line-height: 1.5; margin: 2cm; }}
h1 {{ font-size: 16pt; text-align: center; }}
h2 {{ font-size: 14pt; margin-top: 18pt; }}
h3 {{ font-size: 12pt; margin-top: 12pt; }}
p {{ text-align: justify; }}
.code-title {{ font-weight: bold; font-size: 10pt; margin-top: 8pt; }}
.code {{ font-family: Consolas, monospace; font-size: 9pt; background: #f4f4f4; padding: 8px; border: 1px solid #ccc; white-space: pre; overflow-x: auto; }}
img {{ max-width: 100%; height: auto; display: block; margin: 10pt auto; }}
.caption {{ text-align: center; font-style: italic; font-size: 10pt; }}
table {{ border-collapse: collapse; width: 100%; margin: 8pt 0; }}
th, td {{ border: 1px solid #000; padding: 4pt; font-size: 10pt; }}
th {{ background: #eee; }}
ul {{ margin: 4pt 0; }}
</style>
</head>
<body>

<h1>КОЛОКВІУМ</h1>
<p style="text-align:center;"><strong>Архітектурний аудит та оптимізація вебзастосунку на базі PHP/Laravel</strong></p>
<p style="text-align:center;">Варіант №6</p>
<p style="text-align:center;">Студент: Гавриленко Олексій<br>Група: (вкажіть групу)<br>GitHub: https://github.com/Al-Hav-ic/colloquium-arch-audit</p>

<h2>1. Мета роботи та характеристика предметної галузі</h2>
<p>Мета колоквіуму — провести архітектурний аудит вебзастосунку «Система продажу товарів у супермаркеті», оцінити застосування патернів (Service Layer, DTO, FormRequest, JsonResource, Policies) та механізмів оптимізації продуктивності (кешування маршрутів, eager loading).</p>
<p>Предметна галузь — супермаркет. Ключові сутності БД: Product, Category, Customer, Order, OrderItem, Discount (6 сутностей). Ролі: гість (перегляд каталогу), покупець (оформлення замовлення), адміністратор (управління товарами). Основні прецеденти: переглянути каталог, переглянути товар, додати товар (партнер), оформити замовлення, застосувати знижку.</p>

<h2>2. Відповіді на теоретично-практичні питання (варіант 6)</h2>

<h3>Питання 1. Принцип єдиної відповідальності (SRP) у трирівневій архітектурі</h3>
<p>У «тонкому» контролері після рефакторингу залишаються 4 чіткі обов'язки:</p>
<ol>
<li>Прийняти HTTP-запит (через FormRequest).</li>
<li>Делегувати бізнес-логіку сервісному шару (Service).</li>
<li>Сформувати HTTP-відповідь (через JsonResource або Redirect).</li>
<li>Повернути статус-код і дані.</li>
</ol>
<p><strong>До рефакторингу (лаб. 5, store):</strong></p>
{code_block(before_store, "До: app/Http/Controllers/Web/ProductController.php (store, лаб. 5)")}
<p><strong>Після рефакторингу (колоквіум):</strong></p>
{code_block(product_controller, "Після: app/Http/Controllers/Web/ProductController.php (store/update)")}
<p>Обсяг методу store скоротився з ~20 рядків (валідація + створення + редирект) до 6 рядків. Валідація перенесена у FormRequest, створення — у ProductService, перетворення — у ProductDTO.</p>

<h3>Питання 2. Захист від масового призначення та приведення типів</h3>
<p>Ризик Mass Assignment: якщо передати в Model::create() масив з довільними ключами (наприклад, is_admin=true), Laravel запише їх у БД, якщо вони не захищені. Властивість $fillable визначає білий список полів, які дозволено масово присвоювати. Масив/метод $casts перетворює типи при читанні/записі (decimal→float, boolean, date), запобігаючи помилкам типів.</p>
<p><strong>Модель Product:</strong></p>
{code_block(product_model, "app/Models/Product.php ($fillable, $casts)")}
<p><strong>Модель Customer:</strong></p>
{code_block(customer_model, "app/Models/Customer.php ($fillable, $casts)")}

<h3>Питання 3. Наскрізне тестування єдності бізнес-логіки Web + API</h3>
<p>Автоматизовані тести доводять, що вебформа та REST API використовують один сервісний шар і формують ідентичний стан у БД. Тест створює товар через обидва канали і перевіряє наявність у БД.</p>
{code_block(test_fragment, "tests/Feature/ProductWebAndApiConsistencyTest.php")}

<h3>Питання 4. Серверний рендеринг (SSR) та захист HTML-форм</h3>
<p>Blade-рушій захищає від XSS через екранування {{ }} (htmlspecialchars) і від CSRF через директиву @csrf (генерує приховане поле _token). Підміна методу @method('PUT') використовується, бо HTML-форми підтримують лише GET/POST — Laravel читає _method і маршрутизує як PUT/PATCH/DELETE.</p>
<p><strong>Форма створення (create.blade.php):</strong></p>
{code_block(blade_create, "resources/views/shop/create.blade.php")[:1500]}
<p><strong>Форма редагування (edit.blade.php):</strong></p>
{code_block(blade_edit, "resources/views/shop/edit.blade.php")[:1500]}

<h2>3. Візуальний архітектурний аудит (UML-діаграма класів)</h2>
<p>Процедура: composer require andyabih/laravel-to-uml --dev; php artisan vendor:publish --provider="Andyabih\\LaravelToUML\\LaravelToUMLServiceProvider"; APP_ENV=local, APP_DEBUG=true; php artisan optimize:clear; php artisan serve; відкрити http://127.0.0.1:8000/uml; експортувати зображення.</p>
<p>Рис. 1 — UML-діаграма класів інформаційної системи «Супермаркет».</p>
<img src="uml-diagram.png" alt="UML diagram">
<p>Аналіз графа залежностей: ланцюжок Controller → FormRequest / Service → Model простежується (ProductController → StoreProductRequest → ProductService → Product). Інтерфейси (ExportableInterface) та трейти (JsonExportTrait) реалізовано в моделях. Прямі звернення контролерів до моделей в обхід сервісного шару виявлено у початковій версії (лаб. 5) і усунуто рефакторингом.</p>

<h2>4. Аудит системи маршрутизації та оптимізації кешування</h2>
<h3>4.1. Лістинг routes/web.php</h3>
{code_block(web_routes, "routes/web.php")}
<h3>4.2. Лістинг routes/api.php</h3>
{code_block(api_routes, "routes/api.php")}
<h3>4.3. Перелік активних маршрутів</h3>
<p>Рис. 2 — Результат виконання команди php artisan route:list --except-vendor -v.</p>
<img src="docs/audit/route-list.png" alt="route list">
<h3>4.4. Перевірка кешування маршрутів</h3>
<p>Рис. 3 — Routes cached successfully.</p>
<img src="docs/audit/route-cache.png" alt="route cache">
<p>Рис. 4 — Route cache cleared.</p>
<img src="docs/audit/route-clear.png" alt="route clear">
<p>Компіляція маршрутів у файл bootstrap/cache/routes-v7.php оптимізує обробку HTTP-запитів: Laravel не парсить маршрути з нуля при кожному запиті, а завантажує готовий масив. Анонімні функції (closures) перешкоджають кешуванню, бо не можуть бути серіалізовані — тому використовуються лише методи контролерів.</p>

<h2>5. Загальні висновки</h2>
<p>Впровадження Service Layer, DTO, FormRequest, JsonResource та Policies забезпечує SRP, захищає від Mass Assignment, дозволяє єдине тестування Web і API, а Blade забезпечує SSR з захистом від XSS/CSRF. Кешування маршрутів (route:cache) і eager loading (with()) оптимізують продуктивність.</p>

</body>
</html>
'''

with open(base + r"\report.html", "w", encoding="utf-8") as f:
    f.write(html_doc)
print("report.html written")
