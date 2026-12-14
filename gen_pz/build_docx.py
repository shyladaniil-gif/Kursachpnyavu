# -*- coding: utf-8 -*-
"""Сборка «Пояснительной записки» под реальный код Таксопарка (kursach/)."""
import copy, os, shutil
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = '/home/user/Kursachpnyavu'
SRC = os.path.join(ROOT, 'google_drive', 'Пояснительная записка.docx')
IMG = os.path.join(ROOT, 'google_drive', 'img_pz')

doc = Document(SRC)
body = doc.element.body

pel = [el for el in body if el.tag == qn('w:p')]
tel = [el for el in body if el.tag == qn('w:tbl')]

from docx.text.paragraph import Paragraph
from docx.table import Table

def EP(i):
    return pel[i]

def P(el):
    return Paragraph(el, doc)

def T(el):
    return Table(el, doc)

def set_text(p_el, text):
    para = P(p_el)
    rpr = None
    for r in para.runs:
        e = r._r.find(qn('w:rPr'))
        if e is not None:
            rpr = copy.deepcopy(e)
            break
    for r in list(para.runs):
        r._r.getparent().remove(r._r)
    run = para.add_run(text)
    if rpr is not None:
        run._r.insert(0, rpr)

def rep(p_el, old, new):
    para = P(p_el)
    t = para.text
    if old not in t:
        raise SystemExit('REP NOT FOUND: ' + old)
    set_text(p_el, t.replace(old, new))

def add_para_after(ref_p_el, tpl_p_el, text):
    new_p = copy.deepcopy(tpl_p_el)
    set_text(new_p, text)
    ref_p_el.addnext(new_p)
    return new_p

def new_para_like(tpl_p_el, text):
    new_p = copy.deepcopy(tpl_p_el)
    set_text(new_p, text)
    body.insert(len(body) - 1, new_p)
    return new_p

def add_picture_before(tpl_p_el, img_path, width_cm, before_el):
    from PIL import Image
    im = Image.open(img_path)
    w, h = im.size
    scale = min(width_cm / w, 13.0 / h)
    new_p = copy.deepcopy(tpl_p_el)
    set_text(new_p, '')
    para = P(new_p)
    run = para.add_run()
    run.add_picture(img_path, width=Cm(w * scale))
    pPr = P(new_p)._p.get_or_add_pPr()
    for old in pPr.findall(qn('w:jc')):
        pPr.remove(old)
    jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center')
    pPr.append(jc)
    before_el.addprevious(new_p)
    return new_p

# ============ 1. Глобальные замены названия темы ============
for el in pel:
    t = P(el).text
    nt = (t.replace('Учёт автомобилей в автопарке', 'Учёт автомобилей в таксопарке')
           .replace('учёта автомобилей в автопарке', 'учёта автомобилей в таксопарке'))
    if nt != t:
        set_text(el, nt)

# ============ 2. Раздел 1.3: убрать отдельную сущность водителей/маршрутов ============
rep(EP(57), 'о транспортных средствах, водителях и выполненных поездках',
             'об автомобилях таксопарка, закреплённых за ними водителях и выполненных поездках')
rep(EP(58), 'об автомобилях, водителях, маршрутах и поездках',
             'об автомобилях, закреплённых за ними водителях и поездках')
rep(EP(58), 'а поездка связана с конкретным автомобилем и маршрутом',
             'а поездка связана с конкретным автомобилем')
set_text(EP(60), '– добавление и просмотр информации о поездках;')
set_text(EP(61), '– отмена последних действий (добавления, редактирования, удаления);')
rep(EP(66), 'по марке, состоянию, водителю или другим', 'по марке, статусу, пробегу или другим')
rep(EP(72), 'между автомобилями, водителями, маршрутами и поездками', 'между автомобилями и поездками')

# ============ 3. Раздел 2.1 ============
set_text(EP(76),
 'Входные данные вводятся пользователем при работе с меню и восстанавливаются из файлов при запуске программы. '
 'Для сохранения сведений об автомобилях используются двоичные файлы taxi.dat и taxi.idx, для журнала поездок – '
 'файл trips.dat. Текстовые файлы taxi.txt и trips.txt предназначены для просмотра и резервного копирования. '
 'Файлы связаны уникальным государственным номером автомобиля, поэтому не требуется дублировать полную '
 'информацию об автомобиле в записях о поездках.')
