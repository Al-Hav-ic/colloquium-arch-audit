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
    if Path(base + path).exists():
        doc.add_picture(base + path, width=Inches(6))
        p = doc.add_paragraph(caption)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.italic = True
            run.font.size = Pt(10)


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

# ---------- Section 1 ----------
add_heading("1. Титульна сторінка", 1)

add_heading("2. Мета роботи та характеристика предметної галузі", 1)
add_para("Мета колоквіуму — провести архітектурний аудит вебзастосунку «Система продажу товарів у супермаркеті», застосувати вичерпніші патерни архітектури (Service Layer, DTO, FormRequest, JsonResource, Policies) та механізми оптимізації продуктивності (кешування маршрутів, eager loading), а також сформувати науково-практичний звіт.")
add_para("Предметна галузь — інформаційна система продажу товарів у супермаркеті на стеку PHP 8.2 / Laravel 12 / Blade / Eloquent / SQLite. Ключові сутності бази даних: User, Customer, Product, Category, Order, OrderItem (допоміжно — Discount, Payment, Cart, CartItem, Review).")
add_para("Ролі користувачів: гість (перегляд каталогу та товарів), покупець (оформлення замовлення), адміністратор (управління товарами та довідниками), модератор (одобрення відгуків).")

# ---------- Section 2 ----------
add_heading("3. Відповіді на теоретично-практичні питання (варіант 6)", 1)

add_heading("Питання 1. Принцип єдиної відповідальності (SRP) у трирівневій архітектурі", 2)
add_para("У трирівневій архітектурі вебзастосунку (презентатор/контролер → сервісний шар/бізнес → модель/інфраструктура) принцип SRP застосовується на кожному з рівнів. «Тонкий» контролер має лише одну відповідальність — приймати HTTP-запит, делегувати бізнес-логіку та формувати HTTP-відповідь; усі дії бізнес-логіки виносяться у сервісний шар.")
add_para("Після рефакторингу в колоквіумі в «тонкому» контролері Web-контролера залишаються 4 чіткі обов'язки:")
for i, item in enumerate([
    "Прийняти HTTP-запит (через FormRequest).",
    "Делегувати бізнес-логіку сервісному шару (Service).",
    "Сформувати HTTP-відповідь (через Redirect або JsonResource).",
    "Повернути статус-код і дані.",
], start=1):
    add_para(f"{i}. {item}", align=WD_ALIGN_PARAGRAPH.JUSTIFY)
add_para("До рефакторингу (лаб. 5, store):")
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
add_code(before_store, "До: app/Http/Controllers/Web/ProductController.php — store() (лаб. 5)")
add_para("Після рефакторингу (колоквіум):")
add_code(read(r"\app\Http\Controllers\Web\ProductController.php"), "Після: app/Http/Controllers/Web/ProductController.php (store/update/destroy)")

add_heading("Питання 2. Захист від масового призначення та приведення типів", 2)
add_para("Ризик Mass Assignment: коли в Model::create($array) передається довільний масив, Laravel записує в таблицю всі ключі, присутні в $fillable. Якщо список відкритий (не заданий), зловмисник може передати призначення is_admin та інші службові поля.")
add_para("Властивість $fillable визначає білий список полів, що дозволені для масового призначення; масив або метод $casts перетворює типи при читанні/записі (decimal→float, boolean, integer), що запобігає помилкам типів.")
add_para("Модель Product:")
add_code(read(r"\app\Models\Product.php"), "app/Models/Product.php ($fillable, $casts)")
add_para("Модель Customer:")
add_code(read(r"\app\Models\Customer.php"), "app/Models/Customer.php ($fillable, $casts)")

add_heading("Питання 3. Наскрізне тестування єдності бізнес-логіки Web + API", 2)
add_para("Ціль — довести, що вебформа та REST API викликають один і той самий сервісний шар і формують ідентичний стан у базі даних. Реальна реалізація колоквіуму: Api.ProductApiController тепер використовує той самий ProductService, що й веб-контролер, а самі запити проходять через StoreProductRequest / UpdateProductRequest та ProductDTO.")
add_para("Фрагмент тесту (tests/Feature/ProductWebAndApiConsistencyTest.php):")
add_code(read(r"\tests\Feature\ProductWebAndApiConsistencyTest.php"), "tests/Feature/ProductWebAndApiConsistencyTest.php")

