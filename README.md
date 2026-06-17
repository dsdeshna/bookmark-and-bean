# Bookmark & Bean

Bookmark & Bean is a database project for a café that also works as a small lending library and occasionally hosts live music nights. It started as a way to practice building a proper relational schema, and it grew into something with real triggers, stored procedures, and a working Pygame interface on top of all of it. This README walks through how it's all put together.

Everything runs on MySQL. The schema, triggers, and procedures are defined in `creation.py`, sample data gets loaded by `insertion.py`, and the interface itself lives in `frontend.py`, which staff, customers, and an admin can each log into separately. `deets.txt` is just a short notes file I kept while building this, mostly a tally of triggers and procedures so I wouldn't lose track of what I'd already added.

## What This Project Is

Customers can order something to drink or eat, borrow a book off the shelf, or come in for a music night, and each of those things quietly adds loyalty points to their account. Staff handle placing orders and checking books in and out during a shift. An admin manages the underlying records: customers, staff, menu items, book titles and copies, artists, and events.

The café setup is really just a reason to deal with a few different kinds of relationships in one schema at the same time: orders linking customers, staff, and items; a borrow and return cycle that has to track availability; a points system that needs to update no matter which action caused it; and an events calendar tied to both an artist and the staff member who booked them.

## Tech Stack

| Layer | Technology |
|---|---|
| Database | MySQL |
| Database driver | mysql-connector-python |
| Frontend | Python with Pygame |
| Business logic | SQL stored procedures and triggers |
| Schema and seed scripts | Plain Python scripts using mysql-connector |

Every query and procedure call is written by hand, mostly so the SQL itself stays visible instead of getting hidden behind model classes.

## System Architecture

The project has three parts. MySQL holds the data along with most of the rules that need to always be true. `creation.py` builds the schema, indexes, triggers, and procedures. `insertion.py` fills the database with sample data. `frontend.py` is the Pygame app that admin, staff, and customers log into.

Most of the actual business logic lives in the database rather than in the Python code. A trigger checking that an order quantity is positive, or a procedure refusing to let someone borrow a book that's already checked out, runs the same way no matter what calls it. That separation was really the main thing I wanted to practice with this project, keeping the rules in the database instead of spread across whatever script happens to be open at the time.

## Database Schema

The database is called `cafe_management` and has ten tables. Every primary key is a `VARCHAR` with a prefix letter and a zero padded number, so `C0000000001` is a customer and `B017` is a book title. That was mostly for my own sake while testing, so I could tell what a row was just by glancing at its ID instead of joining tables to check.

### Customers

| Column | Type | Notes |
|---|---|---|
| customer_id | VARCHAR(11) | Primary key, format `C` + 10 digit number |
| name | VARCHAR(100) | Required |
| contact | VARCHAR(15) | Phone number |
| email | VARCHAR(100) | Unique |
| username | VARCHAR(50) | Unique, required, used for login |
| password | VARCHAR(100) | Required |
| membership_start_date | DATE | Nullable, a few seeded customers don't have one |
| loyalty_points | DECIMAL(10,2) | Defaults to 0.00, updated by triggers |
| dob | DATE | Date of birth |

### Staff

| Column | Type | Notes |
|---|---|---|
| staff_id | VARCHAR(5) | Primary key, format `S` + 4 digit number |
| name | VARCHAR(100) | Required |
| email | VARCHAR(100) | Unique |
| username | VARCHAR(50) | Unique, required |
| password | VARCHAR(100) | Required |
| position | VARCHAR(50) | Barista, Manager, Chef, Waiter, and so on |

### Items

| Column | Type | Notes |
|---|---|---|
| item_id | VARCHAR(4) | Primary key, format `I` + 3 digit number |
| item_name | VARCHAR(100) | Required |
| item_price | DECIMAL(10,2) | Required, cannot be negative |
| category | VARCHAR(50) | drink, food, or snack |

### Orders

| Column | Type | Notes |
|---|---|---|
| order_id | VARCHAR(5) | Primary key, format `O` + 4 digit number, generated automatically |
| customer_id | VARCHAR(11) | FK to Customers, ON DELETE CASCADE |
| staff_id | VARCHAR(5) | FK to Staff, ON DELETE SET NULL |
| item_id | VARCHAR(4) | FK to Items, ON DELETE RESTRICT |
| order_date | DATE | Required |
| quantity | INT | Required, must be positive |

