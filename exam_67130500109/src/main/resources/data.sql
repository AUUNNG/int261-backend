-- Fictional exam fixture. Run only after schema.sql in the exam profile.
INSERT INTO customers (id, name, email, phone, address)
VALUES (1, 'Customer 01', 'customer01@example.test', '0800000001', '1 ถนนตัวอย่าง กรุงเทพฯ'),
       (2, 'Customer 02', 'customer02@example.test', '0800000002', '2 ถนนตัวอย่าง กรุงเทพฯ'),
       (3, 'Customer 03', 'customer03@example.test', '0800000003', NULL),
       (4, 'Customer 04', 'customer04@example.test', '0800000004', '4 ถนนตัวอย่าง กรุงเทพฯ'),
       (5, 'Customer 05', 'customer05@example.test', '0800000005', '5 ถนนตัวอย่าง กรุงเทพฯ'),
       (6, 'Customer 06', 'customer06@example.test', '0800000006', NULL),
       (7, 'Customer 07', 'customer07@example.test', '0800000007', '7 ถนนตัวอย่าง กรุงเทพฯ'),
       (8, 'Customer 08', 'customer08@example.test', '0800000008', '8 ถนนตัวอย่าง กรุงเทพฯ'),
       (9, 'Customer 09', 'customer09@example.test', '0800000009', NULL),
       (10, 'Customer 10', 'customer10@example.test', '0800000010', '10 ถนนตัวอย่าง กรุงเทพฯ'),
       (11, 'Customer 11', 'customer11@example.test', '0800000011', '11 ถนนตัวอย่าง กรุงเทพฯ'),
       (12, 'Customer 12', 'customer12@example.test', '0800000012', NULL),
       (13, 'Customer 13', 'customer13@example.test', '0800000013', '13 ถนนตัวอย่าง กรุงเทพฯ'),
       (14, 'Customer 14', 'customer14@example.test', '0800000014', '14 ถนนตัวอย่าง กรุงเทพฯ'),
       (15, 'Customer 15', 'customer15@example.test', '0800000015', NULL),
       (16, 'Customer 16', 'customer16@example.test', '0800000016', '16 ถนนตัวอย่าง กรุงเทพฯ'),
       (17, 'Customer 17', 'customer17@example.test', '0800000017', '17 ถนนตัวอย่าง กรุงเทพฯ'),
       (18, 'Customer 18', 'customer18@example.test', '0800000018', NULL),
       (19, 'Customer 19', 'customer19@example.test', '0800000019', '19 ถนนตัวอย่าง กรุงเทพฯ'),
       (20, 'Customer 20', 'customer20@example.test', '0800000020', '20 ถนนตัวอย่าง กรุงเทพฯ'),
       (21, 'Customer 21', 'customer21@example.test', '0800000021', NULL),
       (22, 'Customer 22', 'customer22@example.test', '0800000022', '22 ถนนตัวอย่าง กรุงเทพฯ'),
       (23, 'Customer 23', 'customer23@example.test', '0800000023', '23 ถนนตัวอย่าง กรุงเทพฯ'),
       (24, 'Customer 24', 'customer24@example.test', '0800000024', NULL),
       (25, 'Customer 25', 'customer25@example.test', '0800000025', '25 ถนนตัวอย่าง กรุงเทพฯ'),
       (26, 'Customer 26', 'customer26@example.test', '0800000026', '26 ถนนตัวอย่าง กรุงเทพฯ'),
       (27, 'Customer 27', 'customer27@example.test', '0800000027', NULL),
       (28, 'Customer 28', 'customer28@example.test', '0800000028', '28 ถนนตัวอย่าง กรุงเทพฯ'),
       (29, 'Customer 29', 'customer29@example.test', '0800000029', '29 ถนนตัวอย่าง กรุงเทพฯ'),
       (30, 'Customer 30', 'customer30@example.test', '0800000030', NULL);
INSERT INTO products (id, sku, name, brand, unit_price, active)
VALUES (1, 'PHONE-001', 'Demo Mobile 01', 'Samsung', 19990.0, TRUE),
       (2, 'PHONE-002', 'Demo Mobile 02', 'Xiaomi', 12990.5, TRUE),
       (3, 'PHONE-003', 'Demo Mobile 03', 'OPPO', 7990.25, TRUE),
       (4, 'PHONE-004', 'Demo Mobile 04', 'Apple', 4990.1, TRUE),
       (5, 'PHONE-005', 'Demo Mobile 05', 'Samsung', 89990.99, TRUE),
       (6, 'PHONE-006', 'Demo Mobile 06', 'Xiaomi', 999.99, TRUE),
       (7, 'PHONE-007', 'Demo Mobile 07', 'OPPO', 2990.05, TRUE),
       (8, 'PHONE-008', 'Demo Mobile 08', 'Apple', 0.1, TRUE),
       (9, 'PHONE-009', 'Demo Mobile 09', 'Samsung', 15990.75, TRUE),
       (10, 'PHONE-010', 'Demo Mobile 10', 'Xiaomi', 3490.2, TRUE),
       (11, 'PHONE-011', 'Demo Mobile 11', 'OPPO', 18990.0, FALSE),
       (12, 'PHONE-012', 'Demo Mobile 12', 'Apple', 22990.0, FALSE);
INSERT INTO shop_orders (id, customer_id, total)
VALUES (1, 1, 55960.5),
       (2, 1, 48951.7),
       (3, 2, 187972.23),
       (4, 2, 11980.18),
       (5, 3, 275953.07),
       (6, 4, 1000.19);
INSERT INTO order_details (id, order_id, product_id, quantity, unit_price)
VALUES (1, 1, 1, 2, 19990.0),
       (2, 1, 3, 2, 7990.25),
       (3, 2, 2, 3, 12990.5),
       (4, 2, 4, 2, 4990.1),
       (5, 3, 3, 1, 7990.25),
       (6, 3, 5, 2, 89990.99),
       (7, 4, 4, 2, 4990.1),
       (8, 4, 6, 2, 999.99),
       (9, 5, 5, 3, 89990.99),
       (10, 5, 7, 2, 2990.05),
       (11, 6, 6, 1, 999.99),
       (12, 6, 8, 2, 0.1);
ALTER TABLE customers
    ALTER COLUMN id RESTART WITH 31;
ALTER TABLE products
    ALTER COLUMN id RESTART WITH 13;
ALTER TABLE shop_orders
    ALTER COLUMN id RESTART WITH 7;
ALTER TABLE order_details
    ALTER COLUMN id RESTART WITH 13;

-- exam-ref: fd7f8d376105268d
