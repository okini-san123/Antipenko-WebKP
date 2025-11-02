from flask import Blueprint, render_template, request, url_for, redirect, flash, session
from flask_login import login_required, current_user
from ..models import Product
from ..extensions import db
import math

bp = Blueprint('products', __name__, url_prefix='/')

# Словарь для перевода категорий
CATEGORY_TRANSLATIONS = {
    'CPU': 'Процессоры',
    'GPU': 'Видеокарты', 
    'Motherboard': 'Материнские платы',
    'RAM': 'Оперативная память',
    'Case': 'Корпуса',
    'PSU': 'Блоки питания'
}

# Словарь для перевода названий характеристик
SPEC_TRANSLATIONS = {
    # Общие характеристики
    'brand': 'Производитель',
    
    # CPU характеристики
    'cores': 'Количество ядер',
    'threads': 'Количество потоков', 
    'base_clock': 'Базовая частота',
    'boost_clock': 'Максимальная частота',
    'socket': 'Сокет',
    'cache': 'Кэш',
    'tdp': 'TDP',
    'integrated_graphics': 'Интегрированная графика',
    
    # GPU характеристики
    'chipset': 'Чипсет',
    'vram_gb': 'Объем видеопамяти',
    'memory_type': 'Тип памяти',
    'memory_bus': 'Ширина шины памяти',
    'base_clock': 'Базовая частота',
    'boost_clock': 'Максимальная частота',
    'tdp': 'TDP',
    'ports': 'Видеовыходы',
    
    # Motherboard характеристики
    'chipset': 'Чипсет',
    'socket': 'Сокет',
    'form_factor': 'Форм-фактор',
    'memory_slots': 'Слоты памяти',
    'max_memory': 'Макс. объем памяти',
    'memory_type': 'Тип памяти',
    'pcie_slots': 'Слоты PCI-E',
    'sata_ports': 'Порты SATA',
    'm2_slots': 'Слоты M.2',
    
    # RAM характеристики
    'memory_type': 'Тип памяти',
    'capacity_gb': 'Объем памяти',
    'speed_mhz': 'Частота',
    'latency': 'Тайминги',
    'voltage': 'Напряжение',
    'modules': 'Количество модулей',
    
    # Case характеристики
    'form_factor': 'Форм-фактор',
    'color': 'Цвет',
    'dimensions': 'Размеры',
    'material': 'Материал',
    'drive_bays': 'Отсеки для дисков',
    'expansion_slots': 'Слоты расширения',
    'front_panel_usb': 'Порты на передней панели',
    'fans_included': 'Вентиляторы в комплекте',
    
    # PSU характеристики
    'wattage': 'Мощность',
    'efficiency': 'Сертификат эффективности',
    'modular': 'Тип кабелей',
    'form_factor': 'Форм-фактор',
    'connectors': 'Коннекторы',
    'fan_size': 'Размер вентилятора'
}

def translate_category(category):
    """Переводит категорию на русский язык"""
    return CATEGORY_TRANSLATIONS.get(category, category)

def translate_spec_key(key):
    """Переводит ключ характеристики на русский язык"""
    return SPEC_TRANSLATIONS.get(key, key)

def translate_spec_value(key, value):
    """Переводит значение характеристики при необходимости"""
    if key == 'memory_type' and value == 'DDR5':
        return 'DDR5'
    elif key == 'memory_type' and value == 'GDDR6X':
        return 'GDDR6X'
    elif key == 'integrated_graphics' and value == 'Нет':
        return 'Отсутствует'
    elif key == 'modular' and value == 'Full-modular':
        return 'Полностью модульный'
    elif key == 'modular' and value == 'Semi-modular':
        return 'Полумодульный'
    elif key == 'modular' and value == 'Non-modular':
        return 'Не модульный'
    return value

def _get_cart():
    return session.setdefault('cart', {})

@bp.context_processor
def utility_processor():
    """Добавляет функции перевода в контекст шаблонов"""
    return {
        'translate_category': translate_category,
        'translate_spec_key': translate_spec_key,
        'translate_spec_value': translate_spec_value
    }

