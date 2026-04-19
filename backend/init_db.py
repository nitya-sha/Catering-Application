import sqlite3
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def init_db():
    conn = sqlite3.connect("sri_caterers.db")
    conn.execute("PRAGMA foreign_keys = ON;")
    cur = conn.cursor()

    # ==========================================
    # 1. CREATE TABLES
    # ==========================================
    
    cur.execute("""
    CREATE TABLE IF NOT EXISTS USERS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone_number TEXT UNIQUE NOT NULL,
        role TEXT NOT NULL,
        password_hash TEXT,
        is_verified BOOLEAN DEFAULT 0
    )
    """)

    # UPDATED: Added category, removed stock_quantity
    cur.execute("""
    CREATE TABLE IF NOT EXISTS RETAIL_PRODUCTS_CATALOG (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        sku_code TEXT UNIQUE NOT NULL,
        item_name TEXT NOT NULL,
        description TEXT,
        price REAL NOT NULL,
        unit_measure TEXT NOT NULL,
        image_base64 TEXT,  -- NEW COLUMN FOR BASE64 IMAGES
        is_available BOOLEAN DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS CATERING_MENU_CATALOG (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT NOT NULL,
        course_category TEXT NOT NULL,
        sub_category TEXT NOT NULL,
        price REAL NOT NULL,
        is_mandatory BOOLEAN DEFAULT 0,
        is_available BOOLEAN DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS CATERING_FUNCTIONS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        function_name TEXT UNIQUE NOT NULL,
        is_multi_day BOOLEAN DEFAULT 0,
        remarks TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS FUNCTION_MENU_MAPPING (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        function_id INTEGER NOT NULL,
        menu_item_id INTEGER NOT NULL,
        is_default_selection BOOLEAN DEFAULT 0,
        FOREIGN KEY (function_id) REFERENCES CATERING_FUNCTIONS(id) ON DELETE CASCADE,
        FOREIGN KEY (menu_item_id) REFERENCES CATERING_MENU_CATALOG(id) ON DELETE CASCADE,
        UNIQUE(function_id, menu_item_id)
    )
    """)

    # UPDATED: Added created_at
    cur.execute("""
    CREATE TABLE IF NOT EXISTS SALES_LEADS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        function_id INTEGER NOT NULL,
        event_details TEXT,
        status TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES USERS(id),
        FOREIGN KEY (function_id) REFERENCES CATERING_FUNCTIONS(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS CATERING_ORDERS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lead_id INTEGER NOT NULL UNIQUE,
        total_bill_amount REAL,
        is_frozen BOOLEAN DEFAULT 0,
        FOREIGN KEY (lead_id) REFERENCES SALES_LEADS(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS MENU_VERSIONS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        version_number INTEGER NOT NULL,
        menu_json TEXT NOT NULL,
        saved_at TEXT NOT NULL,
        FOREIGN KEY (order_id) REFERENCES CATERING_ORDERS(id) ON DELETE CASCADE
    )
    """)

    # UPDATED: Added delivery_status
    cur.execute("""
    CREATE TABLE IF NOT EXISTS ORDER_PROCUREMENT (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL UNIQUE,
        shopping_list_text TEXT,
        total_material_cost REAL,
        delivery_status TEXT DEFAULT 'Pending', -- NEW COLUMN
        FOREIGN KEY (order_id) REFERENCES CATERING_ORDERS(id) ON DELETE CASCADE
    )
    """)

    # UPDATED: Added target_delivery_date
    cur.execute("""
    CREATE TABLE IF NOT EXISTS RETAIL_PRODUCTION_BATCHES (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date_range_start TEXT NOT NULL,
        date_range_end TEXT NOT NULL,
        aggregated_items_json TEXT,
        chef_shopping_list TEXT,
        total_batch_cost REAL,
        target_delivery_date TEXT,
        status TEXT NOT NULL
    )
    """)

    # UPDATED: Added created_at
    cur.execute("""
    CREATE TABLE IF NOT EXISTS RETAIL_ORDERS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        batch_id INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        delivery_date TEXT NOT NULL,
        delivery_address TEXT,
        total_cost REAL,
        status TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES USERS(id),
        FOREIGN KEY (batch_id) REFERENCES RETAIL_PRODUCTION_BATCHES(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS RETAIL_ORDER_ITEMS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        retail_order_id INTEGER NOT NULL,
        catalog_item_id INTEGER NOT NULL,
        quantity REAL NOT NULL,
        price_at_order REAL NOT NULL,
        FOREIGN KEY (retail_order_id) REFERENCES RETAIL_ORDERS(id) ON DELETE CASCADE,
        FOREIGN KEY (catalog_item_id) REFERENCES RETAIL_PRODUCTS_CATALOG(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS PAYMENTS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_type TEXT NOT NULL,
        reference_order_id INTEGER NOT NULL,
        amount_paid REAL NOT NULL,
        payment_type TEXT NOT NULL,
        payment_date TEXT NOT NULL
    )
    """)

    # ==========================================
    # 2. INSERT USERS, RETAIL PRODUCTS & FUNCTIONS
    # ==========================================

    users_data = [
        ('Prasanna', '9176563575', 'Admin', hash_password('22f1000322'), True),
        ('Ritwik', '9027435408', 'Admin', hash_password('22f1000120'), True),
        ('Nitya Sharma', '8950474501', 'Admin', hash_password('23f3003687'), True),
        ('Vijayakumar', '9940148697', 'Visitor', hash_password('21f1004356'), True)
    ]
    cur.executemany("INSERT OR IGNORE INTO USERS (name, phone_number, role, password_hash, is_verified) VALUES (?, ?, ?, ?, ?)", users_data)

    # NEW: Mock Data for Sweets and Savouries
    placeholder_img = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="

    retail_products_data = [
        # Signature Sweets
        ('Signature Sweets', 'SWT-001', 'Kasi Halwa', 'Traditional ash gourd halwa rich in pure ghee and saffron.', 350.0, '250g', placeholder_img, True),
        ('Signature Sweets', 'SWT-002', 'Pure Ghee Mysore Pak', 'Melt-in-your-mouth classic sweet made with premium desi ghee.', 280.0, '250g', placeholder_img, True),
        ('Signature Sweets', 'SWT-003', 'Motichoor Laddu', 'Soft, tiny gram flour pearls bound together with sugar and nuts.', 220.0, '250g', placeholder_img, True),
        ('Signature Sweets', 'SWT-004', 'Badam Halwa', 'Rich and dense almond fudge slowly cooked in milk and ghee.', 450.0, '250g', placeholder_img, True),
        ('Signature Sweets', 'SWT-005', 'Jangiri', 'Intricately piped urad dal batter, deep-fried and soaked in rose syrup.', 200.0, '250g', placeholder_img, True),
        
        # Savouries
        ('Savouries', 'SAV-001', 'Madras Mixture', 'A crunchy, spicy blend of sev, boondi, roasted peanuts, and curry leaves.', 180.0, '250g', placeholder_img, True),
        ('Savouries', 'SAV-002', 'Kai Murukku', 'Hand-twisted traditional crunchy snack made from rice flour and butter.', 220.0, '250g', placeholder_img, True),
        ('Savouries', 'SAV-003', 'Poondu Karasev (Garlic)', 'Spicy, thick gram flour strings infused with a punchy garlic flavor.', 160.0, '250g', placeholder_img, True),
        ('Savouries', 'SAV-004', 'Ribbon Pakoda', 'Thin, crispy, ribbon-shaped snacks flavored with mild spices.', 150.0, '250g', placeholder_img, True),
        ('Savouries', 'SAV-005', 'Thattai', 'Crispy, deep-fried flat rice flour discs with subtle hints of chili and dal.', 170.0, '250g', placeholder_img, True),
        
        # Festive Combos
        ('Festive Combos', 'CMB-001', 'Diwali Grand Sweets Box', 'An assorted 1kg collection of our premium signature sweets perfect for gifting.', 950.0, '1 Box (1kg)', placeholder_img, True),
        ('Festive Combos', 'CMB-002', 'Classic Savoury Sampler', 'A 750g mix of all our top-selling traditional crunchy savouries.', 650.0, '1 Box (750g)', placeholder_img, True)
    ]
    
    cur.execute("SELECT COUNT(*) FROM RETAIL_PRODUCTS_CATALOG")
    if cur.fetchone()[0] == 0:
        # UPDATED INSERT: Added image_base64
        cur.executemany("INSERT INTO RETAIL_PRODUCTS_CATALOG (category, sku_code, item_name, description, price, unit_measure, image_base64, is_available) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", retail_products_data)

    functions_data = [
        # Multi-Day Events
        ('Wedding', True, 'A beautiful union of two souls and the coming together of two families in joyous celebration.\nFrom vibrant traditional rituals to heartfelt vows, every moment is crafted to create lifelong memories.\nCapture the magic, love, and tradition of your special day with a seamless, elegant experience.'),
        ('School Annual Days', True, 'A spectacular showcase of student talent, academic achievements, and the vibrant spirit of the school community.\nFrom dynamic stage performances to award ceremonies, it is a proud milestone for parents, teachers, and students. Please note: If this event concludes on the same day it begins, you must enter the end date as the same day.'),
        ('Corporate Programs', True, 'Professionally curated events designed to foster team building, celebrate company milestones, and enhance corporate culture.\nDeliver a seamless and engaging experience for your employees, clients, and stakeholders with flawless execution. Please note: If this event concludes on the same day it begins, you must enter the end date as the same day.'),
        ('Poonal / Upanayanam - Sacred Thread Wearing Ceremony', True, 'A profound spiritual initiation ceremony where a young boy receives the sacred thread and the revered Gayatri Mantra.\nThis significant rite of passage beautifully marks the formal beginning of his lifelong educational and spiritual journey. Please note: If this event concludes on the same day it begins, you must enter the end date as the same day.'),
        
        # Single-Day Events
        ('Poochootal - Baby Shower 1', False, 'An intimate and fragrant celebration where the expectant mother is adorned with beautiful, fresh flowers.\nThis cherished tradition marks the joyful beginning of the maternal journey with blessings from close family and friends.\nCreate a heartwarming occasion to shower the mother-to-be with love, joy, and vibrant floral arrangements.'),
        ('Seemandham -  Baby Shower 2', False, 'A traditional blessing ceremony dedicated to ensuring the health, happiness, and safe delivery of the mother-to-be.\nSurrounded by loved ones, the expectant mother is adorned with beautiful bangles and showered with affection.\nCelebrate this divine maternal milestone with joyous chants, delicious feasts, and heartfelt family prayers.'),
        ('Sashtayabidapoorthy - 60th Birthday', False, 'A grand and auspicious milestone celebrating the completion of 60 fulfilling years of life, wisdom, and family.\nCouples joyfully renew their vows and seek divine blessings for continued health, peace, and prosperity.\nGather generations together to honor a lifetime of achievements and beautiful memories with reverence.'),
        ('Saadhabishegam -  80th birthday', False, 'A highly revered ceremony honoring the family patriarch or matriarch on their monumental 80th birthday.\nSymbolizing the rare milestone of witnessing a thousand full moons, it is a deeply sacred family gathering.\nCelebrate a beautiful legacy of love, devotion, and ancestral wisdom with profound gratitude and traditional rituals.'),
        ('Ayush Homam - 1st Birthday', False, "A sacred fire ritual performed on a child's first birthday to invoke blessings for a long, healthy, and prosperous life.\nSeek the divine grace of the deity of life to ward off negativity and beautifully ensure the child's well-being.\nLay a profound spiritual foundation for your little one, surrounded by the warmth and love of close family."),
        ('Engagement', False, 'The official and joyous announcement of a couple\'s beautiful decision to spend their lives together.\nAn exchange of rings and heartfelt promises, warmly celebrated with close family and dearest friends.\nSet the perfect, elegant tone for the upcoming wedding festivities with a memorable and romantic celebration.')
    ]
    cur.executemany("INSERT OR IGNORE INTO CATERING_FUNCTIONS (function_name, is_multi_day, remarks) VALUES (?, ?, ?)", functions_data)

    # ==========================================
    # 3. INSERT CATERING ITEMS
    # ==========================================
    
    menu_items_data = [
        # Breakfast
        ('Kasi Halwa', 'Breakfast', 'Sweet', 0.0, False, True),
        ('Rava Kesari', 'Breakfast', 'Sweet', 0.0, False, True),
        ('Idly', 'Breakfast', '', 0.0, False, True),
        ('Dosa', 'Breakfast', '', 0.0, False, True),
        ('Poori', 'Breakfast', '', 0.0, False, True),
        ('Pongal', 'Breakfast', '', 0.0, False, True),
        ('Idiyappam', 'Breakfast', '', 0.0, False, True),
        ('Vadacurry', 'Breakfast', '', 0.0, False, True),
        ('Masala Vada', 'Breakfast', 'Vadai', 0.0, False, True),
        ('Medhu Vada', 'Breakfast', 'Vadai', 0.0, False, True),

        # Lunch (Mandatory)
        ('Rice', 'Lunch', 'Mandatory Items', 0.0, True, True),
        ('Ghee', 'Lunch', 'Mandatory Items', 0.0, True, True),
        ('Paruppu', 'Lunch', 'Mandatory Items', 0.0, True, True),
        ('Vethalai Paaku', 'Lunch', 'Mandatory Items', 0.0, True, True),
        ('Vazhai Pazham Sakkara', 'Lunch', 'Mandatory Items', 0.0, True, True),
        
        # Lunch (Sambar & Veg)
        ('Paruppu Sambar', 'Lunch', 'Sambar', 0.0, False, True),
        ('Mor Kuzhambu', 'Lunch', 'Sambar', 0.0, False, True),
        ('Vatha Kuzhambu', 'Lunch', 'Sambar', 0.0, False, True),
        ('Poosanikkai Sambar', 'Lunch', 'Sambar', 0.0, False, True),
        ('Beans Paruppu Oosali', 'Lunch', 'Vegetables', 0.0, False, True),
        ('Urulai Kizhangu', 'Lunch', 'Vegetables', 0.0, False, True),
        ('Vazhakkai', 'Lunch', 'Vegetables', 0.0, False, True),
        ('National Poriyal (Cabbage, Carrot, Beans Mixed)', 'Lunch', 'Vegetables', 0.0, False, True),
        ('Kathirikkai', 'Lunch', 'Vegetables', 0.0, False, True),
        ('Others', 'Lunch', 'Vegetables', 0.0, False, True),
        
        # Lunch (Others)
        ('Poricha Kootu', 'Lunch', 'Kootu / Aviyal', 0.0, False, True),
        ('Pulippu Kootu', 'Lunch', 'Kootu / Aviyal', 0.0, False, True),
        ('Aviyal', 'Lunch', 'Kootu / Aviyal', 0.0, False, True),
        ('Thayir Vada', 'Lunch', 'Vadai', 0.0, False, True),
        ('Aamai Vada', 'Lunch', 'Vadai', 0.0, False, True),
        ('Ulundha Vada', 'Lunch', 'Vadai', 0.0, False, True),
        ('Appalam', 'Lunch', '', 0.0, False, True),
        ('Chips', 'Lunch', '', 0.0, False, True),
        ('Puliyodharai', 'Lunch', '', 0.0, False, True),
        ('Curd Rice / Curd', 'Lunch', '', 0.0, False, True),
        ('Pineapple Rasam', 'Lunch', 'Rasam', 0.0, False, True),
        ('Puli Rasam', 'Lunch', 'Rasam', 0.0, False, True),
        ('Badusha', 'Lunch', 'Sweet', 0.0, False, True),
        ('Mysore Pak', 'Lunch', 'Sweet', 0.0, False, True),
        ('Jaangiri', 'Lunch', 'Sweet', 0.0, False, True),
        ('Boondhi', 'Lunch', 'Kaaram', 0.0, False, True),
        ('Karasev', 'Lunch', 'Kaaram', 0.0, False, True),
        ('Buttersev', 'Lunch', 'Kaaram', 0.0, False, True),
        ('Mixture', 'Lunch', 'Kaaram', 0.0, False, True),
        ('Akaaaravadisal', 'Lunch', 'Payasam', 0.0, False, True),
        ('Paal Payasam', 'Lunch', 'Payasam', 0.0, False, True),
        ('Vethalai Payasam', 'Lunch', 'Payasam', 0.0, False, True),
        ('Ilaaneer Payasam', 'Lunch', 'Payasam', 0.0, False, True),
        ('Mango', 'Lunch', 'Oorgai', 0.0, False, True),
        ('Lemon', 'Lunch', 'Oorgai', 0.0, False, True),
        ('Narthangai', 'Lunch', 'Oorgai', 0.0, False, True),
        ('Aavakkai', 'Lunch', 'Oorgai', 0.0, False, True),

        # Lunch (Newly Added Variety Rices & Sweets)
        ('Sambar Saadham', 'Lunch', '', 0.0, False, True),
        ('Lemon Saadham', 'Lunch', '', 0.0, False, True),
        ('Thengai Saadham', 'Lunch', '', 0.0, False, True),
        ('Sarkara Pongal', 'Lunch', '', 0.0, False, True),

        # Evening Tiffin
        ('Pineapple Kesari', 'Evening Tiffin', 'Sweet', 0.0, False, True),
        ('Rava Kesari', 'Evening Tiffin', 'Sweet', 0.0, False, True),
        ('Ashoka Halwa', 'Evening Tiffin', 'Sweet', 0.0, False, True),
        ('Kichdy', 'Evening Tiffin', '', 0.0, False, True),
        ('Sevai', 'Evening Tiffin', '', 0.0, False, True),
        ('Bonda', 'Evening Tiffin', '', 0.0, False, True),
        ('Bajji', 'Evening Tiffin', '', 0.0, False, True),

        # Dinner
        ('Gobi 65', 'Dinner', 'Starters', 0.0, False, True),
        ('Mushroom 65', 'Dinner', 'Starters', 0.0, False, True),
        ('Panner 65', 'Dinner', 'Starters', 0.0, False, True),
        ('Veg Cutlet', 'Dinner', 'Starters', 0.0, False, True),
        ('Paneer Cutlet', 'Dinner', 'Starters', 0.0, False, True),
        ('Spring Roll', 'Dinner', 'Starters', 0.0, False, True),
        ('Babycorn Fry', 'Dinner', 'Starters', 0.0, False, True),
        ('Vegetable Soup', 'Dinner', 'Soups', 0.0, False, True),
        ('Mushroom Soup', 'Dinner', 'Soups', 0.0, False, True),
        ('Sweet Corn Soup', 'Dinner', 'Soups', 0.0, False, True),
        ('Tomato Soup', 'Dinner', 'Soups', 0.0, False, True),
        ('Gulab Jamun', 'Dinner', 'Sweet', 0.0, False, True),
        ('Badusha', 'Dinner', 'Sweet', 0.0, False, True),
        ('Rasamalai', 'Dinner', 'Sweet', 0.0, False, True),
        ('Basundi', 'Dinner', 'Sweet', 0.0, False, True),
        ('Carrot Halwa', 'Dinner', 'Sweet', 0.0, False, True),
        ('Poli', 'Dinner', 'Sweet', 0.0, False, True),
        ('Chapati & Gravy', 'Dinner', 'Main Course', 0.0, False, True),
        ('Naan & Gravy', 'Dinner', 'Main Course', 0.0, False, True),
        ('Parotta & Veg Saalna', 'Dinner', 'Main Course', 0.0, False, True),
        ('Fried Rice & Sauce', 'Dinner', 'Main Course', 0.0, False, True),
        ('Noodles & Sauce', 'Dinner', 'Main Course', 0.0, False, True),
        ('Biriyani & Raitha', 'Dinner', 'Main Course', 0.0, False, True),
        ('Pulao & Raitha', 'Dinner', 'Main Course', 0.0, False, True),
        ('Kuzhi Paniyaaram with Chutney & Sambar', 'Dinner', 'Main Course', 0.0, False, True),
        ('Adai Aviyal', 'Dinner', 'Main Course', 0.0, False, True),
        ('Idiyappam with White Kuruma', 'Dinner', 'Main Course', 0.0, False, True),
        ('Thayir Saadham & Mango Pickle', 'Dinner', 'Main Course', 0.0, False, True),
        ('Sambar Saadham', 'Dinner', 'Main Course', 0.0, False, True),
        ('Rasam Saadham', 'Dinner', 'Main Course', 0.0, False, True),
        ('Paneer Butter Masala', 'Dinner', 'Gravy', 0.0, False, True),
        ('Mixed Veg Curry', 'Dinner', 'Gravy', 0.0, False, True),
        ('Manchurian (Gobi, Mushroom, Paneer)', 'Dinner', 'Gravy', 0.0, False, True),
        ('Dal', 'Dinner', 'Gravy', 0.0, False, True),
        ('Urulai Kizhangu Kaara Curry', 'Dinner', 'Sides', 0.0, False, True),
        ('National Poriyal (Cabbage, Carrot, Beans Mixed)', 'Dinner', 'Sides', 0.0, False, True),
        ('Appalam / Fryums', 'Dinner', 'Sides', 0.0, False, True),
        ('Chips', 'Dinner', 'Sides', 0.0, False, True),
        ('Badam Milk', 'Dinner', 'Desserts', 0.0, False, True),

        # Stalls & Others
        ('Ice Cream Stall', 'Stalls', '', 0.0, False, True),
        ('Beeda Stall', 'Stalls', '', 0.0, False, True),
        ('Chaat Stall', 'Stalls', '', 0.0, False, True),
        ('Tea / Coffee Stall', 'Stalls', '', 0.0, False, True),
        ('Juice Stall', 'Stalls', '', 0.0, False, True),
        ('7 Round Kai Murukku', 'Seer Bakshanam', '', 0.0, False, True),
        ('Mullu Muruku', 'Seer Bakshanam', '', 0.0, False, True),
        ('Adhirasam', 'Seer Bakshanam', '', 0.0, False, True),
        ('Laddu', 'Seer Bakshanam', '', 0.0, False, True),
        ('Mysore Pak', 'Seer Bakshanam', '', 0.0, False, True),
        ('Thirattip Paal', 'Seer Bakshanam', '', 0.0, False, True),
        ('Ompudi', 'Seer Bakshanam', '', 0.0, False, True),
        ('Manoharam', 'Paruppu Thengai Koodu', '', 0.0, False, True),
        ('Laddu', 'Paruppu Thengai Koodu', '', 0.0, False, True),
        ('Verkadalai', 'Paruppu Thengai Koodu', '', 0.0, False, True),
        ('Mundiri', 'Paruppu Thengai Koodu', '', 0.0, False, True),
        ('Flowers', 'Other Services at Extra Cost (Not included in the Quotation)', '', 0.0, False, True),
        ('Kaasi Yaatra Things', 'Other Services at Extra Cost (Not included in the Quotation)', '', 0.0, False, True),
        ('Vaathiyar', 'Other Services at Extra Cost (Not included in the Quotation)', '', 0.0, False, True),
        ('DJ', 'Other Services at Extra Cost (Not included in the Quotation)', '', 0.0, False, True),
        ('Music', 'Other Services at Extra Cost (Not included in the Quotation)', '', 0.0, False, True),
        ('Nadaswaram', 'Other Services at Extra Cost (Not included in the Quotation)', '', 0.0, False, True)
    ]
    
    cur.execute("SELECT COUNT(*) FROM CATERING_MENU_CATALOG")
    if cur.fetchone()[0] == 0:
        cur.executemany("INSERT INTO CATERING_MENU_CATALOG (item_name, course_category, sub_category, price, is_mandatory, is_available) VALUES (?, ?, ?, ?, ?, ?)", menu_items_data)

    # ==========================================
    # 4. MAP FUNCTIONS TO ITEMS (ENGINE)
    # ==========================================
    
    # Fetch lookups to map text rules to IDs
    cur.execute("SELECT id, function_name FROM CATERING_FUNCTIONS")
    func_dict = {row[1]: row[0] for row in cur.fetchall()}
    
    cur.execute("SELECT id, item_name, course_category FROM CATERING_MENU_CATALOG")
    item_dict = {(row[1], row[2]): row[0] for row in cur.fetchall()}

    # Base Mandatory Lunch Defaults shared across many functions
    base_lunch_defaults = [
        ('Rice', 'Lunch'), ('Ghee', 'Lunch'), ('Paruppu', 'Lunch'), 
        ('Vethalai Paaku', 'Lunch'), ('Vazhai Pazham Sakkara', 'Lunch')
    ]

    # Rules Engine Configuration
    mapping_rules = {
        'Seemandham -  Baby Shower 2': {
            'mapped_categories': ['Breakfast', 'Lunch', 'Stalls', 'Paruppu Thengai Koodu', 'Other Services at Extra Cost (Not included in the Quotation)'],
            'mapped_specifics': [],
            'defaults': base_lunch_defaults + [
                ('Rava Kesari', 'Breakfast'), ('Idly', 'Breakfast'), ('Poori', 'Breakfast'), ('Pongal', 'Breakfast'), ('Medhu Vada', 'Breakfast'),
                ('Paruppu Sambar', 'Lunch'), ('National Poriyal (Cabbage, Carrot, Beans Mixed)', 'Lunch'), ('Poricha Kootu', 'Lunch'), 
                ('Thayir Vada', 'Lunch'), ('Appalam', 'Lunch'), ('Chips', 'Lunch'), ('Puli Rasam', 'Lunch'), ('Badusha', 'Lunch'), 
                ('Mixture', 'Lunch'), ('Puliyodharai', 'Lunch'), ('Paal Payasam', 'Lunch'), ('Aavakkai', 'Lunch'), ('Curd Rice / Curd', 'Lunch'),
                ('Beeda Stall', 'Stalls'), ('Juice Stall', 'Stalls'), ('Verkadalai', 'Paruppu Thengai Koodu')
            ]
        },
        'Sashtayabidapoorthy - 60th Birthday': {
            'mapped_categories': ['Breakfast', 'Lunch', 'Stalls', 'Paruppu Thengai Koodu', 'Other Services at Extra Cost (Not included in the Quotation)'],
            'mapped_specifics': [],
            'defaults': base_lunch_defaults + [
                ('Kasi Halwa', 'Breakfast'), ('Idly', 'Breakfast'), ('Poori', 'Breakfast'), ('Pongal', 'Breakfast'), ('Medhu Vada', 'Breakfast'),
                ('Paruppu Sambar', 'Lunch'), ('Mor Kuzhambu', 'Lunch'), ('Beans Paruppu Oosali', 'Lunch'), ('Vazhakkai', 'Lunch'), 
                ('Pulippu Kootu', 'Lunch'), ('Thayir Vada', 'Lunch'), ('Appalam', 'Lunch'), ('Chips', 'Lunch'), ('Puli Rasam', 'Lunch'), 
                ('Mysore Pak', 'Lunch'), ('Karasev', 'Lunch'), ('Puliyodharai', 'Lunch'), ('Akaaaravadisal', 'Lunch'), ('Mango', 'Lunch'), 
                ('Curd Rice / Curd', 'Lunch'), ('Beeda Stall', 'Stalls'), ('Tea / Coffee Stall', 'Stalls'), ('Mundiri', 'Paruppu Thengai Koodu')
            ]
        },
        'Saadhabishegam -  80th birthday': {
            'mapped_categories': ['Breakfast', 'Lunch', 'Stalls', 'Paruppu Thengai Koodu', 'Other Services at Extra Cost (Not included in the Quotation)'],
            'mapped_specifics': [],
            'defaults': base_lunch_defaults + [
                ('Kasi Halwa', 'Breakfast'), ('Idly', 'Breakfast'), ('Poori', 'Breakfast'), ('Pongal', 'Breakfast'), ('Medhu Vada', 'Breakfast'),
                ('Paruppu Sambar', 'Lunch'), ('Mor Kuzhambu', 'Lunch'), ('Beans Paruppu Oosali', 'Lunch'), ('Vazhakkai', 'Lunch'), 
                ('Pulippu Kootu', 'Lunch'), ('Thayir Vada', 'Lunch'), ('Appalam', 'Lunch'), ('Chips', 'Lunch'), ('Puli Rasam', 'Lunch'), 
                ('Jaangiri', 'Lunch'), ('Karasev', 'Lunch'), ('Puliyodharai', 'Lunch'), ('Akaaaravadisal', 'Lunch'), ('Mango', 'Lunch'), 
                ('Curd Rice / Curd', 'Lunch'), ('Beeda Stall', 'Stalls'), ('Tea / Coffee Stall', 'Stalls'), ('Laddu', 'Paruppu Thengai Koodu')
            ]
        },
        'Ayush Homam - 1st Birthday': {
            'mapped_categories': ['Lunch', 'Stalls', 'Paruppu Thengai Koodu', 'Other Services at Extra Cost (Not included in the Quotation)'],
            'mapped_specifics': [],
            'defaults': base_lunch_defaults + [
                ('Paruppu Sambar', 'Lunch'), ('Vatha Kuzhambu', 'Lunch'), ('Kathirikkai', 'Lunch'), ('Vazhakkai', 'Lunch'), 
                ('Poricha Kootu', 'Lunch'), ('Thayir Vada', 'Lunch'), ('Appalam', 'Lunch'), ('Chips', 'Lunch'), ('Puli Rasam', 'Lunch'), 
                ('Jaangiri', 'Lunch'), ('Karasev', 'Lunch'), ('Puliyodharai', 'Lunch'), ('Akaaaravadisal', 'Lunch'), ('Mango', 'Lunch'), 
                ('Curd Rice / Curd', 'Lunch'), ('Manoharam', 'Paruppu Thengai Koodu')
            ]
        },
        'Engagement': {
            'mapped_categories': ['Breakfast', 'Lunch', 'Dinner', 'Evening Tiffin', 'Stalls', 'Paruppu Thengai Koodu', 'Other Services at Extra Cost (Not included in the Quotation)'],
            'mapped_specifics': [],
            'defaults': base_lunch_defaults + [
                ('Rava Kesari', 'Breakfast'), ('Idly', 'Breakfast'), ('Poori', 'Breakfast'), ('Pongal', 'Breakfast'), ('Medhu Vada', 'Breakfast'),
                ('Paruppu Sambar', 'Lunch'), ('Mor Kuzhambu', 'Lunch'), ('Beans Paruppu Oosali', 'Lunch'), ('Vazhakkai', 'Lunch'), 
                ('Pulippu Kootu', 'Lunch'), ('Thayir Vada', 'Lunch'), ('Appalam', 'Lunch'), ('Chips', 'Lunch'), ('Puli Rasam', 'Lunch'), 
                ('Jaangiri', 'Lunch'), ('Karasev', 'Lunch'), ('Puliyodharai', 'Lunch'), ('Akaaaravadisal', 'Lunch'), ('Mango', 'Lunch'), 
                ('Curd Rice / Curd', 'Lunch'), ('Pineapple Kesari', 'Evening Tiffin'), ('Sevai', 'Evening Tiffin'), ('Bajji', 'Evening Tiffin'),
                ('Gobi 65', 'Dinner'), ('Paneer Cutlet', 'Dinner'), ('Sweet Corn Soup', 'Dinner'), ('Badusha', 'Dinner'), 
                ('Rasamalai', 'Dinner'), ('Chapati & Gravy', 'Dinner'), ('Biriyani & Raitha', 'Dinner'), 
                ('Kuzhi Paniyaaram with Chutney & Sambar', 'Dinner'), ('Adai Aviyal', 'Dinner'), ('Idiyappam with White Kuruma', 'Dinner'), 
                ('Thayir Saadham & Mango Pickle', 'Dinner'), ('Paneer Butter Masala', 'Dinner'), ('Mixed Veg Curry', 'Dinner'), 
                ('National Poriyal (Cabbage, Carrot, Beans Mixed)', 'Dinner'), ('Badam Milk', 'Dinner'),
                ('Beeda Stall', 'Stalls'), ('Tea / Coffee Stall', 'Stalls'), ('Laddu', 'Paruppu Thengai Koodu')
            ]
        },
        'Poochootal - Baby Shower 1': {
            'mapped_categories': ['Paruppu Thengai Koodu'],
            'mapped_specifics': [
                ('Sambar Saadham', 'Lunch'), ('Lemon Saadham', 'Lunch'), ('Thengai Saadham', 'Lunch'), 
                ('Mango', 'Lunch'), ('Sarkara Pongal', 'Lunch'), ('Puliyodharai', 'Lunch'), ('Curd Rice / Curd', 'Lunch')
            ],
            'defaults': [('Sambar Saadham', 'Lunch'), ('Lemon Saadham', 'Lunch')]
        }
    }

    insert_mappings = []

    # Process rules engine
    for func_name, rules in mapping_rules.items():
        if func_name not in func_dict:
            continue
        f_id = func_dict[func_name]
        
        # 1. Gather all items to map for this function
        items_to_map = set()
        for item_key, i_id in item_dict.items():
            item_name, item_category = item_key
            if item_category in rules['mapped_categories']:
                items_to_map.add(item_key)
            if item_key in rules['mapped_specifics']:
                items_to_map.add(item_key)
                
        # 2. Build the insert row (f_id, i_id, is_default)
        for item_key in items_to_map:
            i_id = item_dict.get(item_key)
            is_default = 1 if item_key in rules['defaults'] else 0
            insert_mappings.append((f_id, i_id, is_default))

    # Insert into database using INSERT OR IGNORE due to UNIQUE constraint
    cur.executemany("""
        INSERT OR IGNORE INTO FUNCTION_MENU_MAPPING (function_id, menu_item_id, is_default_selection) 
        VALUES (?, ?, ?)
    """, insert_mappings)

    conn.commit()
    conn.close()
    print("Database schema created and complex mapping initialized successfully.")

if __name__ == "__main__":
    init_db()