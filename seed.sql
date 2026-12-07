-- Small fictional dataset. Dates are relative to load time so the monthly
-- query always has current-month rows and the pending query has older rows.

INSERT INTO customers (id, full_name, email) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Tariro Moyo', 'tariro@example.test'),
    (2, 'Kundai Ndlovu', 'kundai@example.test'),
    (3, 'Rudo Chirwa', 'rudo@example.test'),
    (4, 'Tendai Dube', 'tendai@example.test');

INSERT INTO recipients (id, customer_id, full_name, account_reference)
OVERRIDING SYSTEM VALUE VALUES
    (1, 1, 'Nyasha Moyo', 'ZW-TEST-001'),
    (2, 1, 'Farai Moyo', 'ZW-TEST-002'),
    (3, 2, 'Tafadzwa Ndlovu', 'ZW-TEST-003'),
    (4, 3, 'Chipo Chirwa', 'ZW-TEST-004');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1, 1, 10.00, 2.00, 12.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '3 hours'),
    (1, 2, 50.00, 2.00, 52.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '2 days'),
    (1, 1, 100.00, 3.00, 103.00, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '5 days'),
    (1, 2, 66.67, 2.00, 68.67, 'CANCELLED', CURRENT_TIMESTAMP - INTERVAL '40 days'),
    (2, 3, 1000.00, 30.00, 1030.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '1 day'),
    (2, 3, 25.00, 2.00, 27.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '2 hours'),
    (2, 3, 80.00, 2.40, 82.40, 'PAID', CURRENT_TIMESTAMP - INTERVAL '12 days'),
    (3, 4, 200.00, 6.00, 206.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '20 minutes'),
    (3, 4, 10.00, 2.00, 12.00, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '45 days'),
    (3, 4, 75.00, 2.25, 77.25, 'PAID', CURRENT_TIMESTAMP - INTERVAL '4 days');

-- Keep explicitly assigned identity values in sync with the inserted rows.
SELECT setval(pg_get_serial_sequence('customers', 'id'), (SELECT MAX(id) FROM customers));
SELECT setval(pg_get_serial_sequence('recipients', 'id'), (SELECT MAX(id) FROM recipients));