### TransactionTypes

| Column | Type | Notes |
|---|---|---|
| type_id | VARCHAR(4) | Primary key, format `T` + 3 digit number |
| type_name | VARCHAR(50) | Unique, required |

Only two rows get seeded here by default, "Order Points" and "Book Borrow Points", but it's a real lookup table rather than a hardcoded string, so adding another way to earn points later wouldn't need a schema change.

### Transactions

| Column | Type | Notes |
|---|---|---|
| transaction_id | VARCHAR(5) | Primary key, format `R` + 4 digit number, generated automatically |
| customer_id | VARCHAR(11) | FK to Customers, ON DELETE CASCADE |
| type_id | VARCHAR(4) | FK to TransactionTypes, ON DELETE RESTRICT |
| transaction_date | DATE | Required |
| points_added | DECIMAL(10,2) | Required |

Nothing inserts into this table directly. Only the triggers write to it, which is why the points ledger stays trustworthy, there's exactly one path that creates a row here and it's always tied to a real action.

### BookTitles

| Column | Type | Notes |
|---|---|---|
| title_id | VARCHAR(4) | Primary key, format `B` + 3 digit number |
| title | VARCHAR(200) | Required |
| author | VARCHAR(100) | Required |
| isbn | VARCHAR(13) | Unique |
| genre | VARCHAR(50) | Fantasy, Romance, Dystopian, and so on |
| num_copies | INT | Defaults to 0, tracks available copies, not total copies printed |

### BookCopies

| Column | Type | Notes |
|---|---|---|
| copy_id | VARCHAR(5) | Primary key, format `P` + 4 digit number |
| title_id | VARCHAR(4) | FK to BookTitles, ON DELETE CASCADE |
| current_reader | VARCHAR(11) | FK to Customers, ON DELETE SET NULL, null means it's on the shelf |

This is where the actual physical tracking happens. Each individual copy of a book is its own row, and whether it's on the shelf or out with someone depends entirely on whether `current_reader` is null. `BookTitles.num_copies` is kept in sync with this table through triggers, so there's a quick available count without needing to scan all of BookCopies every time someone wants to know if a title is in stock.

### Artists

| Column | Type | Notes |
|---|---|---|
| artist_id | VARCHAR(4) | Primary key, format `A` + 3 digit number |
| artist_name | VARCHAR(100) | Required |
| contact | VARCHAR(15) | Phone number |
| genre | VARCHAR(50) | Folk, Pop, Indie, and so on |
| notes | TEXT | Free text, for booking notes |

### MusicEvents

| Column | Type | Notes |
|---|---|---|
| event_id | VARCHAR(4) | Primary key, format `E` + 3 digit number, generated automatically |
| artist_id | VARCHAR(4) | FK to Artists, ON DELETE CASCADE |
| event_datetime | DATETIME | Required, cannot be in the past |
| event_duration | INT | Required, in minutes, must be positive |
| event_description | VARCHAR(200) | Short description of the night |
| staff_id | VARCHAR(5) | FK to Staff, ON DELETE SET NULL, whoever booked it |

## Relationships

- A **Customer** can place many **Orders**, borrow many **BookCopies** over time, and build up many **Transactions**. Deleting a customer cascades and removes their order and transaction history, but a book copy they currently have out just gets its reader field cleared instead of being deleted.
- A **Staff** member can be linked to many **Orders** and many **MusicEvents** as the person who handled them. If a staff member is removed, those records stay, with the staff reference cleared rather than the whole row disappearing, since the order or event itself still happened.
- An **Item** can appear in many **Orders**, but can't be deleted while it still has order history attached, which is why that foreign key uses `ON DELETE RESTRICT`.
- A **BookTitle** can have many **BookCopies**, and removing a title removes its copies with it.
- An **Artist** can headline many **MusicEvents**, and removing an artist removes their event history.
- A **TransactionType** classifies many **Transactions**, and can't be deleted while transactions of that type still exist.

Nine foreign keys hold this together, spread across four child tables, Orders, Transactions, BookCopies, and MusicEvents. Each one got its own `ON DELETE` behavior rather than just leaving the default, depending on whether the related data should disappear with it, stay with a cleared reference, or block the delete entirely.

## Indexes

Six indexes were added on top of whatever MySQL creates automatically for primary and unique keys:

```sql
CREATE INDEX idx_customer_email ON Customers(email)
CREATE INDEX idx_customer_username ON Customers(username)
CREATE INDEX idx_staff_username ON Staff(username)
CREATE INDEX idx_order_date ON Orders(order_date)
CREATE INDEX idx_transaction_date ON Transactions(transaction_date)
CREATE INDEX idx_event_datetime ON MusicEvents(event_datetime)
```

These cover the columns that actually get searched or filtered on elsewhere in the project, logging in by username, looking a customer up by email, or sorting orders, transactions, and events by date.

## Triggers

Five triggers handle the rules that need to hold regardless of which procedure or query touches the data.

### order_insert_trigger
Fires before a row is inserted into Orders.
- Rejects the insert if quantity is zero or negative.
- Looks up the item's price, multiplies it by quantity, and takes 15% of that as loyalty points.
- Adds those points onto the customer's `loyalty_points` balance.
- Logs the points as a new row in Transactions under the "Order Points" type, with a generated transaction ID.

### book_borrow_trigger
Fires after an update on BookCopies, and only does anything when `current_reader` goes from null to an actual customer ID, meaning a book just got borrowed.
- Adds 1 loyalty point to the borrowing customer.
- Logs that point as a Transaction under the "Book Borrow Points" type.
- Decreases the available copy count on the parent BookTitles row.

### book_return_trigger
Also fires after an update on BookCopies, watching for the opposite change, `current_reader` going from a customer ID back to null.
- Increases the available copy count on the parent BookTitles row.

### event_schedule_trigger
Fires before an insert into MusicEvents.
- Rejects the insert if the event datetime is in the past.
- Rejects the insert if the duration isn't positive.

### item_price_trigger
Fires before an update on Items.
- Rejects any update that would set the price below zero.

The borrow and return triggers both watch the same kind of event, an update on BookCopies, and only the direction of the change in `current_reader` tells them apart. Doing that check from two different places in the Python code felt more likely to drift out of sync over time than letting MySQL watch the column directly, so it stayed as a pair of triggers instead.

## Stored Procedures

There are fifteen stored procedures, grouped into ten packages based on which table or area they manage. The frontend calls these instead of writing raw INSERT and UPDATE statements for the tables they cover, with two exceptions noted below that exist in the database but aren't wired into the interface yet.

**CustomerPkg**
- `CustomerPkg_InsertCustomer` registers a new customer
- `CustomerPkg_UpdateCustomer` updates a customer's profile details
- `CustomerPkg_DeleteCustomer` removes a customer record (exists in the database, not currently exposed in the frontend, since deleting a customer cascades and wipes their order and transaction history with it)
- `CustomerPkg_GetCustomerTransactions` returns a customer's transaction history joined against TransactionTypes so the type name shows up instead of a raw ID

**StaffPkg**
- `StaffPkg_InsertStaff` adds a new staff member

**ItemPkg**
- `ItemPkg_InsertItem` adds a new menu item, with its own price check alongside the trigger that guards updates

**TransactionTypePkg**
- `TransactionTypePkg_InsertTransactionType` adds a new way for customers to earn points

**BookTitlePkg**
- `BookTitlePkg_InsertBookTitle` adds a new title to the catalog

**BookCopyPkg**
- `BookCopyPkg_InsertBookCopy` adds a physical copy of an existing title

**ArtistPkg**
- `ArtistPkg_InsertArtist` adds a new performer to the roster

**OrderPkg**
- `OrderPkg_PlaceOrder` generates a new order ID, checks the quantity is positive, and inserts the order, which is what actually fires `order_insert_trigger`

**BookPkg**
- `BookPkg_BorrowBook` locks the BookCopies row with `FOR UPDATE` before checking it, so two people can't end up grabbing the same physical copy if they happen to borrow it around the same moment, then checks the copy isn't already out and that the title has copies available before assigning the reader
- `BookPkg_ReturnBook` checks the copy is actually out before clearing the reader field

**EventPkg**
- `EventPkg_ScheduleEvent` generates a new event ID and inserts the event, which is what triggers the past date and duration checks
- `EventPkg_GetUpcomingEvents` returns events within a given number of days from now, joined against Artists for the performer's name (exists in the database for reporting purposes, not currently called from the frontend)

## User Roles and What Each One Can Do

The system supports three roles, each with its own screen.