@bp.route('/')
def index():
    # Базовый запрос
    q = Product.query

    # Общие фильтры
    category = request.args.get('category', type=str)
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort = request.args.get('sort', default='new')
    brand = request.args.get('brand', type=str)
    search_query = request.args.get('search', type=str)

    if category:
        q = q.filter_by(category=category)

    if brand:
        q = q.filter(Product.specs['brand'].as_string() == brand)

    if min_price is not None:
        q = q.filter(Product.price >= min_price)
    if max_price is not None:
        q = q.filter(Product.price <= max_price)

    # Получаем результаты до применения поиска
    products = q.all()

    # Дополнительная фильтрация по спецификациям
    # CPU фильтры
    cpu_cores_min = request.args.get('cpu_cores_min', type=int)
    cpu_cores_max = request.args.get('cpu_cores_max', type=int)
    cpu_clock_min = request.args.get('cpu_clock_min', type=float)
    cpu_clock_max = request.args.get('cpu_clock_max', type=float)
    cpu_socket = request.args.get('cpu_socket', type=str)

    # GPU фильтры
    gpu_vram_min = request.args.get('gpu_vram_min', type=int)
    gpu_vram_max = request.args.get('gpu_vram_max', type=int)
    gpu_memory_type = request.args.get('gpu_memory_type', type=str)

    # RAM фильтры
    ram_capacity_min = request.args.get('ram_capacity_min', type=int)
    ram_capacity_max = request.args.get('ram_capacity_max', type=int)
    ram_speed_min = request.args.get('ram_speed_min', type=int)
    ram_speed_max = request.args.get('ram_speed_max', type=int)

    # Motherboard фильтры
    mb_socket = request.args.get('mb_socket', type=str)
    mb_form_factor = request.args.get('mb_form_factor', type=str)
    mb_memory_type = request.args.get('mb_memory_type', type=str)

    # Case фильтры
    case_form_factor = request.args.get('case_form_factor', type=str)
    
    # PSU фильтры
    psu_wattage_min = request.args.get('psu_wattage_min', type=int)
    psu_wattage_max = request.args.get('psu_wattage_max', type=int)
    psu_efficiency = request.args.get('psu_efficiency', type=str)
    psu_modular = request.args.get('psu_modular', type=str)

    # Применяем фильтры к результатам
    filtered_products = []
    for p in products:
        if not p.specs:
            continue
            
        include = True
        
        # CPU фильтры
        if category == 'CPU':
            if cpu_cores_min and p.specs.get('cores', 0) < cpu_cores_min:
                include = False
            if cpu_cores_max and p.specs.get('cores', 0) > cpu_cores_max:
                include = False
            if cpu_clock_min and p.specs.get('boost_clock', 0) < cpu_clock_min:
                include = False
            if cpu_clock_max and p.specs.get('boost_clock', 0) > cpu_clock_max:
                include = False
            if cpu_socket and p.specs.get('socket') != cpu_socket:
                include = False
        
        # GPU фильтры
        elif category == 'GPU':
            if gpu_vram_min and p.specs.get('vram_gb', 0) < gpu_vram_min:
                include = False
            if gpu_vram_max and p.specs.get('vram_gb', 0) > gpu_vram_max:
                include = False
            if gpu_memory_type and p.specs.get('memory_type') != gpu_memory_type:
                include = False
        
        # RAM фильтры
        elif category == 'RAM':
            if ram_capacity_min and p.specs.get('capacity_gb', 0) < ram_capacity_min:
                include = False
            if ram_capacity_max and p.specs.get('capacity_gb', 0) > ram_capacity_max:
                include = False
            if ram_speed_min and p.specs.get('speed_mhz', 0) < ram_speed_min:
                include = False
            if ram_speed_max and p.specs.get('speed_mhz', 0) > ram_speed_max:
                include = False
        
        # Motherboard фильтры
        elif category == 'Motherboard':
            if mb_socket and p.specs.get('socket') != mb_socket:
                include = False
            if mb_form_factor and p.specs.get('form_factor') != mb_form_factor:
                include = False
            if mb_memory_type and p.specs.get('memory_type') != mb_memory_type:
                include = False
        
        # Case фильтры
        elif category == 'Case':
            if case_form_factor and p.specs.get('form_factor') != case_form_factor:
                include = False
        
        # PSU фильтры
        elif category == 'PSU':
            if psu_wattage_min and p.specs.get('wattage', 0) < psu_wattage_min:
                include = False
            if psu_wattage_max and p.specs.get('wattage', 0) > psu_wattage_max:
                include = False
            if psu_efficiency and p.specs.get('efficiency') != psu_efficiency:
                include = False
            if psu_modular and p.specs.get('modular') != psu_modular:
                include = False
        
        if include:
            filtered_products.append(p)

    products = filtered_products

    # Применяем поиск по отфильтрованным товарам
    if search_query:
        search_lower = search_query.lower()
        products = [p for p in products if search_lower in p.name.lower() or 
                   (p.description and search_lower in p.description.lower())]

    # Сортировка
    if sort == 'price_asc':
        products = sorted(products, key=lambda p: float(p.price or 0))
    elif sort == 'price_desc':
        products = sorted(products, key=lambda p: float(p.price or 0), reverse=True)
    else:
        products = sorted(products, key=lambda p: p.created_at or 0, reverse=True)

    # Собираем данные для фильтров
    categories = sorted({p.category for p in Product.query.all()})
    
    specs_data = {}
    filter_options = {
        'brands': [],
        'cpu_sockets': [],
        'gpu_memory_types': [],
        'ram_speeds': [],
        'mb_sockets': [],
        'mb_form_factors': [],
        'mb_memory_types': [],
        'case_form_factors': [],
        'psu_efficiencies': [],
        'psu_modular_types': []
    }
    
    # Собираем бренды для текущей категории
    current_category_brands = []
    if category:
        prods_for_brands = Product.query.filter_by(category=category).all()
        brands_for_category = sorted({(p.specs.get('brand') if p.specs else None) for p in prods_for_brands if p.specs and p.specs.get('brand')})
        current_category_brands = [b for b in brands_for_category if b]
    
    for c in categories:
        prods = Product.query.filter_by(category=c).all()
        if not prods:
            continue
            
        data = {}
        
        # Бренды
        brands = sorted({(p.specs.get('brand') if p.specs else None) for p in prods if p.specs and p.specs.get('brand')})
        data['brands'] = [b for b in brands if b]
        filter_options['brands'].extend(data['brands'])
        
        if c == 'CPU':
            # Ядра
            cores = [p.specs.get('cores') for p in prods if p.specs and isinstance(p.specs.get('cores'), int)]
            if cores:
                data['cores_min'] = min(cores)
                data['cores_max'] = max(cores)
            
            # Частоты
            clocks = [p.specs.get('boost_clock') for p in prods if p.specs and isinstance(p.specs.get('boost_clock'), (int, float))]
            if clocks:
                data['clock_min'] = min(clocks)
                data['clock_max'] = max(clocks)
            
            # Сокеты
            sockets = sorted({p.specs.get('socket') for p in prods if p.specs and p.specs.get('socket')})
            data['sockets'] = [s for s in sockets if s]
            filter_options['cpu_sockets'].extend(data['sockets'])
        
        elif c == 'GPU':
            # VRAM
            vrams = [p.specs.get('vram_gb') for p in prods if p.specs and isinstance(p.specs.get('vram_gb'), (int, float))]
            if vrams:
                data['vram_min'] = int(min(vrams))
                data['vram_max'] = int(max(vrams))
            
            # Типы памяти
            memory_types = sorted({p.specs.get('memory_type') for p in prods if p.specs and p.specs.get('memory_type')})
            data['memory_types'] = [m for m in memory_types if m]
            filter_options['gpu_memory_types'].extend(data['memory_types'])
        
        elif c == 'RAM':
            # Объем
            capacities = [p.specs.get('capacity_gb') for p in prods if p.specs and isinstance(p.specs.get('capacity_gb'), int)]
            if capacities:
                data['capacity_min'] = min(capacities)
                data['capacity_max'] = max(capacities)
            
            # Частоты
            speeds = [p.specs.get('speed_mhz') for p in prods if p.specs and isinstance(p.specs.get('speed_mhz'), int)]
            if speeds:
                data['speed_min'] = min(speeds)
                data['speed_max'] = max(speeds)
                filter_options['ram_speeds'].extend(speeds)
        
        elif c == 'Motherboard':
            # Сокеты
            sockets = sorted({p.specs.get('socket') for p in prods if p.specs and p.specs.get('socket')})
            data['sockets'] = [s for s in sockets if s]
            filter_options['mb_sockets'].extend(data['sockets'])
            
            # Форм-факторы
            form_factors = sorted({p.specs.get('form_factor') for p in prods if p.specs and p.specs.get('form_factor')})
            data['form_factors'] = [f for f in form_factors if f]
            filter_options['mb_form_factors'].extend(data['form_factors'])
            
            # Типы памяти
            memory_types = sorted({p.specs.get('memory_type') for p in prods if p.specs and p.specs.get('memory_type')})
            data['memory_types'] = [m for m in memory_types if m]
            filter_options['mb_memory_types'].extend(data['memory_types'])
        
        elif c == 'Case':
            # Форм-факторы
            form_factors = sorted({p.specs.get('form_factor') for p in prods if p.specs and p.specs.get('form_factor')})
            data['form_factors'] = [f for f in form_factors if f]
            filter_options['case_form_factors'].extend(data['form_factors'])
        
        elif c == 'PSU':
            # Мощность
            wattages = [p.specs.get('wattage') for p in prods if p.specs and isinstance(p.specs.get('wattage'), int)]
            if wattages:
                data['wattage_min'] = min(wattages)
                data['wattage_max'] = max(wattages)
            
            # Эффективность
            efficiencies = sorted({p.specs.get('efficiency') for p in prods if p.specs and p.specs.get('efficiency')})
            data['efficiencies'] = [e for e in efficiencies if e]
            filter_options['psu_efficiencies'].extend(data['efficiencies'])
            
            # Тип кабелей
            modular_types = sorted({p.specs.get('modular') for p in prods if p.specs and p.specs.get('modular')})
            data['modular_types'] = [m for m in modular_types if m]
            filter_options['psu_modular_types'].extend(data['modular_types'])
        
        specs_data[c] = data
    
    # Убираем дубликаты
    for key in filter_options:
        filter_options[key] = sorted(list(set(filter_options[key])))

    return render_template(
        'index.html',
        products=products,
        categories=categories,
        specs_data=specs_data,
        filter_options=filter_options,
        current_category_brands=current_category_brands,
        request_args=request.args
    )

