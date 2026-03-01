import os
from flask import Flask, render_template, redirect, url_for, flash, request, abort, session
from flask_login import current_user, login_user, logout_user, login_required, LoginManager
from models import db, User, Category, Product, CartItem, Order, OrderItem
from forms import RegistrationForm, LoginForm, ProductForm

app = Flask(__name__)
# In a real production app, use environment variables!
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', '5791628bb0b13ce0c676dfde280ba245')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return db.get_or_404(User, int(user_id))

# Create database and some default data if empty
def create_initial_data():
    with app.app_context():
        db.create_all()
        # Create categories if none exist
        if not Category.query.first():
            categories = [Category(name="Electronics"), Category(name="Fashion"), Category(name="Home & Kitchen")]
            db.session.add_all(categories)
            db.session.commit()
            
        # Create a default admin if none exist (admin@example.com / AdminPassword123)
        admin_user = User.query.filter_by(email="admin@example.com").first()
        if not admin_user:
            admin = User(username="admin", email="admin@example.com", is_admin=True)
            admin.set_password("AdminPassword123")
            db.session.add(admin)
            db.session.commit()

        # Seed initial products if none exist
        if not Product.query.first():
            electronics = Category.query.filter_by(name="Electronics").first()
            fashion = Category.query.filter_by(name="Fashion").first()
            home = Category.query.filter_by(name="Home & Kitchen").first()

            products = [
                # Electronics
                Product(
                    name="Sony WH-1000XM5", 
                    description="Industry-leading noise canceling with 30-hour battery life and quick charging.", 
                    price=29990.00, stock=20, 
                    image_url="https://picsum.photos/seed/1/800/800", 
                    category_id=electronics.id
                ),
                Product(
                    name="MacBook Pro M3", 
                    description="The most advanced chips ever built for a personal computer. 14-inch Liquid Retina XDR display.", 
                    price=169900.00, stock=12, 
                    image_url="https://picsum.photos/seed/2/800/800", 
                    category_id=electronics.id
                ),
                Product(
                    name="ROG Strix G16", 
                    description="Gaming Laptop with RTX 4060, 16GB DDR5, and 1TB SSD. Perfect for high-end gaming.", 
                    price=114990.00, stock=5, 
                    image_url="https://picsum.photos/seed/3/800/800", 
                    category_id=electronics.id
                ),
                Product(
                    name="iPhone 15 Pro", 
                    description="Titanium design with A17 Pro chip and customizable Action button.", 
                    price=134900.00, stock=15, 
                    image_url="https://picsum.photos/seed/4/800/800", 
                    category_id=electronics.id
                ),
                Product(
                    name="Mechanical Gaming Keyboard", 
                    description="RGB backlit keys with hot-swappable switches and dedicated media controls.", 
                    price=8990.00, stock=40, 
                    image_url="https://picsum.photos/seed/5/800/800", 
                    category_id=electronics.id
                ),
                Product(
                    name="UltraWide curved Monitor", 
                    description="34-inch WQHD curved display with 144Hz refresh rate for immersive experiences.", 
                    price=45500.00, stock=8, 
                    image_url="https://picsum.photos/seed/6/800/800", 
                    category_id=electronics.id
                ),
                
                # Fashion
                Product(
                    name="Premium Cotton T-Shirt", 
                    description="100% Organic cotton t-shirt. Breathable and durable for everyday wear.", 
                    price=1499.00, stock=100, 
                    image_url="https://picsum.photos/seed/7/800/800", 
                    category_id=fashion.id
                ),
                Product(
                    name="Urban Leather Sneakers", 
                    description="Stylish and comfortable leather sneakers with a minimalist design.", 
                    price=4999.00, stock=15, 
                    image_url="https://picsum.photos/seed/8/800/800", 
                    category_id=fashion.id
                ),
                Product(
                    name="Minimalist Gold Watch", 
                    description="Classic timepiece with a stainless steel gold-plated mesh strap.", 
                    price=12500.00, stock=20, 
                    image_url="https://picsum.photos/seed/9/800/800", 
                    category_id=fashion.id
                ),
                Product(
                    name="Denim Jacket", 
                    description="Timeless blue denim jacket with a relaxed fit and silver-tone hardware.", 
                    price=3490.00, stock=30, 
                    image_url="https://picsum.photos/seed/10/800/800", 
                    category_id=fashion.id
                ),
                Product(
                    name="Aviator Sunglasses", 
                    description="Polarized lenses with a sleek metal frame for ultimate UV protection.", 
                    price=2200.00, stock=50, 
                    image_url="https://picsum.photos/seed/11/800/800", 
                    category_id=fashion.id
                ),
                
                # Home & Living
                Product(
                    name="Smart Espresso Machine", 
                    description="Automated espresso machine with phone app connectivity and custom profiles.", 
                    price=68900.00, stock=10, 
                    image_url="https://picsum.photos/seed/12/800/800", 
                    category_id=home.id
                ),
                Product(
                    name="Ergonomic Desk Chair", 
                    description="High-back office chair with lumbar support and adjustable armrests.", 
                    price=18500.00, stock=15, 
                    image_url="https://picsum.photos/seed/13/800/800", 
                    category_id=home.id
                ),
                Product(
                    name="Modern Desk Lamp", 
                    description="Minimalist LED desk lamp with dimmable light and wireless phone charging base.", 
                    price=3200.00, stock=25, 
                    image_url="https://picsum.photos/seed/14/800/800", 
                    category_id=home.id
                )
            ]
            db.session.add_all(products)
            db.session.commit()