set_text(EP(77),
 'Каждая строка текстового файла представляет одну запись. Поля разделяются вертикальной чертой (|). '
 'Все файлы сохраняются в кодировке UTF-8. Даты имеют формат дд.мм.гггг, числовые значения пробега и расхода '
 'топлива – вещественный формат. В таблице 1 содержится состав файлов информационной системы.')
set_text(EP(79), 'Таблица 1 – Файлы данных программы')
set_text(EP(81),
 'Данные о закреплённом водителе хранятся в составе записи об автомобиле: ФИО, номер водительского '
 'удостоверения и стаж. В таблице 2 приведены основные поля записи об автомобиле.')
set_text(EP(83), 'Таблица 2 – Поля записи об автомобиле (основные)')
set_text(EP(85),
 'Поле status принимает значения: в парке (parked), на линии (on trip) или в ремонте (in repair). '
 'Поле extra зависит от типа автомобиля: объём багажника, число мест или ёмкость батареи. '
 'В таблице 3 приведены дополнительные поля записи об автомобиле.')
set_text(EP(87), 'Таблица 3 – Поля записи об автомобиле (дополнительные)')
set_text(EP(89),
 'В журнале поездок учитываются совершённые рейсы. В таблице 4 содержится структура записи о поездке.')
set_text(EP(91), 'Таблица 4 – Поля записи о поездке')
set_text(EP(93),
 'Связи между файлами организованы через государственный номер автомобиля: файл taxi.idx ссылается на записи '
 'файла taxi.dat, журнал trips.dat ссылается на автомобили по государственному номеру. Для поиска по VIN-коду '
 'используется вторичный индекс. Перед сохранением выполняется проверка отсутствия дублирования уникальных '
 'государственных номеров.')
set_text(EP(96), 'Таблица 5 – Выходные данные программы')

# ---- содержание таблиц ----
def set_cell(tbl, r, c, text):
    cell = tbl.rows[r].cells[c]
    para = cell.paragraphs[0]
    if para.runs:
        for rr in list(para.runs[1:]):
            rr._r.getparent().remove(rr._r)
        para.runs[0].text = text
    else:
        para.add_run(text)

def fill(tbl, data):
    while len(tbl.rows) < len(data):
        tbl._tbl.append(copy.deepcopy(tbl.rows[-1]._tr))
    while len(tbl.rows) > len(data):
        tr = tbl.rows[-1]._tr
        tr.getparent().remove(tr)
    for r, row in enumerate(data):
        for c, v in enumerate(row):
            set_cell(tbl, r, c, v)

fill(T(tel[0]), [
 ['Файл', 'Назначение', 'Основная связь'],
 ['taxi.dat', 'Хранение записей об автомобилях таксопарка', 'Ключ – государственный номер автомобиля'],
 ['taxi.idx', 'Индексный файл для поиска по государственному номеру', 'Ссылка на смещение записи в файле taxi.dat'],
 ['trips.dat', 'Хранение журнала совершённых поездок', 'Ссылка на автомобиль по государственному номеру'],
 ['taxi.txt, trips.txt', 'Текстовые представления данных', 'Дублирование данных для просмотра и резервного копирования'],
])
fill(T(tel[1]), [
 ['Поле', 'Тип данных', 'Назначение'],
 ['stateNumber', 'char[16]', 'Государственный номер автомобиля (уникальный ключ)'],
 ['vin', 'char[24]', 'VIN-код автомобиля'],
 ['brand', 'char[32]', 'Марка автомобиля'],
 ['model', 'char[32]', 'Модель автомобиля'],
 ['color', 'char[24]', 'Цвет кузова'],
 ['year', 'int', 'Год выпуска'],
 ['mileage', 'double', 'Пробег, км'],
])
fill(T(tel[2]), [
 ['Поле', 'Тип данных', 'Назначение'],
 ['fuelType', 'int', 'Тип топлива (бензин, дизель, газ, электричество, гибрид)'],
 ['fuelConsumption', 'double', 'Расход топлива, л/100 км (кВт*ч/100 км для электромобиля)'],
 ['insuranceEnd', 'Date', 'Дата окончания страхового полиса'],
 ['status', 'int', 'Статус: в парке, на линии, в ремонте'],
 ['tariff', 'double', 'Тариф, BYN за километр'],
 ['driverName', 'char[40]', 'ФИО закреплённого водителя'],
 ['driverLicense', 'char[20]', 'Номер водительского удостоверения'],
 ['driverExperience', 'int', 'Стаж вождения, лет'],
 ['extra', 'double', 'Дополнительное поле по типу: объём багажника (л), число мест, ёмкость батареи (кВт*ч)'],
])
fill(T(tel[3]), [
 ['Поле', 'Тип данных', 'Назначение'],
 ['date', 'Date', 'Дата поездки'],
 ['stateNumber', 'char[16]', 'Государственный номер автомобиля'],
 ['driverName', 'char[40]', 'Водитель, выполнивший поездку'],
 ['distance', 'double', 'Расстояние, км'],
])
fill(T(tel[4]), [
 ['Выходные данные', 'Форма представления', 'Содержание'],
 ['Главное меню и отчёты', 'Вывод на экран', 'Список автомобилей, результаты поиска, статистика, журнал поездок'],
 ['taxi.dat, taxi.idx', 'Двоичный файл', 'Записи об автомобилях с прямым доступом по ключу'],
 ['trips.dat', 'Двоичный файл', 'Журнал совершённых поездок'],
 ['taxi.txt, trips.txt', 'Текстовый файл', 'Текстовые представления данных'],
])
print('part 1-2.1 ok')