**Admin**
Logs in with a fixed username and password and gets a table browser covering every table in the system. From there, an admin can insert, update, or delete rows across Customers, Staff, Items, Orders, TransactionTypes, Transactions, BookTitles, BookCopies, Artists, and MusicEvents, routed through the relevant stored procedure wherever one exists.

**Staff**
Logs in with their own username and password and gets a dashboard built around what staff actually do during a shift, placing an order, checking a book out, and checking a book back in. Staff also get a read only version of the table browser, mostly for looking something up mid shift.

**Customer**
Logs in and sees their loyalty point balance, their full transaction history showing which orders and borrows earned them points and when, and a list of upcoming events. There's no insert or update access here, since the customer side is meant to just show information rather than let them change anything.

## The Frontend

The interface lives in `frontend.py` and is built with Pygame, which is a slightly unusual choice for this kind of app, but it's the library I had the most practice with at the time. It uses a coral and pink color scheme, and login happens through a single screen with a dropdown to pick admin, staff, or customer, rather than three separate login pages.

For admins, there's a table browser with a dropdown to choose any of the ten tables, a search box under each column header that filters as you type, and both a horizontal and vertical scrollbar for moving around larger result sets. Selecting a row and clicking update or delete opens a form, and deleting a customer specifically brings up a confirmation popup first, since that delete cascades and takes their order and transaction history with it.

Staff get the simpler shift focused dashboard described above, plus the same read only table browser. Customers get their points, history, and event list, with nothing to edit.

## Sample Data

`insertion.py` clears every table and reseeds the database with a full dataset rather than a handful of placeholder rows:

- 50 customers, each named after a character from a YA or romance series (Shadowhunters, Harry Potter, Divergent, The Hunger Games, To All the Boys I've Loved Before, Me Before You, The Summer I Turned Pretty), with realistic emails, usernames, and membership dates spread across several months.
- 6 staff members, named after actors who've played some of those same characters, a small detail I enjoyed adding while writing the seed data.
- 50 menu items split across drinks, food, and snacks, each with a price and a name meant to sound like something an actual café would put on a menu.
- 50 book titles pulled from the same series the customers are named after, each seeded with 2 physical copies, for 100 individual book copies in total.
- 5 artists across folk, pop, and indie genres.
- 5 upcoming music events, one per artist, spaced out over the following weeks.
- A few seed orders and book borrows, run through the same stored procedures the frontend uses.

Running this script also exercises the stored procedures and triggers, since every insert goes through them, so by the time the app opens there's already real transaction history and real point balances to look at instead of empty tables.

## Getting Started

### Requirements
- Python 3
- MySQL Server running locally
- `mysql-connector-python`
- `pygame`

```bash
pip install mysql-connector-python pygame
```

### Setup

1. Make sure MySQL is running locally. The scripts assume a `root` user with password `root` on `localhost`. If your setup is different, update the connection details near the top of `creation.py`, `insertion.py`, and `frontend.py`.

2. Build the database, tables, indexes, triggers, and procedures:

```bash
python creation.py
```

3. Load the sample data:

```bash
python insertion.py
```

4. Run the frontend:

```bash
python frontend.py
```

5. Log in. The admin account is `admin` / `admin123`. Staff and customer accounts can be found in the seed data inside `insertion.py`, or created fresh through the admin dashboard.

## Project Structure

```
bookmark-and-bean/
├── creation.py     # builds the database: tables, indexes, triggers, procedures
├── insertion.py    # wipes and reseeds the database with sample data
├── frontend.py     # Pygame interface for admin, staff, and customer logins
├── deets.txt       # personal notes on trigger and procedure counts
└── README.md
```

## Design Notes and Limitations

Pushing validation into triggers and procedures rather than only checking things in Python was a deliberate choice, mainly so the rules would hold even if something other than the Pygame app connected to the database directly.

That said, this is a learning project, not something meant to run in production. Passwords are stored as plain text rather than hashed, and the database credentials are hardcoded directly into each script rather than pulled from an environment variable or a config file. Both of those would need fixing before this ran anywhere outside a local machine.

`BookTitles.num_copies` tracking available copies instead of total copies is a deliberate denormalization. The total could be derived by counting rows in BookCopies for a given title, but keeping a running tally that the triggers update means the frontend doesn't need to run that count every time it wants to show whether a book is available, at the cost of needing the triggers to always keep it accurate.