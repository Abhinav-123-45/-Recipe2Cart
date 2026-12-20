from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from pathlib import Path
import json

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.config["SECRET_KEY"] = "replace-this-with-a-random-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{BASE_DIR / 'recipe_cart.db'}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Recipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    description = db.Column(db.Text, default="")
    image = db.Column(db.String(500), default="")
    base_servings = db.Column(db.Integer, default=2)
    ingredients = db.relationship("RecipeIngredient", backref="recipe", cascade="all, delete-orphan")

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    unit = db.Column(db.String(40), default="unit")
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(500), default="")

class RecipeIngredient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipe.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(40), default="g")
    product = db.relationship("Product")

def seed_data():
    if Recipe.query.first():
        return
    product_data = [
        ("Chicken", "kg", 220), ("Basmati rice", "kg", 120), ("Onion", "kg", 70),
        ("Tomato", "kg", 60), ("Ginger-garlic paste", "100 g pack", 35),
        ("Green chilli", "100 g pack", 20), ("Curd", "500 g pack", 45),
        ("Mint leaves", "bunch", 15), ("Coriander leaves", "bunch", 15),
        ("Biriyani masala", "pack", 45), ("Cooking oil", "litre", 150),
        ("Eggs", "piece", 8), ("Carrot", "kg", 60), ("Capsicum", "kg", 90),
        ("Pasta", "500 g pack", 65), ("Cheese", "200 g pack", 110),
        ("Chicken masala", "pack", 40), ("Lemon", "piece", 8),
        ("Potato", "kg", 40), ("Coconut milk", "200 ml pack", 35),
    ]
    products = {}
    for name, unit, price in product_data:
        p = Product(name=name, unit=unit, price=price)
        db.session.add(p)
        products[name] = p
    db.session.flush()

    recipes = [
        ("Chicken Biriyani", "Main course", "Aromatic chicken biriyani with fragrant rice and spices.",
         "https://images.unsplash.com/photo-1563379091339-03246963d96c?w=900", 2,
         [("Chicken", .5, "kg"), ("Basmati rice", .5, "kg"), ("Onion", .25, "kg"),
          ("Tomato", .15, "kg"), ("Ginger-garlic paste", 1, "100 g pack"),
          ("Green chilli", .5, "100 g pack"), ("Curd", .2, "500 g pack"),
          ("Mint leaves", 1, "bunch"), ("Coriander leaves", 1, "bunch"),
          ("Biriyani masala", 1, "pack"), ("Cooking oil", .1, "litre")]),
        ("Vegetable Biriyani", "Main course", "A colourful vegetable biriyani.",
         "https://images.unsplash.com/photo-1633945274405-b6c8069047b0?w=900", 2,
         [("Basmati rice", .5, "kg"), ("Carrot", .2, "kg"), ("Potato", .2, "kg"),
          ("Onion", .2, "kg"), ("Tomato", .15, "kg"), ("Green chilli", .5, "100 g pack"),
          ("Curd", .2, "500 g pack"), ("Mint leaves", 1, "bunch"),
          ("Coriander leaves", 1, "bunch"), ("Biriyani masala", 1, "pack"),
          ("Cooking oil", .1, "litre")]),
        ("Chicken 65", "Starter", "Crispy, spicy chicken starter.",
         "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=900", 2,
         [("Chicken", .5, "kg"), ("Ginger-garlic paste", 1, "100 g pack"),
          ("Chicken masala", 1, "pack"), ("Curd", .1, "500 g pack"),
          ("Green chilli", .5, "100 g pack"), ("Lemon", 1, "piece"),
          ("Cooking oil", .25, "litre")]),
        ("Vegetable Fried Rice", "Main course", "Quick Indo-Chinese style fried rice.",
         "https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=900", 2,
         [("Basmati rice", .35, "kg"), ("Carrot", .15, "kg"), ("Capsicum", .15, "kg"),
          ("Onion", .1, "kg"), ("Green chilli", .25, "100 g pack"),
          ("Cooking oil", .1, "litre")]),
        ("Cheese Pasta", "Main course", "Creamy and comforting cheese pasta.",
         "https://images.unsplash.com/photo-1473093295043-cdd812d0e601?w=900", 2,
         [("Pasta", 1, "500 g pack"), ("Cheese", 1, "200 g pack"),
          ("Tomato", .2, "kg"), ("Onion", .1, "kg"), ("Cooking oil", .05, "litre")]),
        ("Egg Fried Rice", "Main course", "Simple egg fried rice.",
         "https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=900", 2,
         [("Basmati rice", .35, "kg"), ("Eggs", 3, "piece"), ("Carrot", .1, "kg"),
          ("Onion", .1, "kg"), ("Cooking oil", .1, "litre")]),
    ]
    for name, category, description, image, servings, items in recipes:
        recipe = Recipe(name=name, category=category, description=description,
                        image=image, base_servings=servings)
        db.session.add(recipe)
        db.session.flush()
        for product_name, qty, unit in items:
            db.session.add(RecipeIngredient(recipe_id=recipe.id,
                product_id=products[product_name].id, quantity=qty, unit=unit))
    db.session.commit()

