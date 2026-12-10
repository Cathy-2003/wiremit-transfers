-- Sample data. Assumes empty tables (fresh database), so SERIAL ids start at 1.
-- Dates are relative to now(), so the queries show results whenever you run them.
-- All names, emails and phone numbers are fake.

INSERT INTO customers (full_name, email) VALUES
    ('Tendai Moyo',     'tendai.moyo@example.com'),      -- id 1
    ('Rudo Chikwanha',  'rudo.chikwanha@example.com'),   -- id 2
    ('Farai Ncube',     'farai.ncube@example.com'),      -- id 3
    ('Nyasha Dube',     'nyasha.dube@example.com');      -- id 4 (never sends a transfer)

INSERT INTO recipients (customer_id, full_name, phone) VALUES
    (1, 'Grace Moyo',        '+263770000001'),   -- id 1
    (1, 'Blessing Sibanda',  '+263770000002'),   -- id 2
    (2, 'Tapiwa Chikwanha',  '+263770000003'),   -- id 3
    (3, 'Memory Ncube',      '+263770000004'),   -- id 4
    (2, 'Kudzai Mutasa',     '+263770000005');   -- id 5

-- fee = 3% of amount, minimum 2.00; total = amount + fee
INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    -- Last month (excluded from "this month" report)
    (1, 1,  100.00,  3.00,  103.00, 'PAID',      date_trunc('month', now()) - interval '10 days'),
    (1, 2,   50.00,  2.00,   52.00, 'PAID',      date_trunc('month', now()) - interval '3 days'),
    (3, 4,  800.00, 24.00,  824.00, 'PAID',      date_trunc('month', now()) - interval '1 day'),
    -- This month
    (1, 1,  250.00,  7.50,  257.50, 'PAID',      now() - interval '30 hours'),
    (1, 2,   66.67,  2.00,   68.67, 'PENDING',   now() - interval '3 hours'),
    (1, 1,   20.00,  2.00,   22.00, 'CANCELLED', now() - interval '5 hours'),
    (2, 3, 1000.00, 30.00, 1030.00, 'PAID',      now() - interval '2 days'),
    (2, 5,  400.00, 12.00,  412.00, 'FAILED',    now() - interval '1 day'),
    (2, 3,   75.00,  2.25,   77.25, 'PENDING',   now() - interval '2 hours'),
    (2, 5,   10.00,  2.00,   12.00, 'PENDING',   now() - interval '10 minutes'),
    (3, 4,  150.00,  4.50,  154.50, 'PAID',      now() - interval '4 days'),
    (3, 4,  500.00, 15.00,  515.00, 'PENDING',   now() - interval '26 hours');