# ============ 4. Раздел 2.2: диаграмма классов ============
set_text(EP(100), '\t2.2 Разработка диаграммы классов')
set_text(EP(102),
 'Для визуализации объектной модели приложения была создана диаграмма классов (рисунок 1), отображающая классы '
 'Vehicle, Car, TaxiCar, SedanTaxi, MinivanTaxi, ElectricTaxi, CarItem, TaxiPark и FileStore, а также связи '
 'наследования и ассоциации между ними.')
set_text(EP(106), 'Рисунок 1 – Диаграмма классов программы')
add_picture_before(EP(106), os.path.join(IMG, 'diag_classes.png'), 15.5, EP(106))

# ============ 5. Раздел 2.3: реальные классы (18 абзацев) ============
new23 = [
 'Vehicle – базовый абстрактный класс. Хранит общие атрибуты, присущие любому транспортному средству.',
 'Поля (protected): brand (марка), color (цвет), year (год выпуска), mileage (пробег, км).',
 'Методы: конструкторы, виртуальный деструктор, виртуальные методы input() и print_full() для ввода и вывода, '
 'type_name() для определения типа автомобиля, cost_per_km() для расчёта стоимости пробега и has_eco_discount().',
 'Car – класс-наследник Vehicle. Расширяет базовый класс характеристиками, специфичными для легковых автомобилей.',
 'Поля (protected): model (модель), fuelType (тип топлива: бензин, дизель, газ, электричество, гибрид), '
 'fuelConsumption (средний расход топлива на 100 км).',
 'Методы: конструкторы, переопределённый метод input(), статический метод fuel_name() для получения названия '
 'топлива, геттеры и сеттеры.',
 'TaxiCar – класс-наследник Car. Представляет конкретный автомобиль таксопарка. Содержит данные, необходимые '
 'для коммерческой эксплуатации такси.',
 'Поля (protected): stateNumber (государственный номер – уникальный ключ записи), vin (VIN-код), '
 'insuranceEnd (дата окончания страховки), status (статус: в парке, на линии, в ремонте), tariff (тариф, '
 'BYN за километр), driverName (ФИО закреплённого водителя), driverLicense (номер удостоверения), '
 'driverExperience (стаж в годах).',
 'Методы: конструкторы, переопределённые input() и print_full(), методы редактирования полей, формирование '
 'строки таблицы для вывода.',
 'SedanTaxi – класс-наследник TaxiCar для седанов. Дополнительное поле: trunkVolume (объём багажника в литрах).',
 'MinivanTaxi – класс-наследник TaxiCar для минивэнов. Дополнительное поле: seats (число пассажирских мест).',
 'ElectricTaxi – класс-наследник TaxiCar для электромобилей. Дополнительное поле: batteryCapacity (ёмкость '
 'батареи в кВт*ч). Тип топлива всегда электричество, предусмотрена экологическая скидка.',
 'CarItem – элемент контейнера: ключ (государственный номер) и указатель на объект TaxiCar. Поддерживает '
 'операции сравнения для упорядочивания элементов в дереве поиска.',
 'Container – собственный шаблонный контейнер (двоичное дерево поиска) с итератором Iterator и набором '
 'алгоритмов Algorithm (фильтрация, подсчёт). Методы: insert, remove, find, обход элементов, проверка '
 'упорядоченности.',
 'TaxiPark – управляющий класс системы. Управляет контейнером автомобилей, вторичными индексами и журналами.',
 'Поля (private): tree – контейнер автомобилей, vinIndex – ассоциативный массив VIN – государственный номер, '
 'undoLog – журнал отмены последних действий (добавление, удаление, редактирование), tripLog – журнал поездок.',
 'Методы: add(), remove(), edit(), undo_last(), find(), find_by_vin(), find_by_status(), find_by_brand(), '
 'sorted() (шесть вариантов сортировки), filter(), statistics(), insurance_expiring(), status_counts(), '
 'apply_eco_discount(), add_trip(), trip_list().',
 'FileStore – класс файлового хранения. Методы: save_binary() и load_binary() для файлов taxi.dat и taxi.idx, '
 'save_trips_binary() и load_trips_binary() для trips.dat, save_text() и load_text() для taxi.txt, '
 'save_trips_text() и load_trips_text() для trips.txt. Проверка ввода выполняется классом SafeInput, '
 'обработка ошибок – иерархией исключений MyException (Exc_input, Exc_container, Exc_file, Exc_undo).',
]
assert len(new23) == 18, len(new23)
for i, txt in enumerate(new23):
    set_text(EP(109 + i), txt)

