from .extensions import db
from .models import Role, User, Product

def seed_data(app):
    with app.app_context():
        # Создаем роли
        if not Role.query.filter_by(name='admin').first():
            r1 = Role(name='admin', description='Administrator')
            r2 = Role(name='user', description='Regular user')
            db.session.add_all([r1,r2])
            db.session.commit()
        
        # Создаем администратора
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', role=Role.query.filter_by(name='admin').first())
            admin.set_password('Admin123!')
            db.session.add(admin)
            db.session.commit()
        
        # Добавляем товары с ценами в рублях
        if Product.query.count() == 0:
            items = [
                # Процессоры
                {
                    'name': 'Intel Core i5-13600K', 'category': 'CPU', 
                    'description': '14 ядер (6P+8E), до 5.1 ГГц, LGA 1700', 
                    'price': 31999, 'stock': 10, 'image': 'intel_i5_13600k.jpg',
                    'specs': {
                        'brand': 'Intel', 'cores': 14, 'threads': 20, 'base_clock': 3.5,
                        'boost_clock': 5.1, 'socket': 'LGA 1700', 'cache': '24 MB', 
                        'tdp': 125, 'integrated_graphics': 'Intel UHD Graphics 770'
                    }
                },
                {
                    'name': 'AMD Ryzen 5 7600X', 'category': 'CPU', 
                    'description': '6 ядер, 12 потоков, до 5.3 ГГц, AM5', 
                    'price': 24999, 'stock': 8, 'image': 'ryzen_5_7600x.jpg',
                    'specs': {
                        'brand': 'AMD', 'cores': 6, 'threads': 12, 'base_clock': 4.7,
                        'boost_clock': 5.3, 'socket': 'AM5', 'cache': '38 MB', 
                        'tdp': 105, 'integrated_graphics': 'Нет'
                    }
                },
                {
                    'name': 'Intel Core i7-14700K', 'category': 'CPU', 
                    'description': '20 ядер (8P+12E), до 5.6 ГГц, LGA 1700', 
                    'price': 45999, 'stock': 5, 'image': 'intel_i7_14700k.jpg',
                    'specs': {
                        'brand': 'Intel', 'cores': 20, 'threads': 28, 'base_clock': 3.4,
                        'boost_clock': 5.6, 'socket': 'LGA 1700', 'cache': '33 MB', 
                        'tdp': 125, 'integrated_graphics': 'Intel UHD Graphics 770'
                    }
                },
                {
                    'name': 'AMD Ryzen 7 7800X3D', 'category': 'CPU', 
                    'description': '8 ядер, 16 потоков, 3D V-Cache, AM5', 
                    'price': 38999, 'stock': 6, 'image': 'ryzen_7_7800x3d.jpg',
                    'specs': {
                        'brand': 'AMD', 'cores': 8, 'threads': 16, 'base_clock': 4.2,
                        'boost_clock': 5.0, 'socket': 'AM5', 'cache': '96 MB', 
                        'tdp': 120, 'integrated_graphics': 'Нет'
                    }
                },
                
                # Видеокарты
                {
                    'name': 'NVIDIA GeForce RTX 4070', 'category': 'GPU', 
                    'description': '12GB GDDR6X, DLSS 3, 5888 ядер', 
                    'price': 69999, 'stock': 5, 'image': 'rtx4070.jpg',
                    'specs': {
                        'brand': 'NVIDIA', 'chipset': 'RTX 4070', 'vram_gb': 12,
                        'memory_type': 'GDDR6X', 'memory_bus': 192, 'base_clock': 1920,
                        'boost_clock': 2475, 'tdp': 200, 'ports': '3xDP, 1xHDMI'
                    }
                },
                {
                    'name': 'AMD Radeon RX 7800 XT', 'category': 'GPU', 
                    'description': '16GB GDDR6, 3840 ядер, Ray Tracing', 
                    'price': 54999, 'stock': 7, 'image': 'rx7800xt.jpg',
                    'specs': {
                        'brand': 'AMD', 'chipset': 'RX 7800 XT', 'vram_gb': 16,
                        'memory_type': 'GDDR6', 'memory_bus': 256, 'base_clock': 1295,
                        'boost_clock': 2430, 'tdp': 263, 'ports': '2xDP, 2xHDMI'
                    }
                },
                {
                    'name': 'NVIDIA GeForce RTX 4090', 'category': 'GPU', 
                    'description': '24GB GDDR6X, 16384 ядер, DLSS 3', 
                    'price': 199999, 'stock': 2, 'image': 'rtx4090.jpg',
                    'specs': {
                        'brand': 'NVIDIA', 'chipset': 'RTX 4090', 'vram_gb': 24,
                        'memory_type': 'GDDR6X', 'memory_bus': 384, 'base_clock': 2235,
                        'boost_clock': 2520, 'tdp': 450, 'ports': '3xDP, 1xHDMI'
                    }
                },
                
                # Материнские платы
                {
                    'name': 'ASUS ROG STRIX B650-A GAMING WIFI', 'category': 'Motherboard', 
                    'description': 'AM5, DDR5, PCIe 5.0, Wi-Fi 6E', 
                    'price': 24999, 'stock': 8, 'image': 'asus_b650.jpg',
                    'specs': {
                        'brand': 'ASUS', 'chipset': 'B650', 'socket': 'AM5',
                        'form_factor': 'ATX', 'memory_slots': 4, 'max_memory': 128,
                        'memory_type': 'DDR5', 'pcie_slots': 3, 'sata_ports': 4,
                        'm2_slots': 3
                    }
                },
                {
                    'name': 'Gigabyte Z790 AORUS ELITE AX', 'category': 'Motherboard', 
                    'description': 'LGA 1700, DDR5, PCIe 5.0, 2.5GbE', 
                    'price': 28999, 'stock': 6, 'image': 'gigabyte_z790.jpg',
                    'specs': {
                        'brand': 'Gigabyte', 'chipset': 'Z790', 'socket': 'LGA 1700',
                        'form_factor': 'ATX', 'memory_slots': 4, 'max_memory': 128,
                        'memory_type': 'DDR5', 'pcie_slots': 3, 'sata_ports': 6,
                        'm2_slots': 4
                    }
                },
                
                # Оперативная память
                {
                    'name': 'Kingston FURY Beast 32GB DDR5 6000MHz', 'category': 'RAM', 
                    'description': '32GB (2x16GB) DDR5 6000MHz CL36', 
                    'price': 12999, 'stock': 15, 'image': 'kingston_fury.jpg',
                    'specs': {
                        'brand': 'Kingston', 'memory_type': 'DDR5', 'capacity_gb': 32,
                        'speed_mhz': 6000, 'latency': 'CL36', 'voltage': 1.35,
                        'modules': 2
                    }
                },
                {
                    'name': 'Corsair Vengeance RGB 64GB DDR5 5600MHz', 'category': 'RAM', 
                    'description': '64GB (2x32GB) DDR5 5600MHz RGB', 
                    'price': 21999, 'stock': 10, 'image': 'corsair_vengeance.jpg',
                    'specs': {
                        'brand': 'Corsair', 'memory_type': 'DDR5', 'capacity_gb': 64,
                        'speed_mhz': 5600, 'latency': 'CL36', 'voltage': 1.25,
                        'modules': 2
                    }
                },
                
                # Корпуса
                {
                    'name': 'Lian Li Lancool 216 RGB', 'category': 'Case', 
                    'description': 'ATX, меш-передняя панель, 2x160mm ARGB вентилятора', 
                    'price': 8999, 'stock': 12, 'image': 'lianli_216.jpg',
                    'specs': {
                        'brand': 'Lian Li', 'form_factor': 'ATX', 'color': 'Черный',
                        'dimensions': '235×480×491 мм', 'material': 'Сталь, пластик',
                        'drive_bays': '2×2.5", 2×3.5"', 'expansion_slots': 7,
                        'front_panel_usb': '2×USB 3.0, 1×USB-C', 'fans_included': 2
                    }
                },
                {
                    'name': 'Fractal Design Pop Air RGB', 'category': 'Case', 
                    'description': 'ATX, прозрачная боковая панель, 3x120mm ARGB вентилятора', 
                    'price': 7999, 'stock': 9, 'image': 'fractal_pop.jpg',
                    'specs': {
                        'brand': 'Fractal Design', 'form_factor': 'ATX', 'color': 'Белый',
                        'dimensions': '473×215×454 мм', 'material': 'Сталь, пластик, стекло',
                        'drive_bays': '3×2.5", 2×3.5"', 'expansion_slots': 7,
                        'front_panel_usb': '2×USB 3.0, 1×USB-C', 'fans_included': 3
                    }
                },
                
                # Блоки питания
                {
                    'name': 'Seasonic FOCUS GX-850', 'category': 'PSU', 
                    'description': '850W 80 Plus Gold, полностью модульный', 
                    'price': 12999, 'stock': 8, 'image': 'seasonic_850.jpg',
                    'specs': {
                        'brand': 'Seasonic', 'wattage': 850, 'efficiency': '80 Plus Gold',
                        'modular': 'Full-modular', 'form_factor': 'ATX',
                        'connectors': '1x24-pin, 2x8-pin CPU, 4x8-pin PCIe, 8xSATA',
                        'fan_size': 120
                    }
                },
                {
                    'name': 'Corsair RM750e', 'category': 'PSU', 
                    'description': '750W 80 Plus Gold, полностью модульный', 
                    'price': 10999, 'stock': 11, 'image': 'corsair_rm750e.jpg',
                    'specs': {
                        'brand': 'Corsair', 'wattage': 750, 'efficiency': '80 Plus Gold',
                        'modular': 'Full-modular', 'form_factor': 'ATX',
                        'connectors': '1x24-pin, 2x8-pin CPU, 3x8-pin PCIe, 6xSATA',
                        'fan_size': 120
                    }
                }
            ]
            
            for it in items:
                p = Product(
                    name=it['name'], category=it['category'], 
                    description=it['description'], price=it['price'], 
                    stock=it['stock'], specs=it['specs'], image=it['image']
                )
                db.session.add(p)
            
            db.session.commit()
            print('База данных заполнена тестовыми данными')