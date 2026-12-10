-- ==========================================
-- 1. INSERT 20 BOOKS
-- ==========================================
INSERT INTO books (id, title, author, isbn, published_year) VALUES
(1, 'The Pragmatic Programmer', 'Andrew Hunt', '9780135957059', 2019),
(2, 'Clean Code', 'Robert C. Martin', '9780132350884', 2008),
(3, 'Designing Data-Intensive Applications', 'Martin Kleppmann', '9781449373320', 2017),
(4, 'Introduction to Algorithms', 'Thomas H. Cormen', '9780262046305', 2022),
(5, 'Python Crash Course', 'Eric Matthes', '9781718502703', 2023),
(6, 'Fluent Python', 'Luciano Ramalho', '9781492056355', 2022),
(7, 'Database Internals', 'Alex Petrov', '9781492040347', 2019),
(8, 'System Design Interview', 'Alex Xu', '9781736049112', 2020),
(9, 'Effective Python', 'Brett Slatkin', '9780134853987', 2019),
(10, 'The Phoenix Project', 'Gene Kim', '9781942788294', 2018),
(11, 'Refactoring', 'Martin Fowler', '9780134757599', 2018),
(12, 'Head First Design Patterns', 'Eric Freeman', '9781492078005', 2020),
(13, 'Structure and Interpretation of Computer Programs', 'Harold Abelson', '9780262510875', 1996),
(14, 'Computer Networking: A Top-Down Approach', 'James Kurose', '9780136681557', 2020),
(15, 'Operating System Concepts', 'Abraham Silberschatz', '9781119800361', 2021),
(16, 'Deep Learning', 'Ian Goodfellow', '9780262035613', 2016),
(17, 'Hands-On Machine Learning', 'Aurelien Geron', '9781098125974', 2022),
(18, 'Kafka: The Definitive Guide', 'Gwen Shapira', '9781492043089', 2021),
(19, 'Building Microservices', 'Sam Newman', '9781492034025', 2021),
(20, 'Atomic Habits', 'James Clear', '9780735211292', 2018);

-- ==========================================
-- 2. INSERT 10 MEMBERS
-- ==========================================
INSERT INTO members (id, name, email, join_date) VALUES
(1, 'Aarav Sharma', 'aarav.sharma@example.com', '2025-01-10'),
(2, 'Priya Patel', 'priya.patel@example.com', '2025-01-18'),
(3, 'Rohan Verma', 'rohan.verma@example.com', '2025-02-05'),
(4, 'Ananya Reddy', 'ananya.reddy@example.com', '2025-02-14'),
(5, 'Vikram Nair', 'vikram.nair@example.com', '2025-03-01'),
(6, 'Sneha Iyer', 'sneha.iyer@example.com', '2025-03-19'),
(7, 'Karthik Menon', 'karthik.menon@example.com', '2025-04-04'),
(8, 'Meera Joshi', 'meera.joshi@example.com', '2025-04-22'),
(9, 'Aditya Kulkarni', 'aditya.kulkarni@example.com', '2025-05-09'),
(10, 'Divya Rao', 'divya.rao@example.com', '2025-05-25');

-- ==========================================
-- 3. INSERT 25 LOANS
-- (NULL return_date = currently borrowed)
-- ==========================================
INSERT INTO loans (id, book_id, member_id, loan_date, return_date) VALUES
(1, 1, 1, '2025-06-01', '2025-06-15'),
(2, 2, 2, '2025-06-03', '2025-06-18'),
(3, 3, 3, '2025-06-05', '2025-06-20'),
(4, 4, 4, '2025-06-07', '2025-06-21'),
(5, 5, 5, '2025-06-10', '2025-06-24'),
(6, 6, 6, '2025-06-12', '2025-06-27'),
(7, 7, 7, '2025-06-15', '2025-06-30'),
(8, 8, 8, '2025-06-18', '2025-07-02'),
(9, 9, 9, '2025-06-20', '2025-07-05'),
(10, 10, 10, '2025-06-22', '2025-07-06'),
(11, 11, 1, '2025-07-01', '2025-07-14'),
(12, 12, 2, '2025-07-03', '2025-07-17'),
(13, 13, 3, '2025-07-05', '2025-07-19'),
(14, 14, 4, '2025-07-08', '2025-07-22'),
(15, 15, 5, '2025-07-10', '2025-07-25'),
(16, 16, 6, '2025-07-12', '2025-07-26'),
(17, 17, 7, '2025-07-14', '2025-07-28'),
(18, 18, 8, '2025-07-16', '2025-07-30'),
(19, 19, 9, '2025-07-18', '2025-08-01'),
(20, 20, 10, '2025-07-20', '2025-08-04'),
(21, 1, 3, '2025-08-05', NULL),
(22, 3, 5, '2025-08-07', NULL),
(23, 8, 2, '2025-08-09', NULL),
(24, 18, 1, '2025-08-11', NULL),
(25, 20, 4, '2025-08-12', NULL);
