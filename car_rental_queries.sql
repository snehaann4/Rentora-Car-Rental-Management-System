
-- CAR RENTAL MANAGEMENT SYSTEM
-- SQL QUERIES

-- 1. Display all cars
SELECT * FROM djangoapp_car;

-- 2. Available cars
SELECT * FROM djangoapp_car
WHERE status = 'Available';

-- 3. Sort cars by rent
SELECT * FROM djangoapp_car
ORDER BY rent_per_day ASC;

-- 4. Unique car types
SELECT DISTINCT car_type FROM djangoapp_car;

-- 5. Count total cars
SELECT COUNT(*) AS total_cars
FROM djangoapp_car;

-- 6. Average rent
SELECT AVG(rent_per_day) AS average_rent
FROM djangoapp_car;

-- 7. Highest rent
SELECT MAX(rent_per_day) AS highest_rent
FROM djangoapp_car;

-- 8. Count cars by type
SELECT car_type, COUNT(*) AS total_cars
FROM djangoapp_car
GROUP BY car_type;

-- 9. GROUP BY with HAVING
SELECT car_type, COUNT(*) AS total_cars
FROM djangoapp_car
GROUP BY car_type
HAVING COUNT(*) > 1;

-- 10. INNER JOIN Booking and Car
SELECT b.id, b.customer_name, b.car_id, c.brand, c.model
FROM djangoapp_booking b
INNER JOIN djangoapp_car c
ON b.rented_car_id = c.id;

-- 11. Three-table JOIN
SELECT b.id, c.customer_name, car.brand, car.model
FROM djangoapp_booking b
INNER JOIN djangoapp_customer c ON b.customer_id = c.id
INNER JOIN djangoapp_car car ON b.rented_car_id = car.id;

-- 12. LEFT JOIN
SELECT c.car_id, c.brand, b.customer_name
FROM djangoapp_car c
LEFT JOIN djangoapp_booking b
ON c.id = b.rented_car_id;

-- 13. Subquery
SELECT *
FROM djangoapp_car
WHERE rent_per_day > (
    SELECT AVG(rent_per_day)
    FROM djangoapp_car
);

-- 17. Branch and Car JOIN
SELECT b.branch_name, b.location, c.car_id, c.brand, c.model
FROM djangoapp_branch b
INNER JOIN djangoapp_car c ON b.id = c.branch_id;

-- 18. Customer and Booking JOIN
SELECT c.customer_id, c.customer_name, b.id, b.car_id
FROM djangoapp_customer c
INNER JOIN djangoapp_booking b ON c.id = b.customer_id;

-- 19. Booking and Payment JOIN
SELECT b.id, b.customer_name, p.payment_id, p.amount
FROM djangoapp_booking b
INNER JOIN djangoapp_payment p ON b.id = p.booking_id;

-- 20. Booking and ExtraService JOIN
SELECT b.id, b.customer_name, e.service_name, bs.quantity
FROM djangoapp_bookingservice bs
INNER JOIN djangoapp_booking b ON bs.booking_id = b.id
INNER JOIN djangoapp_extraservice e ON bs.service_id = e.id;

-- 21. Payments grouped by method
SELECT payment_method, SUM(amount) AS total_amount
FROM djangoapp_payment
GROUP BY payment_method;

-- 22. HAVING with payments
SELECT payment_method, SUM(amount) AS total_amount
FROM djangoapp_payment
GROUP BY payment_method
HAVING SUM(amount) > 1000;

-- 23. Count bookings per car
SELECT rented_car_id, COUNT(*) AS total_bookings
FROM djangoapp_booking
WHERE rented_car_id IS NOT NULL
GROUP BY rented_car_id;

-- 24. LEFT JOIN bookings and payments
SELECT b.id, b.customer_name, p.payment_id, p.amount
FROM djangoapp_booking b
LEFT JOIN djangoapp_payment p ON b.id = p.booking_id;

-- 25. Find bookings without payments
SELECT b.id, b.customer_name
FROM djangoapp_booking b
LEFT JOIN djangoapp_payment p ON b.id = p.booking_id
WHERE p.id IS NULL;

-- 26. Lowest car rent
SELECT MIN(rent_per_day) AS lowest_rent
FROM djangoapp_car;

-- 27. Count customers
SELECT COUNT(*) AS total_customers
FROM djangoapp_customer;