def get_cart():
    return session.get("cart", {})

@app.context_processor
def inject_cart_count():
    cart = get_cart()
    return {"cart_count": sum(int(v["quantity"]) for v in cart.values())}

@app.route("/")
def home():
    recipes = Recipe.query.order_by(Recipe.name).all()
    return render_template("index.html", recipes=recipes)

@app.route("/recipe/<int:recipe_id>")
def recipe_detail(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    servings = max(1, min(20, request.args.get("servings", recipe.base_servings, type=int)))
    multiplier = servings / recipe.base_servings
    ingredients = []
    for item in recipe.ingredients:
        ingredients.append({
            "product": item.product, "quantity": item.quantity * multiplier,
            "unit": item.unit, "ingredient_id": item.id
        })
    return render_template("recipe.html", recipe=recipe, servings=servings, ingredients=ingredients)

@app.post("/cart/add")
def add_to_cart():
    recipe_id = request.form.get("recipe_id", type=int)
    servings = max(1, request.form.get("servings", type=int) or 2)
    selected_ids = request.form.getlist("ingredient_ids")
    recipe = Recipe.query.get_or_404(recipe_id)
    cart = get_cart()
    for item in recipe.ingredients:
        if str(item.id) not in selected_ids:
            continue
        multiplier = servings / recipe.base_servings
        # Prototype cart uses purchasable store packs; quantities are rounded up.
        packs_needed = max(1, int(item.quantity * multiplier + 0.999999))
        key = str(item.product_id)
        if key in cart:
            cart[key]["quantity"] += packs_needed
        else:
            cart[key] = {"name": item.product.name, "price": item.product.price,
                         "unit": item.product.unit, "quantity": packs_needed}
    session["cart"] = cart
    flash("Selected ingredients added to your cart.")
    return redirect(url_for("cart"))

@app.route("/cart")
def cart():
    cart_items = []
    total = 0
    for product_id, item in get_cart().items():
        subtotal = item["price"] * item["quantity"]
        total += subtotal
        cart_items.append({"id": product_id, **item, "subtotal": subtotal})
    return render_template("cart.html", items=cart_items, total=total)

@app.post("/cart/update")
def update_cart():
    cart = get_cart()
    product_id = request.form.get("product_id")
    quantity = request.form.get("quantity", type=int)
    if product_id in cart:
        if quantity is None or quantity <= 0:
            cart.pop(product_id)
        else:
            cart[product_id]["quantity"] = min(quantity, 99)
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.post("/cart/clear")
def clear_cart():
    session["cart"] = {}
    flash("Cart cleared.")
    return redirect(url_for("cart"))

@app.route("/store")
def store():
    products = Product.query.order_by(Product.name).all()
    return render_template("store.html", products=products)

@app.post("/store/add/<int:product_id>")
def store_add(product_id):
    product = Product.query.get_or_404(product_id)
    cart = get_cart()
    key = str(product.id)
    if key in cart:
        cart[key]["quantity"] += 1
    else:
        cart[key] = {"name": product.name, "price": product.price,
                     "unit": product.unit, "quantity": 1}
    session["cart"] = cart
    flash(f"{product.name} added to cart.")
    return redirect(url_for("store"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if request.method == "POST":
        session["cart"] = {}
        return render_template("success.html")
    return render_template("checkout.html", items=get_cart(),
                           total=sum(x["price"] * x["quantity"] for x in get_cart().values()))

with app.app_context():
    db.create_all()
    seed_data()

if __name__ == "__main__":
    app.run(debug=True)