# --- Public Routes ---
@app.route("/")
@app.route("/home")
def index():
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('search', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    category_id = request.args.get('category', type=int)
    
    query = Product.query
    if search_query:
        query = query.filter(Product.name.contains(search_query) | Product.description.contains(search_query))
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)
    if category_id:
        query = query.filter(Product.category_id == category_id)
        
    products_query = query.order_by(Product.id.desc())
    pagination = products_query.paginate(page=page, per_page=8) # Pagination for performance
    products = pagination.items
    categories = Category.query.all()
    return render_template('index.html', products=products, pagination=pagination, categories=categories)

@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    related_products = Product.query.filter(Product.category_id == product.category_id, Product.id != product.id).limit(4).all()
    return render_template('product.html', product=product, related_products=related_products)

# --- Authentication ---
@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Login Unsuccessful. Please check email and password.', 'danger')
    return render_template('login.html', title='Login', form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- Cart System ---
@app.route("/cart/add/<int:product_id>")
@login_required
def add_to_cart(product_id):
    product = db.get_or_404(Product, product_id)
    if product.stock <= 0:
        flash('Sorry, this product is out of stock.', 'warning')
        return redirect(url_for('index'))
        
    cart_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = CartItem(user_id=current_user.id, product_id=product_id, quantity=1)
        db.session.add(cart_item)
    
    db.session.commit()
    flash('Product added to your cart!', 'success')
    return redirect(url_for('cart_view'))

@app.route("/cart")
@login_required
def cart_view():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    return render_template('cart.html', cart_items=cart_items, total_price=total_price)

@app.route("/cart/update/<int:item_id>", methods=['POST'])
@login_required
def update_cart(item_id):
    cart_item = db.get_or_404(CartItem, item_id)
    if cart_item.user_id != current_user.id:
        abort(403)
    
    new_quantity = int(request.form.get('quantity', 1))
    if new_quantity > 0:
        cart_item.quantity = new_quantity
        db.session.commit()
    else:
        db.session.delete(cart_item)
        db.session.commit()
        
    return redirect(url_for('cart_view'))

@app.route("/cart/remove/<int:item_id>")
@login_required
def remove_from_cart(item_id):
    cart_item = db.get_or_404(CartItem, item_id)
    if cart_item.user_id != current_user.id:
        abort(403)
    
    db.session.delete(cart_item)
    db.session.commit()
    return redirect(url_for('cart_view'))

# --- Checkout System ---
@app.route("/checkout", methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not cart_items:
        flash('Your cart is empty!', 'warning')
        return redirect(url_for('index'))
        
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    
    if request.method == 'POST':
        # Create Order
        new_order = Order(user_id=current_user.id, total_price=total_price, status='Pending')
        
        # Move items from Cart to OrderItems
        for item in cart_items:
            # Check stock
            if item.product.stock < item.quantity:
                flash(f'Insufficient stock for {item.product.name}.', 'danger')
                return redirect(url_for('cart_view'))
                
            order_item = OrderItem(
                order=new_order, 
                product_id=item.product_id, 
                quantity=item.quantity, 
                price_at_order=item.product.price
            )
            # Reduce stock
            item.product.stock -= item.quantity
            db.session.delete(item)
            db.session.add(order_item)
            
        db.session.add(new_order)
        db.session.commit()
        flash('Your order was placed successfully!', 'success')
        return redirect(url_for('orders_history'))
        
    return render_template('checkout.html', cart_items=cart_items, total_price=total_price)

@app.route("/orders")
@login_required
def orders_history():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=orders)

@app.route("/order/cancel/<int:order_id>", methods=['POST'])
@login_required
def cancel_order(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    
    if order.status != 'Pending':
        flash('Only pending orders can be canceled.', 'warning')
        return redirect(url_for('orders_history'))
    
    # Restore stock
    for item in order.items:
        product = Product.query.get(item.product_id)
        if product:
            product.stock += item.quantity
    
    order.status = 'Canceled'
    db.session.commit()
    
    flash(f'Order #{order.id} has been canceled successfully.', 'success')
    return redirect(url_for('orders_history'))

# --- Admin Routes ---
def admin_required(f):
    def wrap(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    wrap.__name__ = f.__name__
    return wrap

@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    products = Product.query.all()
    orders = Order.query.all()
    return render_template('admin/dashboard.html', products=products, orders=orders)

@app.route("/admin/product/add", methods=['GET', 'POST'])
@login_required
@admin_required
def add_product():
    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            stock=form.stock.data,
            image_url=form.image_url.data,
            category_id=form.category_id.data
        )
        db.session.add(product)
        db.session.commit()
        flash(f'Product {product.name} has been added!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin/add_product.html', title='Add Product', form=form)

@app.route("/admin/product/edit/<int:product_id>", methods=['GET', 'POST'])
@login_required
@admin_required
def edit_product(product_id):
    product = db.get_or_404(Product, product_id)
    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.stock = form.stock.data
        product.image_url = form.image_url.data
        product.category_id = form.category_id.data
        db.session.commit()
        flash(f'Product {product.name} updated!', 'success')
        return redirect(url_for('admin_dashboard'))
    elif request.method == 'GET':
        form.name.data = product.name
        form.description.data = product.description
        form.price.data = product.price
        form.stock.data = product.stock
        form.image_url.data = product.image_url
        form.category_id.data = product.category_id
    return render_template('admin/edit_product.html', title='Edit Product', form=form)

@app.route("/admin/product/delete/<int:product_id>", methods=['POST'])
@login_required
@admin_required
def delete_product(product_id):
    product = db.get_or_404(Product, product_id)
    db.session.delete(product)
    db.session.commit()
    flash(f'Product {product.name} deleted!', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    create_initial_data()
    app.run(debug=True)
