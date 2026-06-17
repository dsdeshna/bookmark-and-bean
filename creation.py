import mysql.connector
from mysql.connector import errorcode

def create_database():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            connection_timeout=30
        )
        cursor = conn.cursor(buffered=True)

        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS cafe_management")
        cursor.execute("USE cafe_management")

        # Create tables
        tables = [
            """
            CREATE TABLE IF NOT EXISTS Customers (
                customer_id VARCHAR(11) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                contact VARCHAR(15),
                email VARCHAR(100) UNIQUE,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL,
                membership_start_date DATE,
                loyalty_points DECIMAL(10,2) DEFAULT 0.00 NOT NULL,
                dob DATE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Staff (
                staff_id VARCHAR(5) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL,
                position VARCHAR(50)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Items (
                item_id VARCHAR(4) PRIMARY KEY,
                item_name VARCHAR(100) NOT NULL,
                item_price DECIMAL(10,2) NOT NULL,
                category VARCHAR(50)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Orders (
                order_id VARCHAR(5) PRIMARY KEY,
                customer_id VARCHAR(11),
                staff_id VARCHAR(5),
                item_id VARCHAR(4),
                order_date DATE NOT NULL,
                quantity INT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES Customers(customer_id) ON DELETE CASCADE,
                FOREIGN KEY (staff_id) REFERENCES Staff(staff_id) ON DELETE SET NULL,
                FOREIGN KEY (item_id) REFERENCES Items(item_id) ON DELETE RESTRICT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS TransactionTypes (
                type_id VARCHAR(4) PRIMARY KEY,
                type_name VARCHAR(50) NOT NULL UNIQUE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Transactions (
                transaction_id VARCHAR(5) PRIMARY KEY,
                customer_id VARCHAR(11),
                type_id VARCHAR(4),
                transaction_date DATE NOT NULL,
                points_added DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES Customers(customer_id) ON DELETE CASCADE,
                FOREIGN KEY (type_id) REFERENCES TransactionTypes(type_id) ON DELETE RESTRICT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS BookTitles (
                title_id VARCHAR(4) PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                author VARCHAR(100) NOT NULL,
                isbn VARCHAR(13) UNIQUE,
                genre VARCHAR(50),
                num_copies INT NOT NULL DEFAULT 0
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS BookCopies (
                copy_id VARCHAR(5) PRIMARY KEY,
                title_id VARCHAR(4),
                current_reader VARCHAR(11),
                FOREIGN KEY (title_id) REFERENCES BookTitles(title_id) ON DELETE CASCADE,
                FOREIGN KEY (current_reader) REFERENCES Customers(customer_id) ON DELETE SET NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS Artists (
                artist_id VARCHAR(4) PRIMARY KEY,
                artist_name VARCHAR(100) NOT NULL,
                contact VARCHAR(15),
                genre VARCHAR(50),
                notes TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS MusicEvents (
                event_id VARCHAR(4) PRIMARY KEY,
                artist_id VARCHAR(4),
                event_datetime DATETIME NOT NULL,
                event_duration INT NOT NULL,
                event_description VARCHAR(200),
                staff_id VARCHAR(5),
                FOREIGN KEY (artist_id) REFERENCES Artists(artist_id) ON DELETE CASCADE,
                FOREIGN KEY (staff_id) REFERENCES Staff(staff_id) ON DELETE SET NULL
            )
            """
        ]

        for table in tables:
            cursor.execute(table)
            conn.commit()

        # Create indexes
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_customer_email ON Customers(email)",
            "CREATE INDEX IF NOT EXISTS idx_customer_username ON Customers(username)",
            "CREATE INDEX IF NOT EXISTS idx_staff_username ON Staff(username)",
            "CREATE INDEX IF NOT EXISTS idx_order_date ON Orders(order_date)",
            "CREATE INDEX IF NOT EXISTS idx_transaction_date ON Transactions(transaction_date)",
            "CREATE INDEX IF NOT EXISTS idx_event_datetime ON MusicEvents(event_datetime)"
        ]
        for index in indexes:
            try:
                cursor.execute(index)
                conn.commit()
            except mysql.connector.Error:
                pass

        # Create triggers
        triggers = [
            (
                "DROP TRIGGER IF EXISTS order_insert_trigger",
                """
                CREATE TRIGGER order_insert_trigger
                BEFORE INSERT ON Orders
                FOR EACH ROW
                BEGIN
                    DECLARE item_price DECIMAL(10,2);
                    DECLARE points DECIMAL(10,2);
                    DECLARE trans_count INT;
                    DECLARE new_trans_id VARCHAR(5);
                    IF NEW.quantity <= 0 THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantity must be positive';
                    END IF;
                    SELECT i.item_price INTO item_price
                    FROM Items i
                    WHERE i.item_id = NEW.item_id
                    LIMIT 1;
                    SET points = item_price * NEW.quantity * 0.15;
                    UPDATE Customers
                    SET loyalty_points = COALESCE(loyalty_points, 0.00) + points
                    WHERE customer_id = NEW.customer_id;
                    IF points > 0 THEN
                        SELECT COUNT(*) INTO trans_count FROM Transactions;
                        SET new_trans_id = CONCAT('R', LPAD(trans_count + 1, 4, '0'));
                        INSERT INTO Transactions (transaction_id, customer_id, type_id, transaction_date, points_added)
                        VALUES (new_trans_id, NEW.customer_id, 'T001', CURDATE(), points);
                    END IF;
                END
                """
            ),
            (
                "DROP TRIGGER IF EXISTS book_borrow_trigger",
                """
                CREATE TRIGGER book_borrow_trigger
                AFTER UPDATE ON BookCopies
                FOR EACH ROW
                BEGIN
                    DECLARE trans_count INT;
                    DECLARE new_trans_id VARCHAR(5);
                    DECLARE points DECIMAL(10,2);
                    SET points = 1.00;
                    IF OLD.current_reader IS NULL AND NEW.current_reader IS NOT NULL THEN
                        UPDATE Customers
                        SET loyalty_points = COALESCE(loyalty_points, 0.00) + points
                        WHERE customer_id = NEW.current_reader;
                        SELECT COUNT(*) INTO trans_count FROM Transactions;
                        SET new_trans_id = CONCAT('R', LPAD(trans_count + 1, 4, '0'));
                        INSERT INTO Transactions (transaction_id, customer_id, type_id, transaction_date, points_added)
                        VALUES (new_trans_id, NEW.current_reader, 'T002', CURDATE(), points);
                        UPDATE BookTitles
                        SET num_copies = num_copies - 1
                        WHERE title_id = NEW.title_id;
                    END IF;
                END
                """
            ),
            (
                "DROP TRIGGER IF EXISTS book_return_trigger",
                """
                CREATE TRIGGER book_return_trigger
                AFTER UPDATE ON BookCopies
                FOR EACH ROW
                BEGIN
                    IF OLD.current_reader IS NOT NULL AND NEW.current_reader IS NULL THEN
                        UPDATE BookTitles
                        SET num_copies = num_copies + 1
                        WHERE title_id = OLD.title_id;
                    END IF;
                END
                """
            ),
            (
                "DROP TRIGGER IF EXISTS event_schedule_trigger",
                """
                CREATE TRIGGER event_schedule_trigger
                BEFORE INSERT ON MusicEvents
                FOR EACH ROW
                BEGIN
                    IF NEW.event_datetime < NOW() THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Event cannot be scheduled in the past';
                    END IF;
                    IF NEW.event_duration <= 0 THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Event duration must be positive';
                    END IF;
                END
                """
            ),
            (
                "DROP TRIGGER IF EXISTS item_price_trigger",
                """
                CREATE TRIGGER item_price_trigger
                BEFORE UPDATE ON Items
                FOR EACH ROW
                BEGIN
                    IF NEW.item_price < 0 THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Item price cannot be negative';
                    END IF;
                END
                """
            )
        ]

        for drop_sql, create_sql in triggers:
            cursor.execute(drop_sql)
            conn.commit()
            cursor.execute(create_sql)
            conn.commit()

        # Create stored procedures
        procedures = [
            (
                "DROP PROCEDURE IF EXISTS CustomerPkg_InsertCustomer",
                """
                CREATE PROCEDURE CustomerPkg_InsertCustomer(
                    IN p_customer_id VARCHAR(11),
                    IN p_name VARCHAR(100),
                    IN p_contact VARCHAR(15),
                    IN p_email VARCHAR(100),
                    IN p_username VARCHAR(50),
                    IN p_password VARCHAR(100),
                    IN p_membership_start_date DATE,
                    IN p_dob DATE
                )
                BEGIN
                    INSERT INTO Customers (customer_id, name, contact, email, username, password, membership_start_date, dob)
                    VALUES (p_customer_id, p_name, p_contact, p_email, p_username, p_password, p_membership_start_date, p_dob);
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS CustomerPkg_UpdateCustomer",
                """
                CREATE PROCEDURE CustomerPkg_UpdateCustomer(
                    IN p_customer_id VARCHAR(11),
                    IN p_name VARCHAR(100),
                    IN p_contact VARCHAR(15),
                    IN p_email VARCHAR(100),
                    IN p_username VARCHAR(50),
                    IN p_password VARCHAR(100),
                    IN p_dob DATE
                )
                BEGIN
                    UPDATE Customers
                    SET name = p_name,
                        contact = p_contact,
                        email = p_email,
                        username = p_username,
                        password = p_password,
                        dob = p_dob
                    WHERE customer_id = p_customer_id;
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS CustomerPkg_DeleteCustomer",
                """
                CREATE PROCEDURE CustomerPkg_DeleteCustomer(
                    IN p_customer_id VARCHAR(11)
                )
                BEGIN
                    DELETE FROM Customers WHERE customer_id = p_customer_id;
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS CustomerPkg_GetCustomerTransactions",
                """
                CREATE PROCEDURE CustomerPkg_GetCustomerTransactions(
                    IN p_customer_id VARCHAR(11)
                )
                BEGIN
                    SELECT t.transaction_id, tt.type_name, t.transaction_date, t.points_added
                    FROM Transactions t
                    JOIN TransactionTypes tt ON t.type_id = tt.type_id
                    WHERE t.customer_id = p_customer_id;
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS StaffPkg_InsertStaff",
                """
                CREATE PROCEDURE StaffPkg_InsertStaff(
                    IN p_staff_id VARCHAR(5),
                    IN p_name VARCHAR(100),
                    IN p_email VARCHAR(100),
                    IN p_username VARCHAR(50),
                    IN p_password VARCHAR(100),
                    IN p_position VARCHAR(50)
                )
                BEGIN
                    INSERT INTO Staff (staff_id, name, email, username, password, position)
                    VALUES (p_staff_id, p_name, p_email, p_username, p_password, p_position);
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS ItemPkg_InsertItem",
                """
                CREATE PROCEDURE ItemPkg_InsertItem(
                    IN p_item_id VARCHAR(4),
                    IN p_item_name VARCHAR(100),
                    IN p_item_price DECIMAL(10,2),
                    IN p_category VARCHAR(50)
                )
                BEGIN
                    IF p_item_price < 0 THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Item price cannot be negative';
                    END IF;
                    INSERT INTO Items (item_id, item_name, item_price, category)
                    VALUES (p_item_id, p_item_name, p_item_price, p_category);
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS TransactionTypePkg_InsertTransactionType",
                """
                CREATE PROCEDURE TransactionTypePkg_InsertTransactionType(
                    IN p_type_id VARCHAR(4),
                    IN p_type_name VARCHAR(50)
                )
                BEGIN
                    INSERT INTO TransactionTypes (type_id, type_name)
                    VALUES (p_type_id, p_type_name);
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS BookTitlePkg_InsertBookTitle",
                """
                CREATE PROCEDURE BookTitlePkg_InsertBookTitle(
                    IN p_title_id VARCHAR(4),
                    IN p_title VARCHAR(200),
                    IN p_author VARCHAR(100),
                    IN p_isbn VARCHAR(13),
                    IN p_genre VARCHAR(50),
                    IN p_num_copies INT
                )
                BEGIN
                    INSERT INTO BookTitles (title_id, title, author, isbn, genre, num_copies)
                    VALUES (p_title_id, p_title, p_author, p_isbn, p_genre, p_num_copies);
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS BookCopyPkg_InsertBookCopy",
                """
                CREATE PROCEDURE BookCopyPkg_InsertBookCopy(
                    IN p_copy_id VARCHAR(5),
                    IN p_title_id VARCHAR(4),
                    IN p_current_reader VARCHAR(11)
                )
                BEGIN
                    INSERT INTO BookCopies (copy_id, title_id, current_reader)
                    VALUES (p_copy_id, p_title_id, p_current_reader);
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS ArtistPkg_InsertArtist",
                """
                CREATE PROCEDURE ArtistPkg_InsertArtist(
                    IN p_artist_id VARCHAR(4),
                    IN p_artist_name VARCHAR(100),
                    IN p_contact VARCHAR(15),
                    IN p_genre VARCHAR(50),
                    IN p_notes TEXT
                )
                BEGIN
                    INSERT INTO Artists (artist_id, artist_name, contact, genre, notes)
                    VALUES (p_artist_id, p_artist_name, p_contact, p_genre, p_notes);
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS OrderPkg_PlaceOrder",
                """
                CREATE PROCEDURE OrderPkg_PlaceOrder(
                    IN p_customer_id VARCHAR(11),
                    IN p_staff_id VARCHAR(5),
                    IN p_item_id VARCHAR(4),
                    IN p_quantity INT
                )
                BEGIN
                    DECLARE v_order_id VARCHAR(5);
                    IF p_quantity <= 0 THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantity must be positive';
                    END IF;
                    SET v_order_id = CONCAT('O', LPAD((SELECT COUNT(*) + 1 FROM Orders), 4, '0'));
                    INSERT INTO Orders (
                        order_id, customer_id, staff_id, item_id, order_date, quantity
                    )
                    VALUES (
                        v_order_id, p_customer_id, p_staff_id, p_item_id, CURDATE(), p_quantity
                    );
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS BookPkg_BorrowBook",
                """
                CREATE PROCEDURE BookPkg_BorrowBook(
                    IN p_copy_id VARCHAR(5),
                    IN p_customer_id VARCHAR(11)
                )
                BEGIN
                    DECLARE v_current_reader VARCHAR(11);
                    DECLARE v_title_id VARCHAR(4);
                    DECLARE v_num_copies INT;
                    SELECT current_reader, title_id INTO v_current_reader, v_title_id
                    FROM BookCopies
                    WHERE copy_id = p_copy_id FOR UPDATE;
                    IF v_current_reader IS NOT NULL THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Book copy is already borrowed';
                    END IF;
                    SELECT num_copies INTO v_num_copies
                    FROM BookTitles
                    WHERE title_id = v_title_id;
                    IF v_num_copies <= 0 THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'No copies available';
                    END IF;
                    UPDATE BookCopies
                    SET current_reader = p_customer_id
                    WHERE copy_id = p_copy_id;
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS BookPkg_ReturnBook",
                """
                CREATE PROCEDURE BookPkg_ReturnBook(
                    IN p_copy_id VARCHAR(5)
                )
                BEGIN
                    DECLARE v_current_reader VARCHAR(11);
                    SELECT current_reader INTO v_current_reader
                    FROM BookCopies
                    WHERE copy_id = p_copy_id FOR UPDATE;
                    IF v_current_reader IS NULL THEN
                        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Book is not currently borrowed';
                    END IF;
                    UPDATE BookCopies
                    SET current_reader = NULL
                    WHERE copy_id = p_copy_id;
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS EventPkg_ScheduleEvent",
                """
                CREATE PROCEDURE EventPkg_ScheduleEvent(
                    IN p_artist_id VARCHAR(4),
                    IN p_event_datetime DATETIME,
                    IN p_event_duration INT,
                    IN p_event_description VARCHAR(200),
                    IN p_staff_id VARCHAR(5)
                )
                BEGIN
                    DECLARE v_event_id VARCHAR(4);
                    SET v_event_id = CONCAT('E', LPAD((SELECT COUNT(*) + 1 FROM MusicEvents), 3, '0'));
                    INSERT INTO MusicEvents (
                        event_id, artist_id, event_datetime, event_duration, event_description, staff_id
                    )
                    VALUES (
                        v_event_id, p_artist_id, p_event_datetime, p_event_duration, p_event_description, p_staff_id
                    );
                END
                """
            ),
            (
                "DROP PROCEDURE IF EXISTS EventPkg_GetUpcomingEvents",
                """
                CREATE PROCEDURE EventPkg_GetUpcomingEvents(
                    IN p_days_ahead INT
                )
                BEGIN
                    SELECT me.event_id, a.artist_name, me.event_datetime, me.event_description
                    FROM MusicEvents me
                    JOIN Artists a ON me.artist_id = a.artist_id
                    WHERE me.event_datetime >= NOW()
                    AND me.event_datetime <= DATE_ADD(NOW(), INTERVAL p_days_ahead DAY);
                END
                """
            )
        ]

        for drop_sql, create_sql in procedures:
            cursor.execute(drop_sql)
            conn.commit()
            cursor.close()
            cursor = conn.cursor(buffered=True)
            cursor.execute(create_sql)
            conn.commit()
            cursor.close()
            cursor = conn.cursor(buffered=True)

        print("Database, tables, indexes, triggers, and procedures created successfully.")

    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Access denied: Check username or password.")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("Database does not exist.")
        else:
            print(f"Error: {err}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
            print("Database connection closed.")

if __name__ == "__main__":
    create_database()