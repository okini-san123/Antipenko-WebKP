from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DecimalField, IntegerField, SelectField, TextAreaField, FileField, FloatField, BooleanField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, ValidationError
import re

def validate_password(form, field):
    password = field.data
    
    # Проверка длины
    if len(password) < 8:
        raise ValidationError('Пароль должен содержать не менее 8 символов')
    if len(password) > 128:
        raise ValidationError('Пароль должен содержать не более 128 символов')
    
    # Проверка на пробелы
    if ' ' in password:
        raise ValidationError('Пароль не должен содержать пробелы')
    
    # Проверка на наличие заглавных и строчных букв
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    if not has_upper or not has_lower:
        raise ValidationError('Пароль должен содержать как минимум одну заглавную и одну строчную букву')
    
    # Проверка на наличие цифр
    has_digit = any(c.isdigit() for c in password)
    if not has_digit:
        raise ValidationError('Пароль должен содержать как минимум одну цифру')
    
    # Проверка на допустимые символы
    allowed_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZабвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ0123456789~!?@#$%^&*_-+()[]{}><\/|\"'.,:;")
    if not all(c in allowed_chars for c in password):
        raise ValidationError('Пароль содержит недопустимые символы')

class LoginForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')

class RegistrationForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired(), Length(max=120)])
    password = PasswordField('Пароль', validators=[DataRequired(), validate_password])
    full_name = StringField('ФИО', validators=[DataRequired(), Length(max=255)])
    phone = StringField('Телефон', validators=[DataRequired(), Length(max=50)])
    email = StringField('Email (необязательно)', validators=[Optional(), Length(max=120)])
    submit = SubmitField('Зарегистрироваться')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Текущий пароль', validators=[DataRequired()])
    new_password = PasswordField('Новый пароль', validators=[DataRequired(), validate_password])
    confirm_password = PasswordField('Подтвердите новый пароль', validators=[DataRequired()])
    submit = SubmitField('Изменить пароль')
    
    def validate_confirm_password(self, field):
        if field.data != self.new_password.data:
            raise ValidationError('Пароли не совпадают')

class CheckoutForm(FlaskForm):
    address = StringField('Адрес доставки', validators=[DataRequired(), Length(max=255)])
    submit = SubmitField('Оформить заказ')

class ProfileForm(FlaskForm):
    full_name = StringField('ФИО', validators=[DataRequired(), Length(max=255)])
    phone = StringField('Телефон', validators=[DataRequired(), Length(max=50)])
    email = StringField('Email', validators=[Optional(), Length(max=120)])
    submit = SubmitField('Сохранить изменения')