@bp.route('/product/<int:product_id>')
def view_product(product_id):
    p = Product.query.get_or_404(product_id)
    return render_template('product.html', product=p)

@bp.route('/cart')
@login_required
def cart_view():
    cart = _get_cart()
    items = []
    total = 0
    for pid, qty in cart.items():
        p = Product.query.get(int(pid))
        if not p: 
            continue
        subtotal = float(p.price) * int(qty)
        items.append({'product': p, 'quantity': int(qty), 'subtotal': subtotal})
        total += subtotal
    return render_template('cart.html', items=items, total=total)

@bp.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def cart_add(product_id):
    try:
        qty = int(request.form.get('quantity', 1))
    except:
        qty = 1
    cart = _get_cart()
    cart[str(product_id)] = cart.get(str(product_id), 0) + qty
    session['cart'] = cart
    flash('Добавлено в корзину')
    return redirect(request.referrer or url_for('products.index'))

@bp.route('/cart/remove/<int:product_id>', methods=['POST'])
@login_required
def cart_remove(product_id):
    cart = _get_cart()
    if str(product_id) in cart:
        del cart[str(product_id)]
        session['cart'] = cart
        session.modified = True
        flash('Товар удалён из корзины')
    return redirect(url_for('products.cart_view'))

@bp.route('/cart/update', methods=['POST'])
@login_required
def cart_update():
    cart = {}
    for k, v in request.form.items():
        if k.startswith('qty_'):
            pid = k[len('qty_'):]
            try:
                q = int(v)
                if q > 0:
                    cart[pid] = q
            except:
                pass
    session['cart'] = cart
    flash('Корзина обновлена')
    return redirect(url_for('products.cart_view'))