# Recipe-to-Cart — Working Web Prototype

A Flask web app where users choose recipes, adjust servings, select ingredients, and add the selected grocery products to a cart.

## Requirements
- Python 3.10 or newer
- Internet connection for Google Fonts and recipe photos (the app itself runs locally)

## Windows setup (PowerShell)

```powershell
cd recipe_to_cart
py -3.10 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```

If Python 3.10 is not available, use `py -m venv venv` instead.

Open this address in your browser:
`http://127.0.0.1:5000`

## Features included
- Recipe catalogue
- Recipe ingredient list
- Serving-size adjustment
- Ingredient selection
- Add selected ingredients to cart
- Grocery store product catalogue
- Cart quantity updates and removal
- Combined cart entries for matching products
- Demo checkout (no payment or real order)

## Database
The app automatically creates `recipe_cart.db` and inserts sample recipes/products on first run.

## Important prototype note
Prices and product pack quantities are sample data. This prototype does not connect to Swiggy, Blinkit, Zepto, payment gateways, or real inventory. The cart is stored in the Flask session.

## Suggested next improvements
1. Add user registration and login.
2. Replace sample prices with editable admin-managed inventory.
3. Improve quantity-to-pack conversion using product pack sizes.
4. Add order history and persistent cart tables.
5. Migrate SQLite to MySQL when needed.