class ProductForm(FlaskForm):
    name = StringField('Название', validators=[DataRequired(), Length(max=255)])
    category = SelectField('Категория', choices=[
        ('','Выберите категорию'),
        ('CPU','Процессоры (CPU)'),
        ('GPU','Видеокарты (GPU)'),
        ('Motherboard','Материнские платы'),
        ('RAM','Оперативная память (RAM)'),
        ('Case','Корпуса'),
        ('PSU','Блоки питания (PSU)')
    ], validators=[DataRequired()])
    description = TextAreaField('Описание')
    price = DecimalField('Цена (руб)', validators=[DataRequired(), NumberRange(min=0)])
    stock = IntegerField('В наличии', validators=[DataRequired(), NumberRange(min=0)])
    image = FileField('Изображение')
    
    # Общие характеристики
    brand = StringField('Бренд', validators=[DataRequired()])
    
    # CPU характеристики
    cpu_cores = IntegerField('Количество ядер', validators=[Optional()])
    cpu_threads = IntegerField('Количество потоков', validators=[Optional()])
    cpu_base_clock = FloatField('Базовая частота (ГГц)', validators=[Optional()])
    cpu_boost_clock = FloatField('Максимальная частота (ГГц)', validators=[Optional()])
    cpu_socket = StringField('Сокет', validators=[Optional()])
    cpu_cache = StringField('Кэш', validators=[Optional()])
    cpu_tdp = IntegerField('TDP (Вт)', validators=[Optional()])
    cpu_integrated_graphics = StringField('Интегрированная графика', validators=[Optional()])
    
    # GPU характеристики
    gpu_chipset = StringField('Чипсет', validators=[Optional()])
    gpu_vram_gb = IntegerField('Объем видеопамяти (ГБ)', validators=[Optional()])
    gpu_memory_type = StringField('Тип памяти', validators=[Optional()])
    gpu_memory_bus = IntegerField('Ширина шины памяти (бит)', validators=[Optional()])
    gpu_base_clock = IntegerField('Базовая частота (МГц)', validators=[Optional()])
    gpu_boost_clock = IntegerField('Максимальная частота (МГц)', validators=[Optional()])
    gpu_tdp = IntegerField('TDP (Вт)', validators=[Optional()])
    gpu_ports = StringField('Видеовыходы', validators=[Optional()])
    
    # Motherboard характеристики
    mb_chipset = StringField('Чипсет', validators=[Optional()])
    mb_socket = StringField('Сокет', validators=[Optional()])
    mb_form_factor = SelectField('Форм-фактор', choices=[
        ('','Выберите форм-фактор'),
        ('ATX','ATX'),
        ('Micro-ATX','Micro-ATX'),
        ('Mini-ITX','Mini-ITX'),
        ('E-ATX','E-ATX')
    ], validators=[Optional()])
    mb_memory_slots = IntegerField('Слоты памяти', validators=[Optional()])
    mb_max_memory = IntegerField('Макс. объем памяти (ГБ)', validators=[Optional()])
    mb_memory_type = StringField('Тип памяти', validators=[Optional()])
    mb_pcie_slots = IntegerField('Слоты PCI-E', validators=[Optional()])
    mb_sata_ports = IntegerField('Порты SATA', validators=[Optional()])
    mb_m2_slots = IntegerField('Слоты M.2', validators=[Optional()])
    
    # RAM характеристики
    ram_memory_type = StringField('Тип памяти', validators=[Optional()])
    ram_capacity_gb = IntegerField('Объем (ГБ)', validators=[Optional()])
    ram_speed_mhz = IntegerField('Частота (МГц)', validators=[Optional()])
    ram_latency = StringField('Тайминги', validators=[Optional()])
    ram_voltage = FloatField('Напряжение (В)', validators=[Optional()])
    ram_modules = IntegerField('Количество модулей', validators=[Optional()])
    
    # Case характеристики
    case_form_factor = SelectField('Форм-фактор', choices=[
        ('','Выберите форм-фактор'),
        ('ATX','ATX'),
        ('Micro-ATX','Micro-ATX'),
        ('Mini-ITX','Mini-ITX'),
        ('E-ATX','E-ATX')
    ], validators=[Optional()])
    case_color = StringField('Цвет', validators=[Optional()])
    case_dimensions = StringField('Размеры (Ш×В×Г)', validators=[Optional()])
    case_material = StringField('Материал', validators=[Optional()])
    case_drive_bays = StringField('Отсеки для дисков', validators=[Optional()])
    case_expansion_slots = IntegerField('Слоты расширения', validators=[Optional()])
    case_front_panel_usb = StringField('Порты на передней панели', validators=[Optional()])
    case_fans_included = IntegerField('Вентиляторы в комплекте', validators=[Optional()])
    
    # PSU характеристики
    psu_wattage = IntegerField('Мощность (Вт)', validators=[Optional()])
    psu_efficiency = SelectField('Сертификат эффективности', choices=[
        ('','Выберите сертификат'),
        ('80 Plus','80 Plus'),
        ('80 Plus Bronze','80 Plus Bronze'),
        ('80 Plus Silver','80 Plus Silver'),
        ('80 Plus Gold','80 Plus Gold'),
        ('80 Plus Platinum','80 Plus Platinum'),
        ('80 Plus Titanium','80 Plus Titanium')
    ], validators=[Optional()])
    psu_modular = SelectField('Тип кабелей', choices=[
        ('','Выберите тип'),
        ('Non-modular','Не модульный'),
        ('Semi-modular','Полумодульный'),
        ('Full-modular','Полностью модульный')
    ], validators=[Optional()])
    psu_form_factor = StringField('Форм-фактор', validators=[Optional()])
    psu_connectors = StringField('Коннекторы', validators=[Optional()])
    psu_fan_size = IntegerField('Размер вентилятора (мм)', validators=[Optional()])
    
    submit = SubmitField('Сохранить')