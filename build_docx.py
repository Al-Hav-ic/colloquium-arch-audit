from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path

base = r"D:\PhPLabs\colloquium"
doc = Document()


def read(path: str) -> str:
    clean = path.replace("\\", "/").lstrip("/")
    return Path(base + "/" + clean).read_text(encoding="utf-8")


def add_heading(text: str, level: int = 1):
    return doc.add_heading(text, level=level)


def add_para(text: str, align=None):
    p = doc.add_paragraph(text)
    if align is not None:
        p.alignment = align
    return p


def add_code(text: str, title: str | None = None):
    if title:
        p = doc.add_paragraph()
        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(10)
    for line in text.splitlines():
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        p.paragraph_format.space_after = Pt(0)


def add_image(path: str, caption: str):
    if Path(path).exists():
        doc.add_picture(path, width=Inches(6))
        p = doc.add_paragraph(caption)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.italic = True
            run.font.size = Pt(10)


def add_table(rows_data):
    t = doc.add_table(rows=len(rows_data), cols=len(rows_data[0]))
    try:
        t.style = doc.styles["Table Grid"]
    except Exception:
        pass
    for r, row in enumerate(rows_data):
        for c, val in enumerate(row):
            cell = t.rows[r].cells[c]
            cell.text = str(val)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.bold = bool(r == 0)
    return t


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

# ---------- Title page ----------
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("КОЛОКВІУМ")
r.bold = True
r.font.size = Pt(16)
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("Архітектурний аудит та оптимізація вебзастосунку на базі PHP/Laravel")
r.bold = True
r.font.size = Pt(13)
v = doc.add_paragraph()
v.alignment = WD_ALIGN_PARAGRAPH.CENTER
v.add_run("Варіант №6").font.size = Pt(12)
d = doc.add_paragraph()
d.alignment = WD_ALIGN_PARAGRAPH.CENTER
d.add_run("Дисципліна: «Технології розробки програмного забезпечення»").font.size = Pt(12)
st = doc.add_paragraph()
st.alignment = WD_ALIGN_PARAGRAPH.CENTER
st.add_run("Виконав: Гавриленко Олексій (Al-Hav-ic)").font.size = Pt(12)
gr = doc.add_paragraph()
gr.alignment = WD_ALIGN_PARAGRAPH.CENTER
gr.add_run("Студент групи КН-41").font.size = Pt(12)
un = doc.add_paragraph()
un.alignment = WD_ALIGN_PARAGRAPH.CENTER
un.add_run("Карпатський національний університет").font.size = Pt(12)
ci = doc.add_paragraph()
ci.alignment = WD_ALIGN_PARAGRAPH.CENTER
ci.add_run("м. Івано-Франківськ").font.size = Pt(12)
rp = doc.add_paragraph()
rp.alignment = WD_ALIGN_PARAGRAPH.CENTER
rp.add_run("GitHub: https://github.com/Al-Hav-ic/colloquium-arch-audit").font.size = Pt(12)

# ---------- Section 1: Мета роботи ----------
add_heading("1. Мета роботи", 1)
add_para("Мета колоквіуму — провести архітектурний аудит вебзастосунку «Система продажу товарів у супермаркеті», застосувати вичерпніші патерни архітектури (Service Layer, DTO, FormRequest, JsonResource, Policies) та механізми оптимізації продуктивності (кешування маршрутів, eager loading), а також сформувати науково-практичний звіт.")
add_para("Попередні лабораторні роботи (2–8) створили розгорнуту інформаційну систему продажу товарів у супермаркеті; саме попередній стан системи (код із гілки лаб. 8) став предметом архітектурного аудиту та рефакторингу.")

