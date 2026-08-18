const fs = require('fs');

// We don't have a built-in fixed seed random in standard JS easily,
// but since all logic uses modulo and fixed arrays, it is deterministic anyway!

// Generate categories (12)
let categories = [];
categories.push([1, "Elektronika", "NULL"]);
categories.push([2, "Meiset texnikasi", "NULL"]);
categories.push([3, "Telefon", 1]);
categories.push([4, "Komputer", 1]);
categories.push([5, "Metbex", 2]);
categories.push([6, "Aksesuar", 3]); // Level 3
categories.push([7, "Smartfon", 3]); // Level 3
categories.push([8, "Noutbuk", 4]); // Level 3
categories.push([9, "Masaustu", 4]); // Level 3
categories.push([10, "Blandr", 5]); // Level 3
categories.push([11, "Paltaryuyan", 2]);
categories.push([12, "Ehtiyat hisse", 11]); // Level 3

// Generate customers (50)
const first_names = ["Elvin", "Nermin", "Vusal", "Aysel", "Tural", "Sevinj", "Kamran", "Leyla", "Orxan", "Gunel"];
const last_names = ["Memmedov", "Eliyeva", "Hesenov", "Huseynova", "Quliyev", "Abbasova", "Rzayev", "Suleymanova", "Ismayilov", "Ceferova"];
const cities = ["Baki", "Gence", "Sumqayit", "Seki", "Lenkeran", "Mingecevir"];

let customers = [];
for (let i = 1; i <= 50; i++) {
    let fn = first_names[i % 10];
    let ln = last_names[Math.floor(i / 10) % 10];
    let full_name = `${fn} ${ln}`;
    let email = `user${i}@example.com`;
    if (i === 15 || i === 25) { // 2 uppercase emails
        email = email.toUpperCase();
    }
    
    let phone = `+99450${1000000 + i}`;
    if (i <= 10) { // 10 phone NULL
        phone = "NULL";
    } else {
        phone = `'${phone}'`;
    }
        
    let city = cities[i % 6];
    let is_active = (i >= 47 && i <= 50) ? "false" : "true"; // 4 inactive
    
    customers.push([i, full_name, email, phone, city, is_active]);
}

// Generate employees (20)
let employees = [];
employees.push([1, "Cavid Qasimov", "NULL", "Rəhbərlik", 5000]); // CEO
employees.push([2, "Ramin Quliyev", 1, "IT", 3000]);
employees.push([3, "Aydin Hesenov", 1, "Satis", 2500]);
employees.push([4, "Zehra Eliyeva", 1, "Maliyye", 2000]);

for (let i = 5; i <= 20; i++) {
    let salary = 1000 + (i * 50);
    if (i === 18 || i === 19) { // 2 salary NULL
        salary = "NULL";
    }
        
    if (i <= 8) {
        employees.push([i, `Isci ${i}`, 2, "IT", salary]);
    } else if (i <= 14) {
        employees.push([i, `Isci ${i}`, 3, "Satis", salary]);
    } else {
        employees.push([i, `Isci ${i}`, 4, "Anbar", salary]);
    }
}

