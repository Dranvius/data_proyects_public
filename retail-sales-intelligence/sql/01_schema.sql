PRAGMA foreign_keys = ON;
CREATE TABLE products (
 product_id INTEGER PRIMARY KEY, product TEXT NOT NULL, category TEXT NOT NULL,
 list_price INTEGER NOT NULL CHECK(list_price>0), unit_cost INTEGER NOT NULL CHECK(unit_cost>=0)
);
CREATE TABLE orders (
 order_id INTEGER PRIMARY KEY, order_date TEXT NOT NULL CHECK(date(order_date) IS NOT NULL),
 product_id INTEGER NOT NULL REFERENCES products(product_id), region TEXT NOT NULL,
 channel TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0),
 unit_price INTEGER NOT NULL CHECK(unit_price>0), unit_cost INTEGER NOT NULL CHECK(unit_cost>=0),
 discount_pct INTEGER NOT NULL CHECK(discount_pct BETWEEN 0 AND 100)
);

