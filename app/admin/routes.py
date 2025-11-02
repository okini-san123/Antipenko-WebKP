import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from ..models import Product, Order
from ..forms import ProductForm
from ..extensions import db

bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Нет доступа')
            return redirect(url_for('products.index'))
        return f(*args, **kwargs)
    return wrapped

@bp.route('/products')
@login_required
@admin_required
def products_list():
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin_products.html', products=products)

@bp.route('/product/add', methods=['GET','POST'])
@bp.route('/product/edit/<int:product_id>', methods=['GET','POST'])
@login_required
@admin_required
def product_edit(product_id=None):
    product = None
    if product_id:
        product = Product.query.get_or_404(product_id)
    
    form = ProductForm()
    
    if request.method == 'GET' and product:
        # Заполняем форму данными товара при редактировании
        form.name.data = product.name
        form.category.data = product.category
        form.description.data = product.description
        form.price.data = product.price
        form.stock.data = product.stock
        
        # Заполняем характеристики
        if product.specs:
            specs = product.specs
            form.brand.data = specs.get('brand', '')
            
            if product.category == 'CPU':
                form.cpu_cores.data = specs.get('cores')
                form.cpu_threads.data = specs.get('threads')
                form.cpu_base_clock.data = specs.get('base_clock')
                form.cpu_boost_clock.data = specs.get('boost_clock')
                form.cpu_socket.data = specs.get('socket')
                form.cpu_cache.data = specs.get('cache')
                form.cpu_tdp.data = specs.get('tdp')
                form.cpu_integrated_graphics.data = specs.get('integrated_graphics')
            elif product.category == 'GPU':
                form.gpu_chipset.data = specs.get('chipset')
                form.gpu_vram_gb.data = specs.get('vram_gb')
                form.gpu_memory_type.data = specs.get('memory_type')
                form.gpu_memory_bus.data = specs.get('memory_bus')
                form.gpu_base_clock.data = specs.get('base_clock')
                form.gpu_boost_clock.data = specs.get('boost_clock')
                form.gpu_tdp.data = specs.get('tdp')
                form.gpu_ports.data = specs.get('ports')
            elif product.category == 'Motherboard':
                form.mb_chipset.data = specs.get('chipset')
                form.mb_socket.data = specs.get('socket')
                form.mb_form_factor.data = specs.get('form_factor')
                form.mb_memory_slots.data = specs.get('memory_slots')
                form.mb_max_memory.data = specs.get('max_memory')
                form.mb_memory_type.data = specs.get('memory_type')
                form.mb_pcie_slots.data = specs.get('pcie_slots')
                form.mb_sata_ports.data = specs.get('sata_ports')
                form.mb_m2_slots.data = specs.get('m2_slots')
            elif product.category == 'RAM':
                form.ram_memory_type.data = specs.get('memory_type')
                form.ram_capacity_gb.data = specs.get('capacity_gb')
                form.ram_speed_mhz.data = specs.get('speed_mhz')
                form.ram_latency.data = specs.get('latency')
                form.ram_voltage.data = specs.get('voltage')
                form.ram_modules.data = specs.get('modules')
            elif product.category == 'Case':
                form.case_form_factor.data = specs.get('form_factor')
                form.case_color.data = specs.get('color')
                form.case_dimensions.data = specs.get('dimensions')
                form.case_material.data = specs.get('material')
                form.case_drive_bays.data = specs.get('drive_bays')
                form.case_expansion_slots.data = specs.get('expansion_slots')
                form.case_front_panel_usb.data = specs.get('front_panel_usb')
                form.case_fans_included.data = specs.get('fans_included')
            elif product.category == 'PSU':
                form.psu_wattage.data = specs.get('wattage')
                form.psu_efficiency.data = specs.get('efficiency')
                form.psu_modular.data = specs.get('modular')
                form.psu_form_factor.data = specs.get('form_factor')
                form.psu_connectors.data = specs.get('connectors')
                form.psu_fan_size.data = specs.get('fan_size')
    
    if form.validate_on_submit():
        f = form.image.data
        filename = None
        
        if product:
            # Редактирование существующего товара
            if f:
                filename = secure_filename(f.filename)
                upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                f.save(upload_path)
                # Удаляем старое изображение, если оно есть и было заменено
                if product.image and product.image != filename:
                    try:
                        old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], product.image)
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    except Exception as e:
                        current_app.logger.exception("Failed to remove old product image: %s", e)
            else:
                filename = product.image  # Сохраняем текущее изображение
        else:
            # Добавление нового товара
            if f:
                filename = secure_filename(f.filename)
                upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                f.save(upload_path)
        
        # Собираем характеристики на основе категории
        specs = {'brand': form.brand.data}
        
        if form.category.data == 'CPU':
            specs.update({
                'cores': form.cpu_cores.data,
                'threads': form.cpu_threads.data,
                'base_clock': form.cpu_base_clock.data,
                'boost_clock': form.cpu_boost_clock.data,
                'socket': form.cpu_socket.data,
                'cache': form.cpu_cache.data,
                'tdp': form.cpu_tdp.data,
                'integrated_graphics': form.cpu_integrated_graphics.data
            })
        elif form.category.data == 'GPU':
            specs.update({
                'chipset': form.gpu_chipset.data,
                'vram_gb': form.gpu_vram_gb.data,
                'memory_type': form.gpu_memory_type.data,
                'memory_bus': form.gpu_memory_bus.data,
                'base_clock': form.gpu_base_clock.data,
                'boost_clock': form.gpu_boost_clock.data,
                'tdp': form.gpu_tdp.data,
                'ports': form.gpu_ports.data
            })
        elif form.category.data == 'Motherboard':
            specs.update({
                'chipset': form.mb_chipset.data,
                'socket': form.mb_socket.data,
                'form_factor': form.mb_form_factor.data,
                'memory_slots': form.mb_memory_slots.data,
                'max_memory': form.mb_max_memory.data,
                'memory_type': form.mb_memory_type.data,
                'pcie_slots': form.mb_pcie_slots.data,
                'sata_ports': form.mb_sata_ports.data,
                'm2_slots': form.mb_m2_slots.data
            })
        elif form.category.data == 'RAM':
            specs.update({
                'memory_type': form.ram_memory_type.data,
                'capacity_gb': form.ram_capacity_gb.data,
                'speed_mhz': form.ram_speed_mhz.data,
                'latency': form.ram_latency.data,
                'voltage': form.ram_voltage.data,
                'modules': form.ram_modules.data
            })
        elif form.category.data == 'Case':
            specs.update({
                'form_factor': form.case_form_factor.data,
                'color': form.case_color.data,
                'dimensions': form.case_dimensions.data,
                'material': form.case_material.data,
                'drive_bays': form.case_drive_bays.data,
                'expansion_slots': form.case_expansion_slots.data,
                'front_panel_usb': form.case_front_panel_usb.data,
                'fans_included': form.case_fans_included.data
            })
        elif form.category.data == 'PSU':
            specs.update({
                'wattage': form.psu_wattage.data,
                'efficiency': form.psu_efficiency.data,
                'modular': form.psu_modular.data,
                'form_factor': form.psu_form_factor.data,
                'connectors': form.psu_connectors.data,
                'fan_size': form.psu_fan_size.data
            })
        
        # Удаляем None значения из спецификаций
        specs = {k: v for k, v in specs.items() if v is not None}
        
        if product:
            # Обновляем существующий товар
            product.name = form.name.data
            product.category = form.category.data
            product.description = form.description.data
            product.price = form.price.data
            product.stock = form.stock.data
            if filename:
                product.image = filename
            product.specs = specs
            flash('Товар обновлен')
        else:
            # Создаем новый товар
            product = Product(
                name=form.name.data,
                category=form.category.data,
                description=form.description.data,
                price=form.price.data,
                stock=form.stock.data,
                image=filename,
                specs=specs
            )
            db.session.add(product)
            flash('Товар добавлен')
        
        db.session.commit()
        return redirect(url_for('admin.products_list'))
    
    return render_template('admin_product_form.html', form=form, product=product)

@bp.route('/product/delete/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def product_delete(product_id):
    p = Product.query.get_or_404(product_id)
    # удаляем файл изображения, если есть
    if p.image:
        try:
            path = os.path.join(current_app.config['UPLOAD_FOLDER'], p.image)
            if os.path.exists(path):
                os.remove(path)
        except Exception as e:
            current_app.logger.exception("Failed to remove product image: %s", e)
    db.session.delete(p)
    db.session.commit()
    flash('Товар удалён')
    return redirect(url_for('admin.products_list'))

@bp.route('/orders')
@login_required
@admin_required
def orders_list():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin_orders.html', orders=orders)

@bp.route('/order/<int:order_id>')
@login_required
@admin_required
def order_view(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('admin_order_view.html', order=order)