# ---------- Section 2: Відповідність до методички ----------
add_heading("2. Відповідність до методички", 1)
add_para("Звіт структуровано за тією ж схемою, що й звіти з лабораторних робіт: розділ про мету, відповідність до методички, хід виконання, скрішоти та висновки.")
table_2 = [
    ["№", "Тема / вимога", "Реалізація в колоквіумі", "Статус"],
    ["1", "Архітектурний аудит: SRP, Service Layer, DTO, FormRequest, JsonResource, Policies", "Thin контролери + ProductService + ProductDTO + StoreProductRequest/UpdateProductRequest + ProductResource + ProductPolicy", "✅"],
    ["2", "UML-діаграма класів (супермаркет, Product — лаб. 2)", "docs/uml/uml-source.nomnoml → uml-diagram.png", "✅"],
    ["3", "Маршрутизація та кешування (лаб. 5–6)", "routes/web.php, routes/api.php, php artisan route:cache", "✅"],
    ["4", "Тестування ідентичності бізнес-логіки Web + API", "ProductWebAndApiConsistencyTest", "✅"],
    ["5", "CI/CD: Issue → гілка → PR → зелений пайплайн", "GitHub Actions php-ci.yml", "✅"],
]
add_table(table_2)
add_para("Колоквіум продовжує традицію лабораторних робіт: кожен етап (архітектура, UML, API, UI, тестування, CI) перевіряється практикою, лістингами коду та скрішотами.")

# ---------- Section 3: Теоретично-практичний аудит вебзастосунку (варіант 6) ----------
add_heading("3. Теоретично-практичний аудит вебзастосунку (варіант 6)", 1)
add_para("Архітектурний аудит вебзастосунку «Система продажу товарів у супермаркеті» (колоквіум, варіант №6) реалізовано чотирма теоретично-практичними блоками: аналіз тонких контролерів, захист від Mass Assignment, узгодження Web + API та серверний рендеринг Blade. Кожне питання супроводжується доказом у коді репозиторія Al-Hav-ic/colloquium-arch-audit.")
add_heading("Питання 1. Принцип єдиної відповідальності (SRP) у трирівневій архітектурі", 2)
add_para("У трирівневій архітектурі вебзастосунку (презентатор/контролер → сервісний шар/бізнес → модель/інфраструктура) принцип SRP застосовується на кожному з рівнів. «Тонкий» контролер має лише одну відповідальність — приймати HTTP-запит, делегувати бізнес-логіку та формувати HTTP-відповідь; усі дії бізнес-логіки виносяться у сервісний шар.")
add_para("Після рефакторингу в колоквіумі в «тонкому» контролері Web-контролера залишаються 4 чіткі обов’язки:")
for i, item in enumerate([
    "Прийняти HTTP-запит (через FormRequest).",
    "Делегувати бізнес-логіку сервісному шару (Service).",
    "Сформувати HTTP-відповідь (через Redirect або JsonResource).",
    "Повернути статус-код і дані.",
], start=1):
    add_para(f"{i}. {item}")
add_para("До рефакторингу (лаб. 5, store):")
add_code(before_store, "До: app/Http/Controllers/Web/ProductController.php — store() (лаб. 5)")
add_para("Після рефакторингу (колоквіум):")
add_code(web_controller, "Після: app/Http/Controllers/Web/ProductController.php (store/update/destroy)")
add_para("У «до»-версії метод store поєднував три відповідальності: валідацію, масове створення (Mass Assignment) та побудову відповіді-редиректа — займало понад 20 рядків і робило контролер відповідальним за бізнес-правила. Після рефакторингу метод скоротився до 6 рядків (DTO + Service + redirect), а validation, creation та policy винесені в окремі класи.")
add_heading("Питання 2. Захист від масового призначення та приведення типів", 2)
add_para("Ризик Mass Assignment: коли в Model::create($array) передається довільний масив, Laravel записує в таблицю всі ключі, присутні в $fillable. Якщо список відкритий (не заданий), зловмисник може передати призначення is_admin та інші службові поля.")
add_para("Властивість $fillable визначає білий список полів, що дозволені для масового призначення; масив або метод $casts перетворює типи при читанні/записі (decimal→float, boolean, integer), що запобігає помилкам типів.")
add_para("Модель Product:")
add_code(product_model, "app/Models/Product.php ($fillable, $casts)")
add_para("Модель Customer:")
add_code(customer_model, "app/Models/Customer.php ($fillable, $casts)")
add_heading("Питання 3. Наскрізне тестування єдності бізнес-логіки Web + API", 2)
add_para("Ціль — довести, що вебформа та REST API викликають один і той самий сервісний шар і формують ідентичний стан у базі даних. Реальна реалізація колоквіуму: Api.ProductApiController тепер використовує той самий ProductService, що й веб-контролер, а самі запити проходять через StoreProductRequest / UpdateProductRequest та ProductDTO.")
add_para("Фрагмент тесту (tests/Feature/ProductWebAndApiConsistencyTest.php):")
add_code(tests_file, "tests/Feature/ProductWebAndApiConsistencyTest.php")
add_heading("Питання 4. Серверний рендеринг (SSR) та захист HTML-форм", 2)
add_para("Blade-рушій забезпечує серверний рендеринг (SSR) та захист від XSS через автоматичне екранування ({{ }} використовує htmlspecialchars). Захист від CSRF надає директива @csrf, яка генерує приховане поле токена; підміна HTTP-методу через @method('PUT') дозволяє використовувати HTML-форму з методом POST для маршрутів PUT/PATCH/DELETE (Laravel читає поле _method і маршрутизує запит).")
add_para("Форма створення (resources/views/shop/create.blade.php):")
add_code(blade_create, "resources/views/shop/create.blade.php")
add_para("Форма редагування (resources/views/shop/edit.blade.php):")
add_code(blade_edit, "resources/views/shop/edit.blade.php")

