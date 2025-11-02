from .extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.sql import func
from flask_login import UserMixin

class Role(db.Model):
    __tablename__='roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    users = db.relationship('User', back_populates='role')

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    role = db.relationship('Role', back_populates='users')
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())

    full_name = db.Column(db.String(255))
    phone = db.Column(db.String(50))
    email = db.Column(db.String(120))

    orders = db.relationship('Order', back_populates='user', lazy='dynamic')

    def set_password(self, p):
        self.password_hash = generate_password_hash(p)

    def check_password(self, p):
        return check_password_hash(self.password_hash, p)

    def is_admin(self):
        return self.role is not None and self.role.name == 'admin'

class Product(db.Model):
    __tablename__='products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10,2), nullable=False, default=0.00)
    stock = db.Column(db.Integer, nullable=False, default=0)
    specs = db.Column(db.JSON, nullable=True)
    image = db.Column(db.String(255))
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())

# Спецификации по категориям:
# CPU: brand, cores, threads, base_clock, boost_clock, socket, cache, tdp, integrated_graphics
# GPU: brand, chipset, vram_gb, memory_type, memory_bus, base_clock, boost_clock, tdp, ports
# Motherboard: brand, chipset, socket, form_factor, memory_slots, max_memory, memory_type, pcie_slots, sata_ports, m2_slots
# RAM: brand, memory_type, capacity_gb, speed_mhz, latency, voltage, modules
# Case: brand, form_factor, color, dimensions, material, drive_bays, expansion_slots, front_panel_usb, fans_included
# PSU: brand, wattage, efficiency, modular, form_factor, connectors, fan_size

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    user = db.relationship('User', back_populates='orders')
    total_amount = db.Column(db.Numeric(12, 2), nullable=False, default=0.00)
    status = db.Column(db.String(50), nullable=False, default='new')
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())
    items = db.relationship('OrderItem', back_populates='order', cascade='all,delete-orphan')
    address = db.Column(db.String(255))

    def calc_total(self):
        t=0
        for it in self.items:
            t += float(it.unit_price) * it.quantity
        self.total_amount = t
        return t

class OrderItem(db.Model):
    __tablename__='order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'))
    order = db.relationship('Order', back_populates='items')
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'))
    product = db.relationship('Product')
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Numeric(10,2), nullable=False, default=0.00)
