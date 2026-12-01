
-- RENTORA CAR RENTAL MANAGEMENT SYSTEM
-- DBMS SQL QUERIES
-- Total: 30 Queries

-- ==========================================
-- BASIC SELECT QUERIES
-- ==========================================

-- 1. Display all cars
SELECT * FROM djangoapp_car;

-- 2. Display available cars
SELECT * FROM djangoapp_car
WHERE status = 'Available';

-- 3. Sort cars by rent in ascending order
SELECT * FROM djangoapp_car
ORDER BY rent_per_day ASC;

-- 4. Display unique car types
SELECT DISTINCT car_type
FROM djangoapp_car;

-- 5. Count total cars
SELECT COUNT(*) AS total_cars
FROM djangoapp_car;

-- ==========================================
-- AGGREGATE FUNCTIONS
-- ==========================================

-- 6. Calculate average rent
SELECT AVG(rent_per_day) AS average_rent
FROM djangoapp_car;

-- 7. Find highest rent
SELECT MAX(rent_per_day) AS highest_rent
FROM djangoapp_car;

-- 8. Find lowest rent
SELECT MIN(rent_per_day) AS lowest_rent
FROM djangoapp_car;

-- 9. Count cars by type
SELECT car_type, COUNT(*) AS total_cars
FROM djangoapp_car
GROUP BY car_type;

-- 10. GROUP BY with HAVING
SELECT car_type, COUNT(*) AS total_cars
FROM djangoapp_car
GROUP BY car_type
HAVING COUNT(*) > 1;

-- ==========================================
-- JOIN QUERIES
-- ==========================================

-- 11. INNER JOIN Booking and Customer
SELECT b.id, c.customer_name, b.pickup_date, b.return_date
FROM djangoapp_booking b
INNER JOIN djangoapp_customer c
ON b.customer_id = c.id;

-- 12. INNER JOIN Booking and Car
SELECT b.id, c.brand, c.model, b.pickup_date
FROM djangoapp_booking b
INNER JOIN djangoapp_car c
ON b.rented_car_id = c.id;

-- 13. Three-table JOIN: Booking, Customer and Car
SELECT b.id, c.customer_name, car.brand, car.model
FROM djangoapp_booking b
INNER JOIN djangoapp_customer c
ON b.customer_id = c.id
INNER JOIN djangoapp_car car
ON b.rented_car_id = car.id;

-- 14. LEFT JOIN Cars and Bookings
SELECT c.car_id, c.brand, c.model, b.id AS booking_id
FROM djangoapp_car c
LEFT JOIN djangoapp_booking b
ON c.id = b.rented_car_id;

-- 15. Branch and Car JOIN
SELECT br.branch_name, br.location, c.car_id, c.brand, c.model
FROM djangoapp_branch br
INNER JOIN djangoapp_car c
ON br.id = c.branch_id;

-- 16. Booking and Payment JOIN
SELECT b.id, c.customer_name, p.payment_id, p.amount,
       p.payment_status
FROM djangoapp_booking b
INNER JOIN djangoapp_customer c
ON b.customer_id = c.id
INNER JOIN djangoapp_payment p
ON b.id = p.booking_id;

-- 17. Booking, Customer and ExtraService JOIN
SELECT b.id, c.customer_name, e.service_name, bs.quantity
FROM djangoapp_bookingservice bs
INNER JOIN djangoapp_booking b
ON bs.booking_id = b.id
INNER JOIN djangoapp_customer c
ON b.customer_id = c.id
INNER JOIN djangoapp_extraservice e
ON bs.service_id = e.id;

-- ==========================================
-- SUBQUERIES
-- ==========================================

-- 18. Cars with rent greater than average rent
SELECT *
FROM djangoapp_car
WHERE rent_per_day > (
    SELECT AVG(rent_per_day)
    FROM djangoapp_car
);

-- 19. Find bookings without payments
SELECT b.id, c.customer_name
FROM djangoapp_booking b
INNER JOIN djangoapp_customer c
ON b.customer_id = c.id
WHERE b.id NOT IN (
    SELECT booking_id
    FROM djangoapp_payment
);

-- ==========================================
-- GROUP BY AND HAVING
-- ==========================================

-- 20. Total payments grouped by payment method
SELECT payment_method, SUM(amount) AS total_amount
FROM djangoapp_payment
GROUP BY payment_method;

-- 21. Payment methods with total amount greater than 1000
SELECT payment_method, SUM(amount) AS total_amount
FROM djangoapp_payment
GROUP BY payment_method
HAVING SUM(amount) > 1000;

-- 22. Count bookings for each car
SELECT rented_car_id, COUNT(*) AS total_bookings
FROM djangoapp_booking
GROUP BY rented_car_id;

-- 23. Count total customers
SELECT COUNT(*) AS total_customers
FROM djangoapp_customer;

-- ==========================================
-- ADDITIONAL SELECT QUERIES
-- ==========================================

-- 24. Display customers ordered by name
SELECT * FROM djangoapp_customer
ORDER BY customer_name ASC;

-- 25. Display completed payments
SELECT * FROM djangoapp_payment
WHERE payment_status = 'Completed';

-- 26. Display all extra services
SELECT * FROM djangoapp_extraservice
ORDER BY price DESC;

-- 27. Display bookings with their payment details
SELECT b.id, c.customer_name, p.payment_id, p.amount
FROM djangoapp_booking b
INNER JOIN djangoapp_customer c
ON b.customer_id = c.id
LEFT JOIN djangoapp_payment p
ON b.id = p.booking_id;

-- ==========================================
-- INSERT, UPDATE AND DELETE
-- SAFE DEMONSTRATION
-- Changes are rolled back at the end.
-- ==========================================

BEGIN TRANSACTION;

-- 28. INSERT a demonstration customer
INSERT INTO djangoapp_customer
(customer_id, customer_name, email, phone)
VALUES
('SQL_DEMO_20261201', 'SQL Demo Customer',
 'sqldemo@example.com', '9999999999');

-- 29. UPDATE the demonstration customer
UPDATE djangoapp_customer
SET customer_name = 'Updated SQL Demo Customer'
WHERE customer_id = 'SQL_DEMO_20261201';

-- 30. DELETE the demonstration customer
DELETE FROM djangoapp_customer
WHERE customer_id = 'SQL_DEMO_20261201';

-- Undo the demonstration changes
ROLLBACK;