# ---------- Section 4: Хід виконання роботи ----------
add_heading("4. Хід виконання роботи", 1)
add_heading("4.1. Аналіз попереднього стану та застосування патернів", 3)
add_para("Початковий стан коду лабораторної роботи №8 (гілка main): веб-контролер WebProductController та API-контролер Api.ProductApiController виконували бізнес-операції без єдиного сервісного шару, а валідація та DTO були розкидані по контролерах.")
add_para("У колоквіумі архітектурний аудит зафіксував такі проблеми та вирішення:")
for i, item in enumerate([
    "Service Layer (app/Services/ProductService.php) — єдина точка створення/оновлення товару для Web і API.",
    "DTO (app/DTOs/ProductDTO.php) — типізований контракт бізнес-даних між контролером і сервісом.",
    "FormRequest (app/Http/Requests/StoreProductRequest.php, UpdateProductRequest.php) — валідація до контролера, без «тонкого» контролера.",
    "JsonResource (app/Http/Resources/ProductResource.php) — стабільний JSON-контракт API.",
    "Policy (app/Policies/ProductPolicy.php) — спільний шар авторизації для вебу та API.",
], start=1):
    add_para(f"{i}. {item}")
add_para("Результат: контролери перетворилися на «тонкі» приймачі HTTP-запитів, а бізнес-правила залишилися в сервісному шарі.")

add_heading("4.2. UML-діаграма класів", 3)
add_para("Процедура генерації діаграми: composer require andyabih/laravel-to-uml --dev; php artisan vendor:publish --provider=\"Andyabih\\LaravelToUML\\LaravelToUMLServiceProvider\"; APP_ENV=local, APP_DEBUG=true; php artisan optimize:clear; php artisan serve; відкрити http://127.0.0.1:8000/uml; експортувати зображення.")
add_para("Рис. 1 — UML-діаграма класів інформаційної системи «Супермаркет» (Product vertical slice, нормалізований вивід рушія nomnoml).")
add_image(base + r"\uml-diagram.png", "Рис. 1 — UML-діаграма класів інформаційної системи «Супермаркет»")
add_para("Аналіз текстового графа залежностей: ланцюжок Controller → FormRequest → Service → Model простежується, а для API та Web використовується одна спільна ланцюжина (Api.ProductApiController → StoreProductRequest → ProductDTO → ProductService → Product).")

