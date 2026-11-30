from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

base = r"D:\PhPLabs\colloquium"
doc = Document()

def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()

def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    return h
    h = doc.add_heading(text, level=level)
    return h

def add_para(text):
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p

def add_code(text, title=None):
    if title:
        p = doc.add_paragraph(title)
        p.runs[0].bold = True
    for line in text.splitlines():
        p = doc.add_paragraph(line)
        r = p.runs[0] if p.runs else p.add_run(line)
        r.font.name = "Consolas"
        r.font.size = Pt(9)
        p.paragraph_format.space_after = Pt(0)

def add_image(path, caption):
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(6))
        p = doc.add_paragraph(caption)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].italic = True

# Title
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("КОЛОКВІУМ")
r.bold = True; r.font.size = Pt(16)
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.add_run("Архітектурний аудит та оптимізація вебзастосунку на базі PHP/Laravel").bold = True
sub2 = doc.add_paragraph()
sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub2.add_run("Варіант №6")
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run("Студент: Гавриленко Олексій\nГрупа: (вкажіть групу)\nGitHub: https://github.com/Al-Hav-ic/colloquium-arch-audit")

add_heading("1. Мета роботи та характеристика предметної галузі", 1)
add_para("Мета колоквіуму — провести архітектурний аудит вебзастосунку «Система продажу товарів у супермаркеті», оцінити застосування патернів (Service Layer, DTO, FormRequest, JsonResource, Policies) та механізмів оптимізації продуктивності (кешування маршрутів, eager loading).")
add_para("Предметна галузь — супермаркет. Ключові сутності БД: Product, Category, Customer, Order, OrderItem, Discount (6 сутностей). Ролі: гість (перегляд каталогу), покупець (оформлення замовлення), адміністратор (управління товарами). Основні прецеденти: переглянути каталог, переглянути товар, додати товар (партнер), оформити замовлення, застосувати знижку.")

add_heading("2. Відповіді на теоретично-практичні питання (варіант 6)", 1)

add_heading("Питання 1. SRP у трирівневій архітектурі", 2)
add_para("У «тонкому» контролері після рефакторингу залишаються 4 чіткі обов'язки:")
add_para("1. Прийняти HTTP-запит (через FormRequest).")
add_para("2. Делегувати бізнес-логіку сервісному шару (Service).")
add_para("3. Сформувати HTTP-відповідь (через Redirect/JsonResource).")
add_para("4. Повернути статус-код і дані.")
add_para("До рефакторингу (лаб. 5):")
add_code('''public function store(Request $request): RedirectResponse
{
    $validated = $request->validate([...]);
    $validated['user_id'] = auth()->id();
    Product::create($validated);
    return redirect()->route('shop.index')->with('success', '...');
}''', "До: app/Http/Controllers/Web/ProductController.php (store)")
add_para("Після рефакторингу (колоквіум):")
add_code(read(base + r"\app\Http\Controllers\Web\ProductController.php"), "Після: app/Http/Controllers/Web/ProductController.php")

add_heading("Питання 2. Захист від масового призначення та приведення типів", 2)
add_para("Ризик Mass Assignment: передача довільних ключів у Model::create() може записати зайві поля (наприклад, is_admin). Властивість $fillable визначає білий список дозволених полів. Масив $casts перетворює типи при читанні/записі.")
add_para("Модель Product:")
add_code(read(base + r"\app\Models\Product.php"), "app/Models/Product.php")
add_para("Модель Customer:")
add_code(read(base + r"\app\Models\Customer.php"), "app/Models/Customer.php")

add_heading("Питання 3. Наскрізне тестування єдності бізнес-логіки Web + API", 2)
add_para("Автоматизовані тести доводять, що вебформа та REST API використовують один сервісний шар і формують ідентичний стан у БД.")
add_code(read(base + r"\tests\Feature\ProductWebAndApiConsistencyTest.php"), "tests/Feature/ProductWebAndApiConsistencyTest.php")

add_heading("Питання 4. SSR та захист HTML-форм", 2)
add_para("Blade захищає від XSS через екранування {{ }} (htmlspecialchars) і від CSRF через @csrf (приховане поле _token). Підміна методу @method('PUT') використовується, бо HTML-форми підтримують лише GET/POST — Laravel читає _method і маршрутизує як PUT/PATCH/DELETE.")
add_para("Форма створення:")
add_code(read(base + r"\resources\views\shop\create.blade.php")[:2000], "resources/views/shop/create.blade.php")
add_para("Форма редагування:")
add_code(read(base + r"\resources\views\shop\edit.blade.php")[:2000], "resources/views/shop/edit.blade.php")

add_heading("3. Візуальний архітектурний аудит (UML-діаграма класів)", 1)
add_para("Процедура генерації: composer require andyabih/laravel-to-uml --dev; php artisan vendor:publish --provider=\"Andyabih\\LaravelToUML\\LaravelToUMLServiceProvider\"; APP_ENV=local, APP_DEBUG=true; php artisan optimize:clear; php artisan serve; відкрити http://127.0.0.1:8000/uml; експортувати зображення.")
add_image(base + r"\uml-diagram.png", "Рис. 1 — UML-діаграма класів інформаційної системи «Супермаркет»")
add_para("Аналіз графа залежностей: ланцюжок Controller → FormRequest / Service → Model простежується (ProductController → StoreProductRequest → ProductService → Product). Інтерфейси (ExportableInterface) та трейти (JsonExportTrait) реалізовано в моделях. Прямі звернення контролерів до моделей в обхід сервісного шару виявлено у початковій версії і усунуто рефакторингом.")

add_heading("4. Аудит системи маршрутизації та оптимізації кешування", 1)
add_heading("4.1. Лістинг routes/web.php", 2)
add_code(read(base + r"\routes\web.php"), "routes/web.php")
add_heading("4.2. Лістинг routes/api.php", 2)
add_code(read(base + r"\routes\api.php"), "routes/api.php")
add_heading("4.3. Перелік активних маршрутів", 2)
add_image(base + r"\docs\audit\route-list.png", "Рис. 2 — Результат виконання команди php artisan route:list --except-vendor -v")
add_heading("4.4. Перевірка кешування маршрутів", 2)
add_image(base + r"\docs\audit\route-cache.png", "Рис. 3 — Routes cached successfully.")
add_image(base + r"\docs\audit\route-clear.png", "Рис. 4 — Route cache cleared.")
add_para("Компіляція маршрутів у файл bootstrap/cache/routes-v7.php оптимізує обробку HTTP-запитів: Laravel не парсить маршрути з нуля при кожному запиті, а завантажує готовий масив. Анонімні функції (closures) перешкоджають кешуванню, бо не можуть бути серіалізовані — тому використовуються лише методи контролерів.")

add_heading("5. Загальні висновки", 1)
add_para("Впровадження Service Layer, DTO, FormRequest, JsonResource та Policies забезпечує SRP, захищає від Mass Assignment, дозволяє єдине тестування Web і API, а Blade забезпечує SSR з захистом від XSS/CSRF. Кешування маршрутів (route:cache) і eager loading (with()) оптимізують продуктивність.")

doc.save(base + r"\report.docx")
print("report.docx saved")