# ============ 6. Раздел 3.1: схемы ============
set_text(EP(132),
 '\tСхемы алгоритмов методов insert (вставка в бинарное дерево) и load_text (загрузка автомобилей) '
 'приведены на рисунках 2 и 3 соответственно.')
set_text(EP(133), 'Рисунок 2 – Схема алгоритма метода insert (вставка узла в дерево)')
add_picture_before(EP(133), os.path.join(IMG, 'scheme_insert.png'), 11.5, EP(133))
set_text(EP(137), 'Рисунок 3 – Схема алгоритма метода load_text (загрузка автомобилей из файла)')
add_picture_before(EP(137), os.path.join(IMG, 'scheme_load.png'), 11.5, EP(137))

# ============ 7. Раздел 3.2: пошаговые описания под код ============
set_text(EP(141),
 'Insert – добавление нового элемента в бинарное дерево поиска с сохранением его свойств '
 '(все элементы левее меньше, все элементы правее больше).')
set_text(EP(142), 'Входные данные: значение (объект CarItem – запись об автомобиле), которое нужно вставить.')
set_text(EP(143), 'Выходные данные: обновлённая структура дерева.')
set_text(EP(146),
 'Если узел пуст, создаётся новый узел Node с переданным значением. Новый узел возвращается как корень '
 'текущего поддерева.')
set_text(EP(149),
 '5. Ветвление влево: если значение меньше данных узла, рекурсивно вызывается метод insert для левого '
 'поддерева (node->left). Результат присваивается указателю node->left.')
set_text(EP(150),
 '6. Ветвление вправо: если значение больше данных узла, рекурсивно вызывается метод insert для правого '
 'поддерева (node->right). Результат присваивается указателю node->right.')
set_text(EP(151),
 '7. Обработка дубликатов: если значение равно данным узла (государственные номера уникальны), '
 'вставка не производится.')
set_text(EP(153), 'Load_text – загрузка данных об автомобилях из текстового файла taxi.txt.')
set_text(EP(154),
 'Входные данные: файл taxi.txt (текстовый, поля разделены символом |).\n'
 'Выходные данные: заполненное дерево автомобилей в объекте класса TaxiPark.')
set_text(EP(156), 'Открытие файла: создаётся объект std::ifstream для чтения файла taxi.txt.')
set_text(EP(158),
 'Если файл не найден (например, при первом запуске), выводится сообщение об ошибке (исключение Exc_file), '
 'и алгоритм завершается.')
