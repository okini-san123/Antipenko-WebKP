from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from ..forms import LoginForm, RegistrationForm, CheckoutForm
from ..models import User, Role, Product, Order, OrderItem
from ..extensions import db, login_manager
from ..forms import LoginForm, RegistrationForm, CheckoutForm, ProfileForm, ChangePasswordForm

bp = Blueprint('users', __name__, url_prefix='/user')

@bp.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        u = User.query.filter_by(username=form.username.data).first()
        if u and u.check_password(form.password.data):
            login_user(u)
            flash('Вход выполнен')
            return redirect(url_for('products.index'))
        flash('Неверные данные')
    return render_template('login.html', form=form)

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Выход выполнен')
    return redirect(url_for('products.index'))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Пользователь существует')
        else:
            u = User(
                username=form.username.data,
                full_name=form.full_name.data,
                phone=form.phone.data,
                email=form.email.data or None
            )
            u.set_password(form.password.data)
            role = Role.query.filter_by(name='user').first()
            u.role = role
            db.session.add(u)
            db.session.commit()
            flash('Регистрация успешна')
            return redirect(url_for('users.login'))
    return render_template('register.html', form=form)

@bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    form = CheckoutForm()
    cart = session.get('cart', {})
    if not cart:
        flash('Корзина пуста')
        return redirect(url_for('products.cart_view'))

    if form.validate_on_submit():
        order = Order(user=current_user, address=form.address.data)
        total = 0
        for pid, qty in cart.items():
            product = Product.query.get(int(pid))
            if not product:
                continue
            item = OrderItem(
                product=product,
                quantity=int(qty),
                unit_price=product.price
            )
            order.items.append(item)
            total += float(product.price) * int(qty)
        order.total_amount = total
        db.session.add(order)
        db.session.commit()
        session['cart'] = {}
        flash('Заказ успешно оформлен!')
        return redirect(url_for('users.profile'))

    return render_template('checkout.html', form=form)

@bp.route('/profile')
@login_required
def profile():
    orders = current_user.orders.all()
    return render_template('profile.html', user=current_user, orders=orders)

@bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def profile_edit():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.full_name = form.full_name.data
        current_user.phone = form.phone.data
        current_user.email = form.email.data or None
        db.session.commit()
        flash('Данные успешно обновлены')
        return redirect(url_for('users.profile'))
    return render_template('profile_edit.html', form=form)

@bp.route('/profile/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if current_user.check_password(form.current_password.data):
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash('Пароль успешно изменен')
            return redirect(url_for('users.profile'))
        else:
            flash('Неверный текущий пароль')
    return render_template('change_password.html', form=form)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))