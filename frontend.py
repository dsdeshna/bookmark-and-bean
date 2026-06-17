import pygame, mysql.connector, sys, datetime
from pygame.locals import *
from datetime import datetime
pygame.init()

SCREEN_WIDTH = 1100
SCREEN_HEIGHT = 600
VISIBLE_WIDTH = SCREEN_WIDTH
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Cafe Management System")

# Colors
BLUSH_PINK = (255, 230, 230)
CORAL_PINK = (255, 102, 153)
SOFT_PINK = (255, 204, 219)
PEACH = (255, 235, 205)
WHITE = (255, 255, 255)
DARK_GRAY = (50, 50, 50)
SHADOW_GRAY = (200, 200, 200)
DARKER_PINK = (230, 184, 199)
LIGHT_GRAY = (220, 220, 220)

# Fonts
font = pygame.font.SysFont("Helvetica Neue", 18, False, False)
header_font = pygame.font.SysFont("Poppins", 28, True, False)
small_font = pygame.font.SysFont("Poppins", 14, False, False)

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="cafe_management"
        )
        return conn
    except mysql.connector.Error as e:
        print(f"DB Connection Error: {e}")
        return None

TABLE_FIELDS = {
    "Customers": ["customer_id", "name", "contact", "email", "username", "password", "membership_start_date", "loyalty_points", "dob"],
    "Staff": ["staff_id", "name", "email", "username", "password", "position"],
    "Items": ["item_id", "item_name", "item_price", "category"],
    "Orders": ["order_id", "customer_id", "staff_id", "item_id", "order_date", "quantity"],
    "TransactionTypes": ["type_id", "type_name"],
    "Transactions": ["transaction_id", "customer_id", "type_id", "transaction_date", "points_added"],
    "BookTitles": ["title_id", "title", "author", "isbn", "genre"],
    "BookCopies": ["copy_id", "title_id", "current_reader"],
    "Artists": ["artist_id", "artist_name", "contact", "genre", "notes"],
    "MusicEvents": ["event_id", "artist_id", "event_datetime", "event_duration", "event_description", "staff_id"]
}

class InputBox:
    def __init__(self, x, y, w, h, label, password=False, editable=True):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = SHADOW_GRAY
        self.text = ""
        self.label = label
        self.label_surface = small_font.render(label, True, DARK_GRAY)
        self.active = False
        self.password = password
        self.cursor_visible = False
        self.cursor_timer = 0
        self.cursor_pos = 0
        self.editable = editable

    def handle_event(self, event):
        if not self.editable:
            return False
        if event.type == MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = True
                self.color = CORAL_PINK
                click_x = event.pos[0] - (self.rect.x + 10)
                display_text = "*" * len(self.text) if self.password else self.text
                widths = [font.size(display_text[:i])[0] for i in range(len(self.text) + 1)]
                self.cursor_pos = min(len(self.text), next((i for i, w in enumerate(widths) if w > click_x), len(self.text)))
            else:
                self.active = False
                self.color = SHADOW_GRAY
            return self.active
        if event.type == KEYDOWN and self.active:
            if event.key == K_RETURN:
                return True
            elif event.key == K_BACKSPACE:
                if self.cursor_pos > 0:
                    self.text = self.text[:self.cursor_pos - 1] + self.text[self.cursor_pos:]
                    self.cursor_pos -= 1
                return True
            elif event.key == K_LEFT:
                self.cursor_pos = max(0, self.cursor_pos - 1)
                return True
            elif event.key == K_RIGHT:
                self.cursor_pos = min(len(self.text), self.cursor_pos + 1)
                return True
            elif event.unicode.isprintable():
                self.text = self.text[:self.cursor_pos] + event.unicode + self.text[self.cursor_pos:]
                self.cursor_pos += 1
                return True
        return False

    def draw(self, screen, ticks):
        pygame.draw.rect(screen, WHITE, self.rect)
        pygame.draw.rect(screen, self.color, self.rect, 2)
        display_text = "*" * len(self.text) if self.password else self.text
        text_surface = font.render(display_text, True, DARK_GRAY)
        text_rect = text_surface.get_rect(topleft=(self.rect.x + 10, self.rect.y + 5))
        screen.blit(text_surface, text_rect)
        if self.active and self.editable:
            self.cursor_timer += ticks
            if self.cursor_timer >= 500:
                self.cursor_visible = not self.cursor_visible
                self.cursor_timer = 0
            if self.cursor_visible:
                cursor_x = self.rect.x + 10 + font.size(display_text[:self.cursor_pos])[0]
                cursor_y = text_rect.y
                pygame.draw.line(screen, DARK_GRAY, (cursor_x, cursor_y), (cursor_x, cursor_y + text_rect.height), 1)
        else:
            self.cursor_visible = False
            self.cursor_timer = 0
        screen.blit(self.label_surface, (self.rect.x, self.rect.y - 20))