// Generate products (60)
let products = [];
for (let i = 1; i <= 60; i++) {
    let name = `Məhsul ${i}`;
    let cat_id = (i % 12) + 1;
    let price = 10.0 + (i * 2.5);
    let stock = 100 - i;
    if (i <= 5) { // 5 stock 0
        stock = 0;
    }
        
    let attr = {"reng": (i % 2 === 0) ? "qara" : "ag", "zemanet_ay": (i % 3 === 0) ? 12 : 24, "ceki_qram": i * 10};
    let attr_json = JSON.stringify(attr).replace(/'/g, "''");
    products.push([i, name, cat_id, price.toFixed(2), stock, `'${attr_json}'`]);
}

// 8 customers with NO orders (e.g. 43-50)
let active_customers_for_orders = [];
for(let i=1; i<=42; i++) active_customers_for_orders.push(i);

// Generate orders (200)
let orders = [];
let statuses = ['new', 'paid', 'shipped', 'delivered', 'cancelled'];

for (let i = 1; i <= 200; i++) {
    let cust_id = active_customers_for_orders[i % 42];
    let days_to_add = i * 3;
    if (days_to_add > 900) days_to_add = i % 900;
    
    let base_date = new Date("2024-01-01T00:00:00Z");
    base_date.setUTCDate(base_date.getUTCDate() + days_to_add);
    
    let end_date = new Date("2026-06-30T00:00:00Z");
    if (base_date > end_date) {
        base_date = end_date;
    }
    
    let odate = base_date.toISOString().split('T')[0];
    let status = statuses[i % 5];
    let shipping_city = `'${cities[i % 6]}'`;
    if (i <= 15) { // 15 shipping city NULL
        shipping_city = "NULL";
    }
        
    orders.push({'id': i, 'cust_id': cust_id, 'date': odate, 'status': status, 'city': shipping_city, 'total': 0});
}

// Generate order_items (500)
let order_items = [];
let item_id = 1;
for (let order of orders) {
    let num_items = (order.id % 4) + 1; // 1 to 4 items per order
    for (let k = 0; k < num_items; k++) {
        if (item_id > 500) break;
        
        let prod_id = (item_id % 60) + 1;
        let qty = (item_id % 3) + 1;
        let unit_price = parseFloat(products[prod_id - 1][3]);
        
        // 20 items with different unit_price (discount)
        if (item_id <= 20) {
            unit_price = Math.round(unit_price * 0.9 * 100) / 100;
        }
            
        order_items.push([item_id, order.id, prod_id, qty, unit_price.toFixed(2)]);
        order.total += qty * unit_price;
        item_id++;
    }
}

// Generate payments (185)
let payments = [];
let orders_to_pay = orders.slice(30); // leave first 30 orders unpaid
let pay_id = 1;
let methods = ['card', 'cash', 'transfer'];

let split_count = 0;
for (let order of orders_to_pay) {
    let method = methods[pay_id % 3];
    let status = 'completed';
    if (pay_id <= 3) { // 3 failed payments
        status = 'failed';
    }
        
    if (split_count < 15) { // split payment
        let amount1 = Math.round((order.total / 2) * 100) / 100;
        let amount2 = Math.round((order.total - amount1) * 100) / 100;
        payments.push([pay_id, order.id, method, amount1.toFixed(2), status]);
        pay_id++;
        payments.push([pay_id, order.id, method, amount2.toFixed(2), status]);
        pay_id++;
        split_count++;
    } else {
        payments.push([pay_id, order.id, method, order.total.toFixed(2), status]);
        pay_id++;
    }
}

// Generate reviews (120)
let active_products_for_reviews = [];
for(let i=1; i<=48; i++) active_products_for_reviews.push(i);

let reviews = [];
for (let i = 1; i <= 120; i++) {
    let prod_id = active_products_for_reviews[i % 48];
    let cust_id = active_customers_for_orders[i % 42];
    let rating = (i % 5) + 1;
    let comment = `'Yaxşı məhsuldur ${i}'`;
    if (i <= 8) { // 8 comment NULL
        comment = "NULL";
    }
        
    reviews.push([i, prod_id, cust_id, rating, comment]);
}

// Build SQL string
let sql = "-- 02-seed.sql\n\n";

sql += "INSERT INTO categories (id, name, parent_id) VALUES\n";
sql += categories.map(c => `(${c[0]}, '${c[1]}', ${c[2]})`).join(",\n") + ";\n\n";

sql += "INSERT INTO customers (id, full_name, email, phone, city, is_active) VALUES\n";
sql += customers.map(c => `(${c[0]}, '${c[1]}', '${c[2]}', ${c[3]}, '${c[4]}', ${c[5]})`).join(",\n") + ";\n\n";

sql += "INSERT INTO employees (id, full_name, manager_id, department, salary, hired_at) VALUES\n";
sql += employees.map(c => `(${c[0]}, '${c[1]}', ${c[2]}, '${c[3]}', ${c[4]}, '2024-01-01')`).join(",\n") + ";\n\n";

sql += "INSERT INTO products (id, name, category_id, price, stock, attributes) VALUES\n";
sql += products.map(c => `(${c[0]}, '${c[1]}', ${c[2]}, ${c[3]}, ${c[4]}, ${c[5]})`).join(",\n") + ";\n\n";

sql += "INSERT INTO orders (id, customer_id, order_date, status, total_amount, shipping_city) VALUES\n";
sql += orders.map(o => `(${o.id}, ${o.cust_id}, '${o.date}', '${o.status}', ${o.total.toFixed(2)}, ${o.city})`).join(",\n") + ";\n\n";

sql += "INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES\n";
sql += order_items.map(c => `(${c[0]}, ${c[1]}, ${c[2]}, ${c[3]}, ${c[4]})`).join(",\n") + ";\n\n";

sql += "INSERT INTO payments (id, order_id, method, amount, status) VALUES\n";
sql += payments.map(c => `(${c[0]}, ${c[1]}, '${c[2]}', ${c[3]}, '${c[4]}')`).join(",\n") + ";\n\n";

sql += "INSERT INTO reviews (id, product_id, customer_id, rating, comment) VALUES\n";
sql += reviews.map(c => `(${c[0]}, ${c[1]}, ${c[2]}, ${c[3]}, ${c[4]})`).join(",\n") + ";\n\n";

sql += "-- Set sequences\n";
const tables = ['categories', 'customers', 'employees', 'products', 'orders', 'order_items', 'payments', 'reviews'];
for (let t of tables) {
    sql += `SELECT setval(pg_get_serial_sequence('${t}','id'), (SELECT MAX(id) FROM ${t}));\n`;
}

fs.writeFileSync("docker/init/02-seed.sql", sql, "utf-8");