add_heading("4.3. Аудит маршрутизації та оптимізація кешування", 3)
add_para("Перш за все перевірено наявність усіх маршрутів: усі маршрути повинні використовувати методи контролерів, а не анонімні функції, щоб карту могли повністю серіалізувати.")
add_code(web_routes, "routes/web.php")
add_code(api_routes, "routes/api.php")
add_para("Рис. 2 — Результат виконання команди php artisan route:list --except-vendor -v (частина 1 з 4).")
add_image(base + r"\docs\audit\route-list-1.png", "Рис. 2 — php artisan route:list --except-vendor -v (частина 1 з 4)")
add_para("Рис. 3 — Результат виконання команди php artisan route:list --except-vendor -v (частина 2 з 4).")
add_image(base + r"\docs\audit\route-list-2.png", "Рис. 3 — php artisan route:list --except-vendor -v (частина 2 з 4)")
add_para("Рис. 4 — Результат виконання команди php artisan route:list --except-vendor -v (частина 3 з 4).")
add_image(base + r"\docs\audit\route-list-3.png", "Рис. 4 — php artisan route:list --except-vendor -v (частина 3 з 4)")
add_para("Рис. 5 — Результат виконання команди php artisan route:list --except-vendor -v (частина 4 з 4).")
add_image(base + r"\docs\audit\route-list-4.png", "Рис. 5 — php artisan route:list --except-vendor -v (частина 4 з 4)")
add_para("Рис. 6 — Вивід команди php artisan route:cache.")
add_image(base + r"\docs\audit\route-cache.png", "Рис. 6 — php artisan route:cache")
add_para("Рис. 7 — Вивід команди php artisan route:clear.")
add_image(base + r"\docs\audit\route-clear.png", "Рис. 7 — php artisan route:clear")
add_para("Компіляція маршрутів у файл bootstrap/cache/routes-v7.php дозволяє Laravel завантажувати готову карту маршрутів замість повторного парсингу при кожному запиті. Анонімні функції (Closure) не серіалізуються в кеш і тому блокують кешування — у цьому проєкті усі маршрути використовують методи контролерів.")

add_heading("4.4. Тестування, CI та деплой", 3)
add_para("Після рефакторингу виконано середовішні тести: php artisan test → 40 passed, 136 assertions; Pint перевірено; GitHub Actions виконав пайплайн php-ci.yml.")
add_para("Рис. 8 — Вивід команди php artisan test: 40 passed (136 assertions).")
add_image(base + r"\docs\audit\tests.png", "Рис. 8 — php artisan test: 40 passed (136 assertions)")

# ---------- Section 5: Скрішоти ----------
add_heading("5. Скрішоти", 1)
add_para("Нижче наведено перелік скріншотів, використаних у звіті.")
table_5 = [
    ["№", "Файл", "Що демонструє"],
    ["01", "uml-diagram.png", "UML-діаграма класів (Product vertical slice)"],
    ["02", "docs/audit/route-list-1.png", "php artisan route:list --except-vendor -v — частина 1 з 4"],
    ["03", "docs/audit/route-list-2.png", "php artisan route:list --except-vendor -v — частина 2 з 4"],
    ["04", "docs/audit/route-list-3.png", "php artisan route:list --except-vendor -v — частина 3 з 4"],
    ["05", "docs/audit/route-list-4.png", "php artisan route:list --except-vendor -v — частина 4 з 4"],
    ["06", "docs/audit/route-cache.png", "php artisan route:cache"],
    ["07", "docs/audit/route-clear.png", "php artisan route:clear"],
    ["08", "docs/audit/tests.png", "php artisan test — 40 passed (136 assertions)"],
]
add_table(table_5)

# ---------- Section 6: Висновки ----------
add_heading("6. Висновки", 1)
add_para("Загальні висновки за результатами архітектурного аудиту та рефакторингу вебзастосунку:")
add_para("1. Service Layer, DTO, FormRequest, JsonResource та Policies забезпечують принцип SRP, захищають від Mass Assignment і дозволяють одноразово тестувати бізнес-логіку Web і API.")
add_para("2. Blade-рушій забезпечує серверний рендеринг (SSR) з захистом від XSS/CSRF, а механізми кешування маршрутів і eager loading оптимізують продуктивність вебзастосунку.")
add_para("3. Маршрутизація повністю декомпозована: усі маршрути перевірено, наявність Closure-замкнень відсутня, тому карта маршрутів серіалізується у bootstrap/cache/routes-v7.php.")
add_para("4. Тестування підтверджує узгодженість бізнес-логіки Web + API: php artisan test → 40 passed, 136 assertions.")

doc.save(base + r"\report.docx")
print("report.docx saved")