set_text(EP(160),
 'Цикл чтения: запускается цикл, который построчно читает файл с помощью std::getline. Цикл продолжается '
 'до конца файла (EOF).')
set_text(EP(161),
 'Пропуск пустых строк и заголовка: если считанная строка пуста или начинается не с цифры (кода типа '
 'автомобиля), она игнорируется, и алгоритм переходит к следующей итерации.')
set_text(EP(162),
 'Создание объекта: для строки данных вызывается метод TaxiCar::from_text, который разбирает строку '
 'и по коду типа создаёт объект SedanTaxi, MinivanTaxi или ElectricTaxi.')
set_text(EP(163),
 'Извлечение полей: из строки поочерёдно извлекаются значения полей (код типа, государственный номер, VIN, '
 'марка, модель, цвет, год выпуска, пробег, тип топлива и расход, дата окончания страховки, статус, тариф, '
 'данные водителя, дополнительное поле). Числовые значения преобразуются в типы int и double.')
set_text(EP(164),
 'Сборка записей: прочитанные записи сохраняются во временном списке; при ошибке формата выводится '
 'сообщение с указанием номера строки.')
set_text(EP(165),
 'Вставка в дерево: созданные объекты добавляются в дерево таксопарка методом add; дубликаты ключей '
 'пропускаются с предупреждением.')
set_text(EP(166),
 'Завершение: выводится сообщение об успешной загрузке с числом загруженных записей.')
print('2.2-3.2 ok')

# ============ 8. Разделы 4-7 ============
tpl_head = EP(128)     # «3 Разработка программных модулей.»
tpl_text = EP(141)     # обычный абзац
tpl_cap = EP(133)      # подпись «Рисунок 2 – ...»

def H(text):
    return new_para_like(tpl_head, text)
def TX(text):
    return new_para_like(tpl_text, text)
def CAP(text):
    c = new_para_like(tpl_cap, text)
    return c

H('4 Результаты работы программы')
TX('Программа была протестирована на примере таксопарка из трёх автомобилей: седана Toyota Camry, минивэна '
   'Kia Carnival и электромобиля Hyundai Ioniq5. На рисунке 4 представлено добавление автомобиля SedanTaxi: '
   'программа запрашивает марку, цвет, год выпуска, пробег, модель, тип топлива и расход, государственный '
   'номер, VIN-код, дату окончания страховки, статус, тариф и данные водителя, после чего запись добавляется '
   'в дерево поиска.')
c = CAP('Рисунок 4 – Добавление автомобиля в таксопарк')
add_picture_before(tpl_cap, os.path.join(IMG, 'shot1_add.png'), 14.5, c)
TX('На рисунке 5 приведён вывод всех автомобилей, отсортированных по государственному номеру и по пробегу. '
   'Сортировка выполняется по шести полям; порядок обеспечивается обходом двоичного дерева поиска.')
c = CAP('Рисунок 5 – Вывод автомобилей, отсортированных по различным полям')
add_picture_before(tpl_cap, os.path.join(IMG, 'shot2_sorted.png'), 15.5, c)
TX('На рисунке 6 показаны поиск автомобиля по государственному номеру и отчёт со статистикой пробега '
   'и расхода топлива.')
c = CAP('Рисунок 6 – Поиск автомобиля и статистика таксопарка')
add_picture_before(tpl_cap, os.path.join(IMG, 'shot3_find_stats.png'), 15.5, c)
TX('На рисунке 7 представлено добавление и просмотр журнала поездок: программа выводит дату, государственный '
   'номер, водителя и расстояние, а также общее число поездок и суммарный километраж.')
c = CAP('Рисунок 7 – Ведение журнала поездок')
add_picture_before(tpl_cap, os.path.join(IMG, 'shot4_trips.png'), 12.5, c)
TX('На рисунке 8 показано сохранение данных в двоичные файлы taxi.dat, taxi.idx и trips.dat и завершение '
   'работы программы. При следующем запуске данные автоматически загружаются из файлов.')
c = CAP('Рисунок 8 – Сохранение данных и завершение работы программы')
add_picture_before(tpl_cap, os.path.join(IMG, 'shot5_save.png'), 13.5, c)
TX('Таким образом, программа выполняет все функции, поставленные в задаче: учёт автомобилей, поиск, сортировку, '
   'редактирование, формирование отчётов, ведение журнала поездок и хранение данных в файлах.')