add_heading("Питання 4. Серверний рендеринг (SSR) та захист HTML-форм", 2)
add_para("Blade-рушій забезпечує серверний рендеринг (SSR) та захист від XSS через автоматичне екранування ({{ }} використовує htmlspecialchars). Захист від CSRF надає директива @csrf, яка генерує приховане поле токена; підміна HTTP-методу через @method('PUT') дозволяє використовувати HTML-форму з методом POST для маршрутів PUT/PATCH/DELETE (Laravel читає поле _method і маршрутизує запит).")
add_para("Форма створення (resources/views/shop/create.blade.php):")
add_code(read(r"\resources\views\shop/create.blade.php"), "resources/views/shop/create.blade.php")
add_para("Форма редагування (resources/views/shop/edit.blade.php):")
add_code(read(r"\resources\views\shop/edit.blade.php"), "resources/views/shop/edit.blade.php")

# ---------- Section 3 ----------
add_heading("4. Візуальний архітектурний аудит (UML-діаграма класів)", 1)
add_para("Процедура генерації діаграми: composer require andyabih/laravel-to-uml --dev; php artisan vendor:publish --provider=\"Andyabih\\LaravelToUML\\LaravelToUMLServiceProvider\"; APP_ENV=local, APP_DEBUG=true; php artisan optimize:clear; php artisan serve; відкрити http://127.0.0.1:8000/uml; експортувати зображення.")
add_para("Рис. 1 — UML-діаграма класів інформаційної системи «Супермаркет» (Product vertical slice, нормалізований вивід рушія nomnoml).")
add_image(base + r"\uml-diagram.png", "Рис. 1 — UML-діаграма класів інформаційної системи «Супермаркет»")
add_para("Аналіз текстового графа залежностей: ланцюжок Controller → FormRequest → Service → Model простежується, а для API та Web використовується одна спільна ланцюжина (Api.ProductApiController → StoreProductRequest → ProductDTO → ProductService → Product).")

# ---------- Section 4 ----------
add_heading("5. Аудит системи маршрутизації та оптимізації кешування", 1)
add_heading("4.1. Лістинг routes/web.php", 2)
add_code(read(r"\routes\web.php"), "routes/web.php")
add_heading("4.2. Лістинг routes/api.php", 2)
add_code(read(r"\routes\api.php"), "routes/api.php")
add_heading("4.3. Перелік активних маршрутів", 2)
add_image(base + r"\docs\audit\route-list-1.png", "Рис. 2 — php artisan route:list --except-vendor -v (частина 1 з 4)")
add_image(base + r"\docs\audit\route-list-2.png", "Рис. 3 — php artisan route:list --except-vendor -v (частина 2 з 4)")
add_image(base + r"\docs\audit\route-list-3.png", "Рис. 4 — php artisan route:list --except-vendor -v (частина 3 з 4)")
add_image(base + r"\docs\audit\route-list-4.png", "Рис. 5 — php artisan route:list --except-vendor -v (частина 4 з 4)")
add_heading("4.4. Перевірка кешування маршрутів", 2)
add_image(base + r"\docs\audit\route-cache.png", "Рис. 6 — php artisan route:cache")
add_image(base + r"\docs\audit\route-clear.png", "Рис. 7 — php artisan route:clear")
add_para("Компіляція маршрутів у файл bootstrap/cache/routes-v7.php дозволяє Laravel завантажувати готову карту маршрутів замість повторного парсингу при кожному запиті. Анонімні функції (Closure) не серіалізуються в кеш і тому блокують кешування — у цьому проєкті усі маршрути використовують методи контролерів.")

# ---------- Section 5 ----------
add_heading("6. Загальні висновки", 1)
add_para("Впровадження Service Layer, DTO, FormRequest, JsonResource та Policies забезпечує принцип SRP, захищає від Mass Assignment, дозволяє одноразово тестувати бізнес-логіку Web і API та одночасно керувати доступом. Blade-рушій забезпечує SSR з захистом від XSS/CSRF, а механізми кешування маршрутів і eager loading оптимізують продуктивність вебзастосунку.")

doc.save(base + r"\report.docx")
print("report.docx saved")
