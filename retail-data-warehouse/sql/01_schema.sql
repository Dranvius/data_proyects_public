CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;
CREATE SCHEMA IF NOT EXISTS audit;

CREATE TABLE IF NOT EXISTS audit.etl_run (
 run_id uuid PRIMARY KEY, source_file text NOT NULL, started_at timestamptz NOT NULL DEFAULT now(),
 completed_at timestamptz, status text NOT NULL CHECK(status IN ('running','success','failed')),
 source_rows integer, accepted_rows integer, rejected_rows integer, warehouse_rows integer, details text
);
CREATE TABLE IF NOT EXISTS bronze.raw_record (
 run_id uuid NOT NULL REFERENCES audit.etl_run, source_file text NOT NULL, row_num integer NOT NULL,
 payload jsonb NOT NULL, PRIMARY KEY(run_id,source_file,row_num)
);
CREATE TABLE IF NOT EXISTS audit.rejected_order (
 run_id uuid NOT NULL REFERENCES audit.etl_run, row_num integer NOT NULL, reason text NOT NULL,
 payload jsonb NOT NULL, PRIMARY KEY(run_id,row_num)
);
CREATE TABLE IF NOT EXISTS silver.customers (customer_id text PRIMARY KEY, city text NOT NULL, segment text NOT NULL);
CREATE TABLE IF NOT EXISTS silver.products (product_id text PRIMARY KEY, product_name text NOT NULL, category text NOT NULL, unit_cost numeric(14,2) NOT NULL CHECK(unit_cost>=0));
CREATE TABLE IF NOT EXISTS silver.orders (
 order_id text NOT NULL, line_id integer NOT NULL CHECK(line_id>0), order_date date NOT NULL,
 customer_id text NOT NULL REFERENCES silver.customers, product_id text NOT NULL REFERENCES silver.products,
 quantity integer NOT NULL CHECK(quantity>0), unit_price numeric(14,2) NOT NULL CHECK(unit_price>=0),
 discount_pct numeric(5,2) NOT NULL CHECK(discount_pct BETWEEN 0 AND 100), channel text NOT NULL,
 unit_cost numeric(14,2) NOT NULL CHECK(unit_cost>=0), PRIMARY KEY(order_id,line_id)
);
CREATE TABLE IF NOT EXISTS gold.dim_customer (
 customer_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, customer_id text UNIQUE NOT NULL, city text NOT NULL, segment text NOT NULL
);
CREATE TABLE IF NOT EXISTS gold.dim_product (
 product_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, product_id text UNIQUE NOT NULL, product_name text NOT NULL, category text NOT NULL
);
CREATE TABLE IF NOT EXISTS gold.dim_date (
 date_key integer PRIMARY KEY, full_date date UNIQUE NOT NULL, year integer NOT NULL, month integer NOT NULL, quarter integer NOT NULL
);
CREATE TABLE IF NOT EXISTS gold.fact_sales (
 order_id text NOT NULL, line_id integer NOT NULL, date_key integer NOT NULL REFERENCES gold.dim_date,
 customer_key bigint NOT NULL REFERENCES gold.dim_customer, product_key bigint NOT NULL REFERENCES gold.dim_product,
 channel text NOT NULL, quantity integer NOT NULL CHECK(quantity>0), unit_price numeric(14,2) NOT NULL,
 unit_cost numeric(14,2) NOT NULL, discount_pct numeric(5,2) NOT NULL,
 net_sales numeric(16,2) NOT NULL, cogs numeric(16,2) NOT NULL, gross_profit numeric(16,2) NOT NULL,
 PRIMARY KEY(order_id,line_id), CHECK(net_sales>=0), CHECK(cogs>=0), CHECK(gross_profit=net_sales-cogs)
);
CREATE INDEX IF NOT EXISTS fact_sales_date_idx ON gold.fact_sales(date_key);
CREATE INDEX IF NOT EXISTS fact_sales_product_idx ON gold.fact_sales(product_key);
CREATE INDEX IF NOT EXISTS fact_sales_customer_idx ON gold.fact_sales(customer_key);