H('5 Заключение')
TX('В ходе выполнения курсовой работы было спроектировано и реализовано приложение «Учёт автомобилей '
   'в таксопарке», обеспечивающее учёт автомобилей таксопарка и работу с данными в файлах.')
TX('Решены все поставленные задачи: разработана иерархия классов Vehicle, Car, TaxiCar, SedanTaxi, MinivanTaxi '
   'и ElectricTaxi; реализован собственный контейнер (двоичное дерево поиска) с итераторами и алгоритмами; '
   'реализовано файловое хранение с прямым доступом (taxi.dat, taxi.idx) и текстовое представление данных; '
   'обеспечены поиск, сортировка, редактирование и удаление автомобилей, отмена последних действий, '
   'формирование отчётов и ведение журнала поездок; предусмотрена проверка ввода и обработка исключительных '
   'ситуаций.')
TX('Программа протестирована на тестовых данных: проверены добавление, поиск, сортировка, редактирование '
   'и удаление автомобилей, работа с журналом поездок, сохранение и загрузка данных, отмена последних действий.')
TX('Перспективы развития: добавление графического интерфейса, расширение отчётов и статистики, хранение '
   'данных в системе управления базами данных.')

H('6 Список используемых источников')
for s in [
 '1. ГОСТ 19.701-2023. Система стандартов по информации, библиотечному и издательскому делу. Библиографическая '
 'запись. Сокращение слов на русском языке. Общие требования и правила. – Минск : Госстандарт, 2023.',
 '2. ГОСТ 34.201-89. Информационная технология. Комплекс стандартов на автоматизированные системы. Термины '
 'и определения. – Москва : Издательство стандартов, 1989.',
 '3. Stroustrup, B. The C++ Programming Language / B. Stroustrup. – 4th ed. – Upper Saddle River : '
 'Addison-Wesley, 2013. – 1376 p.',
 '4. Meyers, S. Effective Modern C++ / S. Meyers. – Sebastopol : O’Reilly Media, 2014. – 336 p.',
 '5. Документация по стандартной библиотеке C++ [Электронный ресурс] / Reference. – '
 'URL: https://en.cppreference.com (дата обращения: 13.12.2026).',
 '6. Документация Microsoft Visual Studio [Электронный ресурс] / Microsoft Learn. – '
 'URL: https://learn.microsoft.com/ru-ru/visualstudio (дата обращения: 13.12.2026).',
 '7. 1С:Управление автотранспортом [Электронный ресурс] / Фирма «1С». – '
 'URL: https://1c.ru (дата обращения: 13.12.2026).',
 '8. Drivvo – управление личным и рабочим транспортом [Электронный ресурс] / Drivvo. – '
 'URL: https://www.drivvo.com (дата обращения: 13.12.2026).',
 '9. Сайт Белорусского государственного университета информатики и радиоэлектроники [Электронный ресурс]. – '
 'URL: https://www.bsuir.by (дата обращения: 13.12.2026).',
]:
    TX(s)

H('7 Приложения')
TX('В приложении А приведён полный листинг программного кода курсовой работы.')
H('ПРИЛОЖЕНИЕ А')
TX('Листинг программного кода')

# ---- листинг ----
def add_code_line(text):
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:before'), '0'); sp.set(qn('w:after'), '0'); sp.set(qn('w:line'), '200')
    pPr.append(sp)
    p.append(pPr)
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rf = OxmlElement('w:rFonts')
    rf.set(qn('w:ascii'), 'Courier New'); rf.set(qn('w:hAnsi'), 'Courier New'); rf.set(qn('w:cs'), 'Courier New')
    rPr.append(rf)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '16'); rPr.append(sz)
    szcs = OxmlElement('w:szCs'); szcs.set(qn('w:val'), '16'); rPr.append(szcs)
    r.append(rPr)
    t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve'); t.text = text
    r.append(t)
    p.append(r)
    body.insert(len(body) - 1, p)