class Button:
    def __init__(self, x, y, w, h, text, color=CORAL_PINK):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.text_surface = font.render(text, True, WHITE)
        self.hover = False

    def draw(self, screen):
        color = SOFT_PINK if self.hover else self.color
        pygame.draw.rect(screen, color, self.rect, 0, border_radius=12)
        pygame.draw.rect(screen, SHADOW_GRAY, self.rect, 1, border_radius=12)
        screen.blit(self.text_surface, (self.rect.x + (self.rect.w - self.text_surface.get_width()) // 2,
                                       self.rect.y + (self.rect.h - self.text_surface.get_height()) // 2))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

    def update(self, pos):
        self.hover = self.rect.collidepoint(pos)

class Dropdown:
    def __init__(self, x, y, w, h, options):
        self.rect = pygame.Rect(x, y, w, h)
        self.options = options
        self.selected = options[0]
        self.active = False
        self.text_surface = font.render(self.selected, True, DARK_GRAY)
        self.hovered_option = None
        self.hover = False

    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN:
            pos = event.pos
            if self.rect.collidepoint(pos):
                self.active = not self.active
            if self.active:
                for i, option in enumerate(self.options):
                    opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i + 1) * self.rect.h, self.rect.w, self.rect.h)
                    if opt_rect.collidepoint(pos):
                        self.selected = option
                        self.text_surface = font.render(self.selected, True, DARK_GRAY)
                        self.active = False
                        break
            if not self.rect.collidepoint(pos) and not any(
                    pygame.Rect(self.rect.x, self.rect.y + (i + 1) * self.rect.h, self.rect.w, self.rect.h).collidepoint(pos)
                    for i in range(len(self.options))):
                self.active = False
        if event.type == MOUSEMOTION and self.active:
            pos = event.pos
            self.hovered_option = None
            for i, option in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i + 1) * self.rect.h, self.rect.w, self.rect.h)
                if opt_rect.collidepoint(pos):
                    self.hovered_option = i
                    break
        return self.selected

    def update(self, pos):
        self.hover = self.rect.collidepoint(pos)

    def draw(self, screen):
        color = DARKER_PINK if self.hover else SOFT_PINK
        pygame.draw.rect(screen, color, self.rect, 0)
        pygame.draw.rect(screen, SHADOW_GRAY, self.rect, 1)
        screen.blit(self.text_surface, (self.rect.x + 10, self.rect.y + 5))
        if self.active:
            for i, option in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i + 1) * self.rect.h, self.rect.w, self.rect.h)
                color = DARKER_PINK if i == self.hovered_option else SOFT_PINK
                pygame.draw.rect(screen, color, opt_rect, 0)
                pygame.draw.rect(screen, SHADOW_GRAY, opt_rect, 1)
                opt_surface = font.render(option, True, DARK_GRAY)
                screen.blit(opt_surface, (opt_rect.x + 10, opt_rect.y + 5))

