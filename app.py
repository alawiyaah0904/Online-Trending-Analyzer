from flask import Flask, render_template
import sqlite3

app = Flask(__name__)

# -----------------------------
# DATABASE SETUP (RUN ONCE)
# -----------------------------
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price REAL,
        stock INTEGER,
        views INTEGER,
        sales INTEGER
    )
    """)

    cursor.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]

    if count == 0:
        cursor.execute("""
        INSERT INTO products (name, price, stock, views, sales) VALUES
        ('Shoes', 1200, 5, 60, 20),
        ('Bag', 800, 15, 30, 10),
        ('Watch', 2500, 3, 80, 25),
        ('Shirt', 1000, 20, 20, 5)
        """)

    conn.commit()
    conn.close()


# -----------------------------
# GET DATA
# -----------------------------
def get_data():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")
    data = cursor.fetchall()

    conn.close()
    return data


# -----------------------------
# MAIN DASHBOARD
# -----------------------------
@app.route('/')
def dashboard():
    data = get_data()

    trending = []
    alerts = []

    total_products = len(data)
    low_stock_count = 0
    top_product = ""
    top_score = 0

    for product in data:
        id, name, price, stock, views, sales = product

        trending_score = views + (sales * 2)

        if trending_score > 50:
            trending.append((name, trending_score))

        if trending_score > top_score:
            top_score = trending_score
            top_product = name

        if stock < 10:
            low_stock_count += 1

        if trending_score > 50 and stock < 10:
            alerts.append(f"{name} is trending but low in stock!")

    return render_template(
        'index.html',
        products=data,
        trending=trending,
        alerts=alerts,
        total_products=total_products,
        low_stock_count=low_stock_count,
        top_product=top_product
    )


# -----------------------------
# RUN APP
# -----------------------------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)