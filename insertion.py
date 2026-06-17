import mysql.connector
from mysql.connector import errorcode
from datetime import datetime, timedelta

def get_db_connection():
    """Create a database connection."""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="cafe_management",
            connection_timeout=30
        )
        return conn
    except mysql.connector.Error as e:
        print(f"Connection error: {e}")
        return None

def insert_data():
    """Insert data into all tables."""
    conn = get_db_connection()
    if not conn:
        return
    cursor = conn.cursor(buffered=True)
    try:
        # Clear dependent tables first
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        tables = [
            "Orders", "Transactions", "MusicEvents", "BookCopies", "Artists",
            "BookTitles", "Items", "Customers", "Staff", "TransactionTypes"
        ]
        for table in tables:
            cursor.execute(f"DELETE FROM {table}")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conn.commit()
        print("Cleared all tables.")

        # TransactionTypes using TransactionTypePkg_InsertTransactionType
        transaction_types = [
            ("T001", "Order Points"),
            ("T002", "Book Borrow Points")
        ]
        for t in transaction_types:
            cursor.callproc("TransactionTypePkg_InsertTransactionType", t)
            conn.commit()
        print("Inserted transaction types.")

        # Staff using StaffPkg_InsertStaff
        staff = [
            ("S0001", "Emma Watson", "emma@cafe.com", "hermionegranger", "spellsandbooks7", "Barista"),
            ("S0002", "Tom Holland", "tom@cafe.com", "spideyholland", "webflinger99", "Manager"),
            ("S0003", "Zendaya Coleman", "zendaya@cafe.com", "mjzendaya", "dunechai42", "Chef"),
            ("S0004", "Chris Evans", "chris@cafe.com", "captainevans", "americasheild45", "Waiter"),
            ("S0005", "Scarlett Johansson", "scarlett@cafe.com", "blackwidowscar", "spykicks77", "Barista"),
            ("S0006", "Deshnaaaa", "deshna@cafe.com", "staff6", "one", "Barista")
        ]
        for s in staff:
            cursor.callproc("StaffPkg_InsertStaff", s)
            conn.commit()
        print("Inserted staff.")

        # Customers using CustomerPkg_InsertCustomer
        customers = [
            ("C0000000001", "Clary Fray", "5550000001", "clary@shadow.com", "runegirl", "shadowart15", "2025-01-01", "1991-05-27"),
            ("C0000000002", "Jace Herondale", "5550000002", "jace@shadow.com", "goldenshadow", "stelehunter9", "2025-01-01", "1990-01-18"),
            ("C0000000003", "Simon Lewis", "5550000003", "simon@shadow.com", "daylighter", "comicfreak22", "2025-01-01", "1991-09-12"),
            ("C0000000004", "Isabelle Lightwood", "5550000004", "isabelle@shadow.com", "izzylight", "whipqueen88", "2025-01-01", "1990-04-07"),
            ("C0000000005", "Alec Lightwood", "5550000005", "alec@shadow.com", "archeralec", "blueeyesarcher", "2025-01-01", "1989-09-12"),
            ("C0000000006", "Magnus Bane", "5550000006", "magnus@shadow.com", "highwarlock", "glittermagic400", None, "1600-12-08"),
            ("C0000000007", "Tessa Gray", "5550000007", "tessa@shadow.com", "shapeshifter", "clockworkangel3", "2025-01-01", "1862-03-15"),
            ("C0000000008", "Will Herondale", "5550000008", "will@shadow.com", "willdemon", "poetryblade17", "2025-01-01", "1860-12-30"),
            ("C0000000009", "Jem Carstairs", "5550000009", "jem@shadow.com", "silentshadow", "violinheart4", "2025-01-01", "1861-06-22"),
            ("C0000000010", "Emma Carstairs", "5550000010", "emma@shadow.com", "cortanagirl", "swordstar95", "2025-01-01", "1995-07-03"),
            ("C0000000011", "Julian Blackthorn", "5550000011", "julian@shadow.com", "artistjules", "paintwarlock5", "2025-01-01", "1995-05-12"),
            ("C0000000012", "James Herondale", "5550000012", "james@shadow.com", "shadowjames", "goldenvision86", "2025-01-01", "1886-02-14"),
            ("C0000000013", "Cordelia Carstairs", "5550000013", "cordelia@shadow.com", "deliadance", "redblade85", "2025-01-01", "1885-08-09"),
            ("C0000000014", "Lucie Herondale", "5550000014", "lucie@shadow.com", "ghostwriter", "storyspirit87", "2025-01-01", "1887-11-23"),
            ("C0000000015", "Natasha Kingsley", "5550000015", "natasha@sun.com", "stargazer", "jamaicasun00", "2025-02-01", "2000-03-04"),
            ("C0000000016", "Daniel Bae", "5550000016", "daniel@sun.com", "poetdaniel", "koreanpoetry99", "2025-02-01", "1999-07-19"),
            ("C0000000017", "Harry Potter", "5550000017", "harry@hogwarts.com", "boywholived", "lightningscar80", "2025-03-01", "1980-07-31"),
            ("C0000000018", "Hermione Granger", "5550000018", "hermione@hogwarts.com", "bookwitch", "leviosa79", "2025-03-01", "1979-09-19"),
            ("C0000000019", "Ron Weasley", "5550000019", "ron@hogwarts.com", "ronkeeper", "chessking80", "2025-03-01", "1980-03-01"),
            ("C0000000020", "Ginny Weasley", "5550000020", "ginny@hogwarts.com", "fieryginny", "batbogey81", "2025-03-01", "1981-08-11"),
            ("C0000000021", "Draco Malfoy", "5550000021", "draco@hogwarts.com", "slytherindragon", "serpentwand80", "2025-03-01", "1980-06-05"),
            ("C0000000022", "Luna Lovegood", "5550000022", "luna@hogwarts.com", "dreamyluna", "nargles81", "2025-03-01", "1981-02-13"),
            ("C0000000023", "Tris Prior", "5550000023", "tris@divergent.com", "fearlessfour", "dauntless98", "2025-04-01", "1998-04-18"),
            ("C0000000024", "Tobias Eaton", "5550000024", "tobias@divergent.com", "fourleader", "stiffheart97", "2025-04-01", "1997-11-02"),
            ("C0000000025", "Christina", "5550000025", "christina@divergent.com", "boldchristina", "candorfire98", "2025-04-01", "1998-06-15"),
            ("C0000000026", "Uriah Pedrad", "5550000026", "uriah@divergent.com", "daredeviluriah", "jumpking97", "2025-04-01", "1997-09-09"),
            ("C0000000027", "Katniss Everdeen", "5550000027", "katniss@panem.com", "girlonfire", "mockingjay96", "2025-05-01", "1996-05-08"),
            ("C0000000028", "Peeta Mellark", "5550000028", "peeta@panem.com", "bakerpeeta", "breadandhope96", "2025-05-01", "1996-03-12"),
            ("C0000000029", "Gale Hawthorne", "5550000029", "gale@panem.com", "huntergale", "rebelarrow95", "2025-05-01", "1995-10-22"),
            ("C0000000030", "Prim Everdeen", "5550000030", "prim@panem.com", "littleduck", "healingcat00", "2025-05-01", "2000-01-17"),
            ("C0000000031", "Finnick Odair", "5550000031", "finnick@panem.com", "tridentking", "sugarcube93", "2025-05-01", "1993-07-04"),
            ("C0000000032", "Lara Jean Covey", "5550000032", "larajean@boys.com", "laraletter", "lovescrapbook02", "2025-06-01", "2002-02-14"),
            ("C0000000033", "Peter Kavinsky", "5550000033", "peter@boys.com", "kavinsky", "lacrosseheart01", "2025-06-01", "2001-08-29"),
            ("C0000000034", "Margot Covey", "5550000034", "margot@boys.com", "margotsong", "worldtraveler99", "2025-06-01", "1999-04-03"),
            ("C0000000035", "Kitty Covey", "5550000035", "kitty@boys.com", "kittycat", "matchmaker06", "2025-06-01", "2006-12-25"),
            ("C0000000036", "Belly Conklin", "5550000036", "belly@summer.com", "summerbelly", "beachwaves04", "2025-07-01", "2004-06-21"),
            ("C0000000037", "Conrad Fisher", "5550000037", "conrad@summer.com", "moodyconrad", "oceaneyes02", "2025-07-01", "2002-09-15"),
            ("C0000000038", "Jeremiah Fisher", "5550000038", "jeremiah@summer.com", "jerebear", "sunshinebro03", "2025-07-01", "2003-03-07"),
            ("C0000000039", "Susannah Fisher", "5550000039", "susannah@summer.com", "beckfisher", "summermom75", "2025-07-01", "1975-05-10"),
            ("C0000000040", "Louisa Clark", "5550000040", "louisa@mebefore.com", "louisac", "brighttights87", "2025-08-01", "1987-06-27"),
            ("C0000000041", "Will Traynor", "5550000041", "will@mebefore.com", "willtraynor", "liveboldly82", "2025-08-01", "1982-12-10"),
            ("C0000000042", "Maia Roberts", "5550000042", "maia@shadow.com", "wolfmaia", "packleader92", "2025-01-01", "1992-10-05"),
            ("C0000000043", "Luke Garroway", "5550000043", "luke@shadow.com", "lukewolf", "bookstore75", "2025-01-01", "1975-02-28"),
            ("C0000000044", "Raphael Santiago", "5550000044", "raphael@shadow.com", "vampireraph", "nightblood50", "2025-01-01", "1950-04-13"),
            ("C0000000045", "Mark Blackthorn", "5550000045", "mark@shadow.com", "wildmark", "faeriehunter93", "2025-01-01", "1993-07-07"),
            ("C0000000046", "Cristina Rosales", "5550000046", "cristina@shadow.com", "rosalesblade", "dancerose95", "2025-01-01", "1995-01-19"),
            ("C0000000047", "Diego Rosales", "5550000047", "diego@shadow.com", "diegor", "centurion94", "2025-01-01", "1994-11-11"),
            ("C0000000048", "Kieran Kingson", "5550000048", "kieran@shadow.com", "darkfaerie", "wildhuntking", None, None),
            ("C0000000049", "Matthew Fairchild", "5550000049", "matthew@shadow.com", "poetmatthew", "goldendandy86", "2025-01-01", "1886-07-30"),
            ("C0000000050", "Alastair Carstairs", "5550000050", "alastair@shadow.com", "alastairc", "spearmaster84", "2025-01-01", "1884-12-01")
        ]
        for c in customers:
            cursor.callproc("CustomerPkg_InsertCustomer", c)
            conn.commit()
        print("Inserted customers.")

        # Items using ItemPkg_InsertItem
        items = [
            ("I001", "Rose Petal Latte", 5.50, "drink"),
            ("I002", "Lavender Matcha", 6.00, "drink"),
            ("I003", "Golden Turmeric Chai", 5.75, "drink"),
            ("I004", "Blue Butterfly Pea Tea", 4.50, "drink"),
            ("I005", "Salted Caramel Mocha", 6.25, "drink"),
            ("I006", "Hibiscus Iced Tea", 4.00, "drink"),
            ("I007", "Vanilla Bean Cold Brew", 5.00, "drink"),
            ("I008", "Charcoal Detox Latte", 6.50, "drink"),
            ("I009", "Strawberry Basil Lemonade", 4.75, "drink"),
            ("I010", "Mango Passionfruit Smoothie", 6.00, "drink"),
            ("I011", "Cinnamon Dolce Cappuccino", 5.25, "drink"),
            ("I012", "Earl Grey Rose Tea", 4.25, "drink"),
            ("I013", "Pumpkin Spice Frappé", 6.75, "drink"),
            ("I014", "Violet Cream Soda", 4.50, "drink"),
            ("I015", "Peach Blossom Iced Coffee", 5.50, "drink"),
            ("I016", "Coconut Chai Latte", 5.75, "drink"),
            ("I017", "S’mores Hot Chocolate", 5.00, "drink"),
            ("I018", "Matcha Lemon Spritzer", 4.50, "drink"),
            ("I019", "Blackberry Sage Iced Tea", 4.25, "drink"),
            ("I020", "Caramel Apple Cider", 5.00, "drink"),
            ("I021", "Avocado Toast", 8.00, "food"),
            ("I022", "Truffle Mushroom Croissant", 7.50, "food"),
            ("I023", "Rainbow Bagel", 6.00, "food"),
            ("I024", "Acai Berry Bowl", 9.00, "food"),
            ("I025", "Sushi Burrito", 10.00, "food"),
            ("I026", "Mini Pancake Stacks", 7.00, "food"),
            ("I027", "Charcuterie Board", 12.00, "food"),
            ("I028", "Matcha Crepe Cake", 8.50, "food"),
            ("I029", "Burrata Caprese Salad", 9.50, "food"),
            ("I030", "Smoked Salmon Tartine", 8.75, "food"),
            ("I031", "Nutella Stuffed Brioche", 6.50, "food"),
            ("I032", "Fig & Goat Cheese Flatbread", 9.00, "food"),
            ("I033", "Churro Waffle", 7.25, "food"),
            ("I034", "Dragonfruit Parfait", 8.00, "food"),
            ("I035", "Macaron Tower", 10.00, "snack"),
            ("I036", "Salted Caramel Popcorn", 4.50, "snack"),
            ("I037", "Mini Donut Skewers", 5.00, "snack"),
            ("I038", "Chocolate Dipped Madeleines", 4.75, "snack"),
            ("I039", "Rosewater Pistachio Baklava", 5.50, "snack"),
            ("I040", "Matcha Mochi", 4.25, "snack"),
            ("I041", "Lemon Lavender Shortbread", 4.00, "snack"),
            ("I042", "Earl Grey Truffles", 5.00, "snack"),
            ("I043", "Berry Meringue Kisses", 4.50, "snack"),
            ("I044", "S’mores Tartlets", 5.25, "snack"),
            ("I045", "Cinnamon Sugar Palmiers", 4.00, "snack"),
            ("I046", "Honeycomb Toffee", 4.75, "snack"),
            ("I047", "Mini Fruit Tarts", 5.50, "snack"),
            ("I048", "Chai Spiced Biscotti", 4.25, "snack"),
            ("I049", "Saffron Rose Cupcake", 5.00, "snack"),
            ("I050", "Pistachio Cream Puff", 4.75, "snack")
        ]
        for item in items:
            cursor.callproc("ItemPkg_InsertItem", item)
            conn.commit()
        print("Inserted items.")

        # BookTitles using BookTitlePkg_InsertBookTitle
        books = [
            ("B001", "City of Bones", "Cassandra Clare", "9781416914280", "Fantasy", 2),
            ("B002", "City of Ashes", "Cassandra Clare", "9781416914297", "Fantasy", 2),
            ("B003", "City of Glass", "Cassandra Clare", "9781416914303", "Fantasy", 2),
            ("B004", "City of Fallen Angels", "Cassandra Clare", "9781442403543", "Fantasy", 2),
            ("B005", "City of Lost Souls", "Cassandra Clare", "9781442416864", "Fantasy", 2),
            ("B006", "City of Heavenly Fire", "Cassandra Clare", "9781481444422", "Fantasy", 2),
            ("B007", "Clockwork Angel", "Cassandra Clare", "9781416975861", "Fantasy", 2),
            ("B008", "Clockwork Prince", "Cassandra Clare", "9781416975885", "Fantasy", 2),
            ("B009", "Clockwork Princess", "Cassandra Clare", "9781416975908", "Fantasy", 2),
            ("B010", "Lady Midnight", "Cassandra Clare", "9781442468351", "Fantasy", 2),
            ("B011", "Lord of Shadows", "Cassandra Clare", "9781442468405", "Fantasy", 2),
            ("B012", "Queen of Air and Darkness", "Cassandra Clare", "9781442468436", "Fantasy", 2),
            ("B013", "Chain of Gold", "Cassandra Clare", "9781481431873", "Fantasy", 2),
            ("B014", "Chain of Iron", "Cassandra Clare", "9781481431903", "Fantasy", 2),
            ("B015", "Chain of Thorns", "Cassandra Clare", "9781481431934", "Fantasy", 2),
            ("B016", "The Sun Is Also a Star", "Nicola Yoon", "9780553496680", "Romance", 2),
            ("B017", "Harry Potter and the Philosopher’s Stone", "J.K. Rowling", "9780747532699", "Fantasy", 2),
            ("B018", "Harry Potter and the Chamber of Secrets", "J.K. Rowling", "9780747538493", "Fantasy", 2),
            ("B019", "Harry Potter and the Prisoner of Azkaban", "J.K. Rowling", "9780747542155", "Fantasy", 2),
            ("B020", "Harry Potter and the Goblet of Fire", "J.K. Rowling", "9780747546245", "Fantasy", 2),
            ("B021", "Harry Potter and the Order of the Phoenix", "J.K. Rowling", "9780747551003", "Fantasy", 2),
            ("B022", "Harry Potter and the Half-Blood Prince", "J.K. Rowling", "9780747581086", "Fantasy", 2),
            ("B023", "Harry Potter and the Deathly Hallows", "J.K. Rowling", "9780747591054", "Fantasy", 2),
            ("B024", "Divergent", "Veronica Roth", "9780062024022", "Dystopian", 2),
            ("B025", "Insurgent", "Veronica Roth", "9780062024046", "Dystopian", 2),
            ("B026", "Allegiant", "Veronica Roth", "9780062024060", "Dystopian", 2),
            ("B027", "The Hunger Games", "Suzanne Collins", "9780439023481", "Dystopian", 2),
            ("B028", "Catching Fire", "Suzanne Collins", "9780439023498", "Dystopian", 2),
            ("B029", "Mockingjay", "Suzanne Collins", "9780439023511", "Dystopian", 2),
            ("B030", "The Ballad of Songbirds and Snakes", "Suzanne Collins", "9781338635171", "Dystopian", 2),
            ("B031", "To All the Boys I’ve Loved Before", "Jenny Han", "9781442426702", "Romance", 2),
            ("B032", "P.S. I Still Love You", "Jenny Han", "9781442426733", "Romance", 2),
            ("B033", "Always and Forever, Lara Jean", "Jenny Han", "9781481430487", "Romance", 2),
            ("B034", "The Summer I Turned Pretty", "Jenny Han", "9781416968238", "Romance", 2),
            ("B035", "It’s Not Summer Without You", "Jenny Han", "9781416995562", "Romance", 2),
            ("B036", "We’ll Always Have Summer", "Jenny Han", "9781416995586", "Romance", 2),
            ("B037", "Me Before You", "Jojo Moyes", "9780670026609", "Romance", 2),
            ("B038", "After You", "Jojo Moyes", "9780525426592", "Romance", 2),
            ("B039", "Still Me", "Jojo Moyes", "9780399562457", "Romance", 2),
            ("B040", "The Night Circus", "Erin Morgenstern", "9780385534635", "Fantasy", 2),
            ("B041", "A Court of Thorns and Roses", "Sarah J. Maas", "9781619634442", "Fantasy", 2),
            ("B042", "The Secret History", "Donna Tartt", "9781400031702", "Literary", 2),
            ("B043", "Six of Crows", "Leigh Bardugo", "9781627792127", "Fantasy", 2),
            ("B044", "The Cruel Prince", "Holly Black", "9780316310277", "Fantasy", 2),
            ("B045", "The Starless Sea", "Erin Morgenstern", "9780385541213", "Fantasy", 2),
            ("B046", "Legendborn", "Tracy Deonn", "9781534441606", "Fantasy", 2),
            ("B047", "An Ember in the Ashes", "Sabaa Tahir", "9781595148032", "Fantasy", 2),
            ("B048", "The Song of Achilles", "Madeline Miller", "9780062060617", "Historical", 2),
            ("B049", "Red, White & Royal Blue", "Casey McQuiston", "9781250316776", "Romance", 2),
            ("B050", "Beach Read", "Emily Henry", "9781984806734", "Romance", 2)
        ]
        for book in books:
            cursor.callproc("BookTitlePkg_InsertBookTitle", book)
            conn.commit()
        print("Inserted book titles.")

        # BookCopies using BookCopyPkg_InsertBookCopy
        book_copies = []
        for i, title_id in enumerate([f"B{str(j).zfill(3)}" for j in range(1, 51)], 1):
            book_copies.extend([
                (f"P{str(i*2-1).zfill(4)}", title_id, None),
                (f"P{str(i*2).zfill(4)}", title_id, None)
            ])
        for copy in book_copies:
            cursor.callproc("BookCopyPkg_InsertBookCopy", copy)
            conn.commit()
        print("Inserted book copies.")

        # Artists using ArtistPkg_InsertArtist
        artists = [
            ("A001", "Hozier", "5551112222", "Folk", "Irish singer"),
            ("A002", "Taylor Swift", "5551112223", "Pop", "Global superstar"),
            ("A003", "Billie Eilish", "5551112224", "Indie", "Gen Z icon"),
            ("A004", "The Lumineers", "5551112225", "Folk", "American band"),
            ("A005", "Sabrina Carpenter", "5551112226", "Pop", "Rising star")
        ]
        for artist in artists:
            cursor.callproc("ArtistPkg_InsertArtist", artist)
            conn.commit()
        print("Inserted artists.")

        # MusicEvents using EventPkg_ScheduleEvent
        tomorrow = datetime.now() + timedelta(days=1)
        music_events = [
            ("A001", tomorrow.strftime("%Y-%m-%d %H:%M:%S"), 60, "Folk Night", "S0001"),
            ("A002", (tomorrow + timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S"), 90, "Pop Acoustic", "S0002"),
            ("A003", (tomorrow + timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S"), 45, "Indie Vibes", "S0003"),
            ("A004", (tomorrow + timedelta(days=15)).strftime("%Y-%m-%d %H:%M:%S"), 120, "Folk Fest", "S0004"),
            ("A005", (tomorrow + timedelta(days=20)).strftime("%Y-%m-%d %H:%M:%S"), 60, "Pop Night", "S0005")
        ]
        for event in music_events:
            cursor.callproc("EventPkg_ScheduleEvent", event)
            conn.commit()
        print("Inserted music events.")

        # Orders using OrderPkg_PlaceOrder
        orders = [
            ("C0000000001", "S0001", "I001", 2),
            ("C0000000002", "S0002", "I002", 1),
            ("C0000000003", "S0003", "I003", 3)
        ]
        for order in orders:
            cursor.callproc("OrderPkg_PlaceOrder", order)
            conn.commit()
        print("Inserted orders.")

        # Borrow books using BookPkg_BorrowBook
        book_borrows = [
            ("P0001", "C0000000001"),
            ("P0003", "C0000000002"),
            ("P0005", "C0000000005")
        ]
        for copy_id, customer_id in book_borrows:
            cursor.callproc("BookPkg_BorrowBook", (copy_id, customer_id))
            conn.commit()
        print("Inserted book borrows.")

        # Verify loyalty points using CustomerPkg_GetCustomerTransactions
        customers_to_check = ["C0000000001", "C0000000002", "C0000000003", "C0000000005"]
        print("\nLoyalty points transactions:")
        for customer_id in customers_to_check:
            try:
                cursor.callproc("CustomerPkg_GetCustomerTransactions", (customer_id,))
                # Fetch results
                for result in cursor.stored_results():
                    transactions = result.fetchall()
                cursor.execute("SELECT name, loyalty_points FROM Customers WHERE customer_id = %s", (customer_id,))
                customer_info = cursor.fetchone()
                print(f"Customer {customer_info[0]} ({customer_id}): Total Points = {customer_info[1]}")
                if transactions:
                    print("  Transactions:")
                    for row in transactions:
                        print(f"    {row[0]}: {row[1]} on {row[2]} - {row[3]} points")
            except mysql.connector.Error as e:
                print(f"Error fetching transactions for {customer_id}: {e}")

    except mysql.connector.Error as e:
        print(f"Error: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()
        print("Database connection closed.")

if __name__ == "__main__":
    insert_data()