class ConfirmationPopup:
    def __init__(self, message):
        self.message = message
        self.rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 100, 400, 200)
        self.confirm_button = Button(self.rect.x + 50, self.rect.y + 140, 100, 40, "Confirm")
        self.cancel_button = Button(self.rect.x + 250, self.rect.y + 140, 100, 40, "Cancel")
        self.active = True

    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN:
            pos = event.pos
            if self.confirm_button.is_clicked(pos):
                self.active = False
                return True
            if self.cancel_button.is_clicked(pos):
                self.active = False
                return False
        if event.type == MOUSEMOTION:
            self.confirm_button.update(event.pos)
            self.cancel_button.update(event.pos)
        return None

    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, self.rect)
        pygame.draw.rect(screen, SHADOW_GRAY, self.rect, 2)
        message_surface = small_font.render(self.message, True, DARK_GRAY)
        screen.blit(message_surface, (self.rect.x + (self.rect.w - message_surface.get_width()) // 2, self.rect.y + 50))
        self.confirm_button.draw(screen)
        self.cancel_button.draw(screen)

def main():
    global screen
    clock = pygame.time.Clock()
    state = "login_select"
    user_type = None
    user_id = None
    message = ""
    message_color = DARK_GRAY
    h_scroll = 0
    v_scroll = 0
    max_h_scroll = 0
    max_v_scroll = 0
    dragging_h = False
    dragging_v = False
    confirmation_popup = None

    user_type_dropdown = Dropdown(SCREEN_WIDTH // 4 - 90, 200, 180, 30, ["Admin", "Staff", "Customer"])
    username_box = InputBox(SCREEN_WIDTH // 2 - 90, 280, 180, 30, "Username")
    password_box = InputBox(SCREEN_WIDTH // 2 - 90, 360, 180, 30, "Password", password=True)
    login_button = Button(SCREEN_WIDTH // 2 - 90, 440, 180, 40, "Login")
    back_button = Button(50, 30, 100, 40, "Back", SOFT_PINK)
    logout_button = Button(SCREEN_WIDTH - 150, 30, 120, 50, "Logout")
    tables = list(TABLE_FIELDS.keys())
    table_dropdown = Dropdown(50, 100, 180, 30, tables)
    search_boxes = []
    insert_button = Button(0, 0, 100, 40, "Insert")
    update_button = Button(0, 0, 100, 40, "Update")
    delete_button = Button(0, 0, 100, 40, "Delete")
    table_data = []
    table_headers = []
    column_widths = []
    form_inputs = []
    form_submit_button = Button(SCREEN_WIDTH // 2 - 180, 450, 150, 40, "Submit")
    form_cancel_button = Button(SCREEN_WIDTH // 2 + 30, 450, 150, 40, "Cancel")
    form_action = None
    form_table = None
    selected_row = None
    order_inputs = [InputBox(50, 150 + i * 80, 180, 30, label) for i, label in enumerate(["Customer ID", "Item ID", "Quantity"])]
    place_order_button = Button(50, 400, 180, 40, "Place Order")
    borrow_inputs = [InputBox(SCREEN_WIDTH // 2 - 90, 150 + i * 80, 180, 30, label) for i, label in enumerate(["Copy ID", "Customer ID"])]
    borrow_button = Button(SCREEN_WIDTH // 2 - 90, 310, 180, 40, "Borrow Book")
    return_input = InputBox(SCREEN_WIDTH - 230, 150, 180, 30, "Copy ID")
    return_button = Button(SCREEN_WIDTH - 230, 230, 180, 40, "Return Book")
    transactions = []
    loyalty_points = 0
    events = []

    def update_input_boxes(table, action):
        form_inputs.clear()
        fields = TABLE_FIELDS[table]
        current_date = datetime.now().strftime("%Y-%m-%d")
        input_fields = fields
        if table == "Customers" and action == "insert":
            input_fields = [f for f in fields if f != "loyalty_points"]
        for i, field in enumerate(input_fields):
            password = "password" in field.lower()
            editable = True
            default_text = ""
            if field == "membership_start_date" and table == "Customers":
                if action == "insert":
                    default_text = current_date
                    editable = False
                elif action == "update":
                    editable = False
            if table == "Customers":
                x = 200 if i < 4 else 450
                y = 150 + (i * 60 if i < 4 else (i - 4) * 60)
            else:
                x = 300
                y = 150 + i * 60
            box = InputBox(x, y, 180, 30, field, password, editable)
            box.text = default_text
            form_inputs.append(box)

    def update_max_scroll(state):
        nonlocal max_h_scroll, max_v_scroll
        if state == "admin_main":
            total_width = sum(column_widths) + 250 if column_widths else SCREEN_WIDTH
            total_height = len(table_data) * 30 + 210
        else:
            total_width = SCREEN_WIDTH
            total_height = SCREEN_HEIGHT
        max_h_scroll = max(0, total_width - VISIBLE_WIDTH)
        max_v_scroll = max(0, total_height - (SCREEN_HEIGHT - 150))

    def fetch_table_data(table):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute(f"SELECT * FROM {table}")
                data = cursor.fetchall()
                return data
            except mysql.connector.Error as e:
                print(f"Fetch Error: {e}")
                return []
            finally:
                cursor.close()
                conn.close()
        return []

    def calculate_column_widths(table, data):
        nonlocal column_widths
        headers = TABLE_FIELDS[table]
        column_widths = []
        for i, header in enumerate(headers):
            max_width = small_font.size(header)[0] + 20
            for row in data:
                val = str(row[i]) if i < len(row) and row[i] is not None else ""
                max_width = max(max_width, small_font.size(val[:50])[0] + 20)
            column_widths.append(min(max_width, 300))

    def init_search_boxes():
        nonlocal search_boxes
        headers = table_headers
        search_boxes = []
        for i, header in enumerate(headers):
            box = InputBox(220 + sum(column_widths[:i]), 150, column_widths[i] - 10, 30, header)
            search_boxes.append(box)

    def login(username, password, user_type):
        conn = get_db_connection()
        if not conn:
            return None, None, "Database error"
        cursor = conn.cursor()
        try:
            if user_type == "Admin":
                if username == "admin" and password == "admin123":
                    return "Admin", "admin", ""
                return None, None, "Invalid admin credentials"
            table = "Staff" if user_type == "Staff" else "Customers"
            id_field = "staff_id" if user_type == "Staff" else "customer_id"
            cursor.execute(f"SELECT {id_field} FROM {table} WHERE username=%s AND password=%s", (username, password))
            result = cursor.fetchone()
            if result:
                return user_type, result[0], ""
            return None, None, f"Invalid {user_type.lower()} credentials"
        except mysql.connector.Error as e:
            return None, None, f"Error: {e}"
        finally:
            cursor.close()
            conn.close()

    running = True
    while running:
        ticks = clock.get_time()
        screen.fill(BLUSH_PINK)
        update_max_scroll(state)
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            if confirmation_popup and confirmation_popup.active:
                result = confirmation_popup.handle_event(event)
                if result is not None:
                    if result:
                        conn = get_db_connection()
                        if conn:
                            cursor = conn.cursor()
                            try:
                                table = table_dropdown.selected
                                id_col = {
                                    "Customers": "customer_id",
                                    "Staff": "staff_id",
                                    "Items": "item_id",
                                    "Orders": "order_id",
                                    "TransactionTypes": "type_id",
                                    "Transactions": "transaction_id",
                                    "BookTitles": "title_id",
                                    "BookCopies": "copy_id",
                                    "Artists": "artist_id",
                                    "MusicEvents": "event_id"
                                }[table]
                                cursor.execute(f"DELETE FROM {table} WHERE {id_col}=%s", (table_data[selected_row][0],))
                                conn.commit()
                                table_data = fetch_table_data(table)
                                calculate_column_widths(table, table_data)
                                init_search_boxes()
                                selected_row = None
                                message = "Deleted successfully"
                                message_color = SOFT_PINK
                                v_scroll = 0
                            except mysql.connector.Error as e:
                                message = f"Delete Error: {e}"
                                message_color = CORAL_PINK
                            finally:
                                cursor.close()
                                conn.close()
                    confirmation_popup = None
                continue
            if event.type == MOUSEBUTTONDOWN:
                pos = event.pos
                h_scroll_bar_rect = pygame.Rect(0, SCREEN_HEIGHT - 10, SCREEN_WIDTH, 10)
                v_scroll_bar_rect = pygame.Rect(SCREEN_WIDTH - 20, 150, 20, SCREEN_HEIGHT - 150)
                if h_scroll_bar_rect.collidepoint(pos):
                    dragging_h = True
                    thumb_width = (VISIBLE_WIDTH / (VISIBLE_WIDTH + max_h_scroll)) * SCREEN_WIDTH
                    thumb_pos = (h_scroll / (max_h_scroll + VISIBLE_WIDTH)) * SCREEN_WIDTH
                    thumb_rect = pygame.Rect(thumb_pos, SCREEN_HEIGHT - 10, thumb_width, 10)
                    if not thumb_rect.collidepoint(pos):
                        h_scroll = min(max_h_scroll, max(0, (pos[0] / SCREEN_WIDTH) * (max_h_scroll + VISIBLE_WIDTH) - thumb_width / 2))
                elif v_scroll_bar_rect.collidepoint(pos) and state == "admin_main":
                    dragging_v = True
                    thumb_height = ((SCREEN_HEIGHT - 150) / (max_v_scroll + (SCREEN_HEIGHT - 150))) * (SCREEN_HEIGHT - 150)
                    thumb_pos = (v_scroll / (max_v_scroll + (SCREEN_HEIGHT - 150))) * (SCREEN_HEIGHT - 150)
                    thumb_rect = pygame.Rect(SCREEN_WIDTH - 20, 150 + thumb_pos, 20, thumb_height)
                    if not thumb_rect.collidepoint(pos):
                        v_scroll = min(max_v_scroll, max(0, ((pos[1] - 150) / (SCREEN_HEIGHT - 150)) * (max_v_scroll + (SCREEN_HEIGHT - 150)) - thumb_height / 2))
            if event.type == MOUSEBUTTONUP:
                dragging_h = False
                dragging_v = False
            if event.type == MOUSEMOTION:
                pos = event.pos
                if dragging_h:
                    h_scroll = min(max_h_scroll, max(0, (pos[0] / SCREEN_WIDTH) * (max_h_scroll + VISIBLE_WIDTH)))
                if dragging_v:
                    v_scroll = min(max_v_scroll, max(0, ((pos[1] - 150) / (SCREEN_HEIGHT - 150)) * (max_v_scroll + (SCREEN_HEIGHT - 150))))
            if event.type == MOUSEWHEEL and state == "admin_main":
                if event.y > 0 and v_scroll > 0:
                    v_scroll -= 30
                elif event.y < 0 and v_scroll < max_v_scroll:
                    v_scroll += 30
            if state == "login_select":
                user_type_dropdown.handle_event(event)
                username_box.handle_event(event)
                password_box.handle_event(event)
                if event.type == MOUSEBUTTONDOWN and login_button.is_clicked(event.pos):
                    user_type, user_id, message = login(username_box.text, password_box.text, user_type_dropdown.selected)
                    message_color = CORAL_PINK if message else SOFT_PINK
                    if user_type:
                        if user_type == "Admin":
                            state = "admin_main"
                            table_data = fetch_table_data(table_dropdown.selected)
                            table_headers = TABLE_FIELDS[table_dropdown.selected]
                            calculate_column_widths(table_dropdown.selected, table_data)
                            init_search_boxes()
                        elif user_type == "Staff":
                            state = "staff_main"
                        elif user_type == "Customer":
                            state = "customer_main"
                        username_box.text = ""
                        password_box.text = ""
                if event.type == MOUSEMOTION:
                    user_type_dropdown.update(event.pos)
                    login_button.update(event.pos)
            elif state in ["admin_main", "staff_main", "customer_main"]:
                if event.type == MOUSEBUTTONDOWN:
                    if back_button.is_clicked(event.pos) or logout_button.is_clicked(event.pos):
                        state = "login_select"
                        user_type = None
                        user_id = None
                        table_data = []
                        search_boxes = []
                        column_widths = []
                        transactions = []
                        events = []
                        message = ""
                        confirmation_popup = None
                if event.type == MOUSEMOTION:
                    back_button.update(event.pos)
                    logout_button.update(event.pos)
                if state == "admin_main":
                    previous_table = table_dropdown.selected
                    table_dropdown.handle_event(event)
                    if table_dropdown.selected != previous_table:
                        table_data = fetch_table_data(table_dropdown.selected)
                        table_headers = TABLE_FIELDS[table_dropdown.selected]
                        calculate_column_widths(table_dropdown.selected, table_data)
                        init_search_boxes()
                        v_scroll = 0
                        selected_row = None
                    for i, box in enumerate(search_boxes):
                        if box.handle_event(event):
                            if event.type == KEYDOWN and (event.key == K_BACKSPACE or event.key in (K_LEFT, K_RIGHT) or event.unicode.isprintable()):
                                table_data = fetch_table_data(table_dropdown.selected)
                                filtered_data = [row for row in table_data if all(b.text.lower() in str(row[j]).lower() for j, b in enumerate(search_boxes) if b.text)]
                                table_data = filtered_data
                                calculate_column_widths(table_dropdown.selected, table_data)
                                v_scroll = 0
                        if event.type == MOUSEBUTTONDOWN and box.rect.collidepoint(event.pos):
                            for j, other_box in enumerate(search_boxes):
                                if j != i:
                                    other_box.active = False
                                    other_box.color = SHADOW_GRAY
                    if event.type == MOUSEBUTTONDOWN:
                        if insert_button.is_clicked(event.pos):
                            state = "admin_form"
                            form_action = "insert"
                            form_table = table_dropdown.selected
                            update_input_boxes(form_table, form_action)
                        elif update_button.is_clicked(event.pos) and selected_row is not None:
                            state = "admin_form"
                            form_action = "update"
                            form_table = table_dropdown.selected
                            update_input_boxes(form_table, form_action)
                            row_data = table_data[selected_row]
                            for i, box in enumerate(form_inputs):
                                field_index = TABLE_FIELDS[form_table].index(box.label)
                                if field_index < len(row_data) and box.editable:
                                    box.text = str(row_data[field_index]) if row_data[field_index] is not None else ""
                                elif box.label == "membership_start_date" and form_table == "Customers":
                                    box.text = str(row_data[field_index]) if row_data[field_index] is not None else ""
                        elif delete_button.is_clicked(event.pos) and selected_row is not None:
                            if table_dropdown.selected == "Customers":
                                customer_name = table_data[selected_row][1]
                                confirmation_popup = ConfirmationPopup(f"Confirm delete customer: {customer_name}?")
                            else:
                                conn = get_db_connection()
                                if conn:
                                    cursor = conn.cursor()
                                    try:
                                        table = table_dropdown.selected
                                        id_col = {
                                            "Customers": "customer_id",
                                            "Staff": "staff_id",
                                            "Items": "item_id",
                                            "Orders": "order_id",
                                            "TransactionTypes": "type_id",
                                            "Transactions": "transaction_id",
                                            "BookTitles": "title_id",
                                            "BookCopies": "copy_id",
                                            "Artists": "artist_id",
                                            "MusicEvents": "event_id"
                                        }[table]
                                        cursor.execute(f"DELETE FROM {table} WHERE {id_col}=%s", (table_data[selected_row][0],))
                                        conn.commit()
                                        table_data = fetch_table_data(table)
                                        calculate_column_widths(table, table_data)
                                        init_search_boxes()
                                        selected_row = None
                                        message = "Deleted successfully"
                                        message_color = SOFT_PINK
                                        v_scroll = 0
                                    except mysql.connector.Error as e:
                                        message = f"Delete Error: {e}"
                                        message_color = CORAL_PINK
                                    finally:
                                        cursor.close()
                                        conn.close()
                        for i, row in enumerate(table_data):
                            y = 210 + i * 30 - v_scroll
                            if 180 <= y <= SCREEN_HEIGHT - 100:
                                row_rect = pygame.Rect(220 - h_scroll, y, sum(column_widths), 30)
                                if row_rect.collidepoint(event.pos):
                                    selected_row = i
                                    break
                    if event.type == MOUSEMOTION:
                        table_dropdown.update(event.pos)
                        insert_button.update(event.pos)
                        update_button.update(event.pos)
                        delete_button.update(event.pos)
                elif state == "staff_main":
                    for box in order_inputs + borrow_inputs + [return_input]:
                        if box.handle_event(event):
                            for other_box in order_inputs + borrow_inputs + [return_input]:
                                if other_box != box:
                                    other_box.active = False
                                    other_box.color = SHADOW_GRAY
                    if event.type == MOUSEBUTTONDOWN:
                        if place_order_button.is_clicked(event.pos):
                            conn = get_db_connection()
                            if conn:
                                cursor = conn.cursor()
                                try:
                                    cursor.callproc("OrderPkg_PlaceOrder", (order_inputs[0].text or None, user_id, order_inputs[1].text or None, int(order_inputs[2].text or 0)))
                                    for result in cursor.stored_results():
                                        result.fetchall()
                                    conn.commit()
                                    message = "Order placed successfully"
                                    message_color = SOFT_PINK
                                    for box in order_inputs:
                                        box.text = ""
                                except (mysql.connector.Error, ValueError) as e:
                                    message = f"Order Error: {e}"
                                    message_color = CORAL_PINK
                                finally:
                                    cursor.close()
                                    conn.close()
                        elif borrow_button.is_clicked(event.pos):
                            if not borrow_inputs[0].text or not borrow_inputs[1].text:
                                message = "Please enter both Copy ID and Customer ID"
                                message_color = CORAL_PINK
                            else:
                                conn = get_db_connection()
                                if conn:
                                    cursor = conn.cursor()
                                    try:
                                        cursor.execute("SELECT current_reader FROM BookCopies WHERE copy_id=%s", (borrow_inputs[0].text,))
                                        copy_result = cursor.fetchone()
                                        if not copy_result:
                                            message = "Invalid Copy ID"
                                            message_color = CORAL_PINK
                                        elif copy_result[0] is not None:
                                            message = "Book already borrowed"
                                            message_color = CORAL_PINK
                                        else:
                                            cursor.execute("SELECT customer_id FROM Customers WHERE customer_id=%s", (borrow_inputs[1].text,))
                                            if not cursor.fetchone():
                                                message = "Invalid Customer ID"
                                                message_color = CORAL_PINK
                                            else:
                                                cursor.execute("SELECT transaction_id FROM Transactions WHERE customer_id=%s AND transaction_date = (SELECT MAX(transaction_date) FROM Transactions WHERE customer_id=%s)", (borrow_inputs[1].text, borrow_inputs[1].text))
                                                existing_transaction = cursor.fetchone()
                                                if existing_transaction:
                                                    cursor.execute("SELECT current_reader FROM BookCopies WHERE copy_id=%s", (borrow_inputs[0].text,))
                                                    if cursor.fetchone()[0] == borrow_inputs[1].text:
                                                        message = "Book already borrowed by this customer"
                                                        message_color = CORAL_PINK
                                                    else:
                                                        cursor.callproc("BookPkg_BorrowBook", (borrow_inputs[0].text, borrow_inputs[1].text))
                                                        for result in cursor.stored_results():
                                                            result.fetchall()
                                                        conn.commit()
                                                        cursor.execute("SELECT current_reader FROM BookCopies WHERE copy_id=%s", (borrow_inputs[0].text,))
                                                        if cursor.fetchone()[0] == borrow_inputs[1].text:
                                                            message = "Book borrowed successfully"
                                                            message_color = SOFT_PINK
                                                            for box in borrow_inputs:
                                                                box.text = ""
                                                        else:
                                                            message = "Failed to borrow book"
                                                            message_color = CORAL_PINK
                                                else:
                                                    cursor.callproc("BookPkg_BorrowBook", (borrow_inputs[0].text, borrow_inputs[1].text))
                                                    for result in cursor.stored_results():
                                                        result.fetchall()
                                                    conn.commit()
                                                    cursor.execute("SELECT current_reader FROM BookCopies WHERE copy_id=%s", (borrow_inputs[0].text,))
                                                    if cursor.fetchone()[0] == borrow_inputs[1].text:
                                                        message = "Book borrowed successfully"
                                                        message_color = SOFT_PINK
                                                        for box in borrow_inputs:
                                                            box.text = ""
                                                    else:
                                                        message = "Failed to borrow book"
                                                        message_color = CORAL_PINK
                                    except mysql.connector.Error as e:
                                        message = f"Borrow Error: {e}"
                                        message_color = CORAL_PINK
                                    finally:
                                        cursor.close()
                                        conn.close()
                        elif return_button.is_clicked(event.pos):
                            if not return_input.text:
                                message = "Please enter Copy ID"
                                message_color = CORAL_PINK
                            else:
                                conn = get_db_connection()
                                if conn:
                                    cursor = conn.cursor()
                                    try:
                                        cursor.callproc("BookPkg_ReturnBook", (return_input.text,))
                                        for result in cursor.stored_results():
                                            result.fetchall()
                                        conn.commit()
                                        message = "Book returned successfully"
                                        message_color = SOFT_PINK
                                        return_input.text = ""
                                    except mysql.connector.Error as e:
                                        message = f"Return Error: {e}"
                                        message_color = CORAL_PINK
                                    finally:
                                        cursor.close()
                                        conn.close()
                    if event.type == MOUSEMOTION:
                        place_order_button.update(event.pos)
                        borrow_button.update(event.pos)
                        return_button.update(event.pos)
                elif state == "customer_main":
                    if not transactions:
                        conn = get_db_connection()
                        if conn:
                            cursor = conn.cursor()
                            try:
                                cursor.callproc("CustomerPkg_GetCustomerTransactions", (user_id,))
                                for result in cursor.stored_results():
                                    transactions = result.fetchall()
                                cursor.execute("SELECT loyalty_points FROM Customers WHERE customer_id=%s", (user_id,))
                                result = cursor.fetchone()
                                loyalty_points = result[0] if result else 0
                                cursor.execute("SELECT me.event_id, a.artist_name, me.event_datetime, me.event_description FROM MusicEvents me JOIN Artists a ON me.artist_id = a.artist_id WHERE me.event_datetime >= NOW()")
                                events = cursor.fetchall()
                            except mysql.connector.Error as e:
                                message = f"DB Error: {e}"
                                message_color = CORAL_PINK
                            finally:
                                cursor.close()
                                conn.close()
            elif state == "admin_form":
                for i, box in enumerate(form_inputs):
                    if box.handle_event(event):
                        for j, other_box in enumerate(form_inputs):
                            if j != i:
                                other_box.active = False
                                other_box.color = SHADOW_GRAY
                        if event.type == KEYDOWN and event.key == K_RETURN:
                            conn = get_db_connection()
                            if conn:
                                cursor = conn.cursor()
                                try:
                                    table = form_table
                                    values = [box.text or None for box in form_inputs]
                                    if form_action == "insert":
                                        proc_map = {
                                            "Customers": ("CustomerPkg_InsertCustomer", ["customer_id", "name", "contact", "email", "username", "password", "membership_start_date", "dob"]),
                                            "Staff": ("StaffPkg_InsertStaff", ["staff_id", "name", "email", "username", "password", "position"]),
                                            "Items": ("ItemPkg_InsertItem", ["item_id", "item_name", "item_price", "category"]),
                                            "TransactionTypes": ("TransactionTypePkg_InsertTransactionType", ["type_id", "type_name"]),
                                            "BookTitles": ("BookTitlePkg_InsertBookTitle", ["title_id", "title", "author", "isbn", "genre", "num_copies"]),
                                            "BookCopies": ("BookCopyPkg_InsertBookCopy", ["copy_id", "title_id", "current_reader"]),
                                            "Artists": ("ArtistPkg_InsertArtist", ["artist_id", "artist_name", "contact", "genre", "notes"])
                                        }
                                        if table in proc_map:
                                            proc_name, fields = proc_map[table]
                                            cursor.callproc(proc_name, values[:len(fields)])
                                            for result in cursor.stored_results():
                                                result.fetchall()
                                        else:
                                            placeholders = ", ".join(["%s"] * len(TABLE_FIELDS[table]))
                                            columns = ", ".join(TABLE_FIELDS[table])
                                            cursor.execute(f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", values)
                                        conn.commit()
                                        message = "Inserted successfully"
                                        message_color = SOFT_PINK
                                    elif form_action == "update":
                                        update_map = {
                                            "Customers": ("CustomerPkg_UpdateCustomer", ["customer_id", "name", "contact", "email", "username", "password", "dob"])
                                        }
                                        if table in update_map:
                                            proc_name, fields = update_map[table]
                                            cursor.callproc(proc_name, values[:len(fields)])
                                            for result in cursor.stored_results():
                                                result.fetchall()
                                        else:
                                            set_clause = ", ".join([f"{col}=%s" for col in TABLE_FIELDS[table][1:]])
                                            cursor.execute(f"UPDATE {table} SET {set_clause} WHERE {TABLE_FIELDS[table][0]}=%s", values[1:] + [values[0]])
                                        conn.commit()
                                        message = "Updated successfully"
                                        message_color = SOFT_PINK
                                    table_data = fetch_table_data(table)
                                    calculate_column_widths(table, table_data)
                                    init_search_boxes()
                                    state = "admin_main"
                                    v_scroll = 0
                                except mysql.connector.Error as e:
                                    message = f"Form Error: {e}"
                                    message_color = CORAL_PINK
                                finally:
                                    cursor.close()
                                    conn.close()
                if event.type == MOUSEBUTTONDOWN:
                    if form_submit_button.is_clicked(event.pos):
                        conn = get_db_connection()
                        if conn:
                            cursor = conn.cursor()
                            try:
                                table = form_table
                                values = [box.text or None for box in form_inputs]
                                if form_action == "insert":
                                    proc_map = {
                                        "Customers": ("CustomerPkg_InsertCustomer", ["customer_id", "name", "contact", "email", "username", "password", "membership_start_date", "dob"]),
                                        "Staff": ("StaffPkg_InsertStaff", ["staff_id", "name", "email", "username", "password", "position"]),
                                        "Items": ("ItemPkg_InsertItem", ["item_id", "item_name", "item_price", "category"]),
                                        "TransactionTypes": ("TransactionTypePkg_InsertTransactionType", ["type_id", "type_name"]),
                                        "BookTitles": ("BookTitlePkg_InsertBookTitle", ["title_id", "title", "author", "isbn", "genre", "num_copies"]),
                                        "BookCopies": ("BookCopyPkg_InsertBookCopy", ["copy_id", "title_id", "current_reader"]),
                                        "Artists": ("ArtistPkg_InsertArtist", ["artist_id", "artist_name", "contact", "genre", "notes"])
                                    }
                                    if table in proc_map:
                                        proc_name, fields = proc_map[table]
                                        cursor.callproc(proc_name, values[:len(fields)])
                                        for result in cursor.stored_results():
                                            result.fetchall()
                                    else:
                                        placeholders = ", ".join(["%s"] * len(TABLE_FIELDS[table]))
                                        columns = ", ".join(TABLE_FIELDS[table])
                                        cursor.execute(f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", values)
                                    conn.commit()
                                    message = "Inserted successfully"
                                    message_color = SOFT_PINK
                                elif form_action == "update":
                                    update_map = {
                                        "Customers": ("CustomerPkg_UpdateCustomer", ["customer_id", "name", "contact", "email", "username", "password", "dob"])
                                    }
                                    if table in update_map:
                                        proc_name, fields = update_map[table]
                                        cursor.callproc(proc_name, values[:len(fields)])
                                        for result in cursor.stored_results():
                                            result.fetchall()
                                    else:
                                        set_clause = ", ".join([f"{col}=%s" for col in TABLE_FIELDS[table][1:]])
                                        cursor.execute(f"UPDATE {table} SET {set_clause} WHERE {TABLE_FIELDS[table][0]}=%s", values[1:] + [values[0]])
                                    conn.commit()
                                    message = "Updated successfully"
                                    message_color = SOFT_PINK
                                table_data = fetch_table_data(table)
                                calculate_column_widths(table, table_data)
                                init_search_boxes()
                                state = "admin_main"
                                v_scroll = 0
                            except mysql.connector.Error as e:
                                message = f"Form Error: {e}"
                                message_color = CORAL_PINK
                            finally:
                                cursor.close()
                                conn.close()
                    elif form_cancel_button.is_clicked(event.pos):
                        state = "admin_main"
                        message = ""
                if event.type == MOUSEMOTION:
                    form_submit_button.update(event.pos)
                    form_cancel_button.update(event.pos)
        header = header_font.render("Cafe Management System", True, DARK_GRAY)
        screen.blit(header, (SCREEN_WIDTH // 2 - header.get_width() // 2, 20))
        if state == "login_select":
            user_type_dropdown.draw(screen)
            username_box.draw(screen, ticks)
            password_box.draw(screen, ticks)
            login_button.draw(screen)
        elif state == "admin_main":
            table_dropdown.draw(screen)
            for i, box in enumerate(search_boxes):
                box.rect.x = 220 + sum(column_widths[:i]) - h_scroll
                box.rect.width = column_widths[i] - 10
                if 0 <= box.rect.x <= SCREEN_WIDTH:
                    box.draw(screen, ticks)
            x, y = 220 - h_scroll, 180
            for i, header in enumerate(table_headers):
                pygame.draw.rect(screen, PEACH, (x, y, column_widths[i], 30))
                pygame.draw.rect(screen, SHADOW_GRAY, (x, y, column_widths[i], 30), 1)
                text_surface = small_font.render(header, True, DARK_GRAY)
                screen.blit(text_surface, (x + 5, y + 5))
                x += column_widths[i]
            y += 30
            for i, row in enumerate(table_data):
                x = 220 - h_scroll
                y_pos = 210 + i * 30 - v_scroll
                if 180 <= y_pos <= SCREEN_HEIGHT - 100:
                    bg_color = LIGHT_GRAY if selected_row == i else WHITE
                    for j, val in enumerate(row):
                        if j < len(column_widths):
                            pygame.draw.rect(screen, bg_color, (x, y_pos, column_widths[j], 30))
                            pygame.draw.rect(screen, SHADOW_GRAY, (x, y_pos, column_widths[j], 30), 1)
                            text_surface = small_font.render(str(val)[:50], True, DARK_GRAY)
                            screen.blit(text_surface, (x + 5, y_pos + 5))
                            x += column_widths[j]
            table_height = 210 + len(table_data) * 30 - v_scroll
            button_y = min(table_height + 20, SCREEN_HEIGHT - 60)
            insert_button.rect.x = SCREEN_WIDTH - 330 - h_scroll
            insert_button.rect.y = button_y
            update_button.rect.x = SCREEN_WIDTH - 220 - h_scroll
            update_button.rect.y = button_y
            delete_button.rect.x = SCREEN_WIDTH - 110 - h_scroll
            delete_button.rect.y = button_y
            insert_button.draw(screen)
            update_button.draw(screen)
            delete_button.draw(screen)
            back_button.draw(screen)
            logout_button.draw(screen)
            if max_v_scroll > 0:
                thumb_height = ((SCREEN_HEIGHT - 150) / (max_v_scroll + (SCREEN_HEIGHT - 150))) * (SCREEN_HEIGHT - 150)
                thumb_pos = (v_scroll / (max_v_scroll + (SCREEN_HEIGHT - 150))) * (SCREEN_HEIGHT - 150)
                pygame.draw.rect(screen, SHADOW_GRAY, (SCREEN_WIDTH - 20, 150, 20, SCREEN_HEIGHT - 150))
                pygame.draw.rect(screen, CORAL_PINK, (SCREEN_WIDTH - 20, 150 + thumb_pos, 20, thumb_height))
        elif state == "admin_form":
            for box in form_inputs:
                box.draw(screen, ticks)
            form_submit_button.draw(screen)
            form_cancel_button.draw(screen)
            back_button.draw(screen)
        elif state == "staff_main":
            for box in order_inputs:
                box.draw(screen, ticks)
            place_order_button.draw(screen)
            for box in borrow_inputs:
                box.draw(screen, ticks)
            borrow_button.draw(screen)
            return_input.draw(screen, ticks)
            return_button.draw(screen)
            back_button.draw(screen)
            logout_button.draw(screen)
        elif state == "customer_main":
            back_button.draw(screen)
            logout_button.draw(screen)
            points_text = f"Loyalty points: {loyalty_points}"
            points_surface = font.render(points_text, True, DARK_GRAY)
            screen.blit(points_surface, (50, 150))
            trans_surf = small_font.render("Transaction History", True, DARK_GRAY)
            screen.blit(trans_surf, (50, 200))
            headers = ["ID", "Type", "Date", "Points"]
            x = 50
            for header in headers:
                text_surface = small_font.render(header, True, DARK_GRAY)
                screen.blit(text_surface, (x, 230))
                x += 200
            for i, row in enumerate(transactions):
                y = 260 + i * 30
                if 200 <= y <= SCREEN_HEIGHT - 50:
                    x = 50
                    for j, val in enumerate(row):
                        pygame.draw.rect(screen, WHITE, (x, y, 190, 30))
                        pygame.draw.rect(screen, SHADOW_GRAY, (x, y, 190, 30), 1)
                        text_surface = small_font.render(str(val)[:25], True, DARK_GRAY)
                        screen.blit(text_surface, (x + 5, y + 5))
                        x += 200
            events_surf = small_font.render("Upcoming Events", True, DARK_GRAY)
            screen.blit(events_surf, (50, 400))
            for i, event in enumerate(events):
                y = 430 + i * 70
                if 400 <= y <= SCREEN_HEIGHT - 50:
                    pygame.draw.rect(screen, DARKER_PINK, (50, y, 1000, 60), 0, border_radius=12)
                    text_surface = small_font.render(f"{event[1]} - {event[2]}: {event[3]}", True, WHITE)
                    screen.blit(text_surface, (60, y + 20))
        if message:
            message_surface = small_font.render(message, True, message_color)
            screen.blit(message_surface, (50, SCREEN_HEIGHT - 40))
        if max_h_scroll > 0:
            thumb_width = (VISIBLE_WIDTH / (VISIBLE_WIDTH + max_h_scroll)) * SCREEN_WIDTH
            thumb_pos = (h_scroll / (max_h_scroll + VISIBLE_WIDTH)) * SCREEN_WIDTH
            pygame.draw.rect(screen, SHADOW_GRAY, (0, SCREEN_HEIGHT - 10, SCREEN_WIDTH, 10))
            pygame.draw.rect(screen, CORAL_PINK, (thumb_pos, SCREEN_HEIGHT - 10, thumb_width, 10))
        if confirmation_popup and confirmation_popup.active:
            confirmation_popup.draw(screen)
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    import platform, asyncio
    async def main_async():
        main()
    if platform.system() == "Emscripten":
        asyncio.ensure_future(main_async())
    else:
        asyncio.run(main_async())