files_order = ['Vehicle.h','Vehicle.cpp','Car.h','Car.cpp','TaxiCar.h','TaxiCar.cpp',
 'SedanTaxi.h','SedanTaxi.cpp','MinivanTaxi.h','MinivanTaxi.cpp','ElectricTaxi.h','ElectricTaxi.cpp',
 'CarItem.h','CarItem.cpp','Record.h','Container.h','Container.tpp','Iterator.h','Algorithm.h',
 'TaxiPark.h','TaxiPark.cpp','FileStore.h','FileStore.cpp','SafeFunc.h','SafeFunc.cpp',
 'MyException.h','Exc_Input.h','Exc_container.h','Exc_file.h','ErrorCode.h','main.cpp']
total = 0
for fn in files_order:
    src = open(os.path.join(ROOT, 'kursach', fn), encoding='utf-8-sig').read().replace('\r\n', '\n')
    add_code_line('// ==================== ' + fn + ' ====================')
    for ln in src.split('\n'):
        add_code_line(ln if ln else ' ')
        total += 1
    add_code_line('')
print('listing lines:', total)

# ============ 9. СОДЕРЖАНИЕ (TOC) ============
def make_para(text):
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); pPr.append(jc)
    p.append(pPr)
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    b = OxmlElement('w:b'); rPr.append(b)
    rf = OxmlElement('w:rFonts')
    rf.set(qn('w:ascii'), 'Times New Roman'); rf.set(qn('w:hAnsi'), 'Times New Roman')
    rPr.append(rf)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '28'); rPr.append(sz)
    r.append(rPr)
    t = OxmlElement('w:t'); t.text = text
    r.append(t)
    p.append(r)
    return p

def make_toc():
    p = OxmlElement('w:p')
    r1 = OxmlElement('w:r')
    fc1 = OxmlElement('w:fldChar'); fc1.set(qn('w:fldCharType'), 'begin'); r1.append(fc1)
    p.append(r1)
    r2 = OxmlElement('w:r')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = ' TOC \\o "1-2" \\h \\z \\u '
    r2.append(it)
    p.append(r2)
    r3 = OxmlElement('w:r')
    fc2 = OxmlElement('w:fldChar'); fc2.set(qn('w:fldCharType'), 'separate'); r3.append(fc2)
    p.append(r3)
    r4 = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rf = OxmlElement('w:rFonts')
    rf.set(qn('w:ascii'), 'Times New Roman'); rf.set(qn('w:hAnsi'), 'Times New Roman'); rPr.append(rf)
    r4.append(rPr)
    t = OxmlElement('w:t')
    t.text = 'Содержание заполняется при открытии документа (Ctrl+A, F9).'
    r4.append(t)
    p.append(r4)
    r5 = OxmlElement('w:r')
    fc3 = OxmlElement('w:fldChar'); fc3.set(qn('w:fldCharType'), 'end'); r5.append(fc3)
    p.append(r5)
    return p

EP(0).addprevious(make_para('СОДЕРЖАНИЕ'))
EP(0).addprevious(make_toc())

# ============ 10. УРОВНИ ЗАГОЛОВКОВ ДЛЯ TOC ============
def set_outline(p_el, lvl):
    pPr = P(p_el)._p.get_or_add_pPr()
    for old in pPr.findall(qn('w:outlineLvl')):
        pPr.remove(old)
    ol = OxmlElement('w:outlineLvl'); ol.set(qn('w:val'), str(lvl))
    pPr.append(ol)

mains = ['ВВЕДЕНИЕ', '1 ОБЗОР ЛИТЕРАТУРЫ', '2 Функциональное проектирование',
         '3 Разработка программных модулей', '4 Результаты работы программы', '5 Заключение',
         '6 Список используемых источников', '7 Приложения', 'ПРИЛОЖЕНИЕ А']
subs = ['1.1 ', '1.2 ', '1.3 ', '\t2.1 ', '2.1 ', '\t2.2 ', '2.2 ', '\t2.3 ', '2.3 ',
        '3.1.', '3.2.']
for p_el in body.findall(qn('w:p')):
    t = P(p_el).text.strip()
    hit = False
    for m in mains:
        if t.startswith(m):
            set_outline(p_el, 0)
            hit = True
            break
    if hit:
        continue
    for s in subs:
        if t.startswith(s.strip()):
            set_outline(p_el, 1)
            break

# ============ 11. СОХРАНЕНИЕ ============
shutil.copy(SRC, '/tmp/pz_draft_backup.docx')
doc.save(SRC)
print('saved', os.path.getsize(SRC))
