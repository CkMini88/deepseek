import sqlite3
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any, Tuple
import json
import os

class DatabaseManager:
    """Singleton database manager for the Supermarket Management System."""
    
    _instance = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._connection is None:
            self._connection = None
            self.db_path = "supermarket.db"
            self._init_connection()
    
    def _init_connection(self):
        """Initialize database connection with proper settings."""
        try:
            self._connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self._connection.row_factory = sqlite3.Row
            self._connection.execute("PRAGMA foreign_keys = ON")
            self._connection.execute("PRAGMA journal_mode = WAL")
            self._connection.execute("PRAGMA busy_timeout = 5000")
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")
            raise
    
    def get_connection(self):
        """Get the singleton database connection."""
        if self._connection is None:
            self._init_connection()
        return self._connection
    
    def close_connection(self):
        """Close the database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None

# Global database instance
_db_manager = DatabaseManager()

def get_db():
    """Get database connection for use in other modules."""
    return _db_manager.get_connection()

def init_database():
    """Initialize database tables and create default admin user."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Create tables
    cursor.executescript('''
    -- Users table
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'cashier',
        language_preference TEXT DEFAULT 'en',
        theme_preference TEXT DEFAULT 'light',
        last_login TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Categories table
    CREATE TABLE IF NOT EXISTS categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name_en TEXT NOT NULL UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Products table
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        barcode TEXT UNIQUE,
        name_en TEXT NOT NULL,
        category_id INTEGER,
        purchase_price REAL NOT NULL,
        selling_price REAL NOT NULL,
        current_stock INTEGER DEFAULT 0,
        expiry_date DATE,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_id) REFERENCES categories(category_id)
    );
    
    -- Loans table
    CREATE TABLE IF NOT EXISTS loans (
        loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
        person_name TEXT NOT NULL,
        loan_type TEXT NOT NULL CHECK(loan_type IN ('given', 'received')),
        total_amount REAL NOT NULL,
        remaining_amount REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'paid', 'overdue')),
        due_date DATE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        notes TEXT
    );
    
    -- Sales table
    CREATE TABLE IF NOT EXISTS sales (
        sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
        total_amount REAL NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        user_id INTEGER,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    );
    
    -- Sale items table (for detailed sales records)
    CREATE TABLE IF NOT EXISTS sale_items (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER,
        product_id INTEGER,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        total_price REAL NOT NULL,
        FOREIGN KEY (sale_id) REFERENCES sales(sale_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    );
    
    -- Activity logs table
    CREATE TABLE IF NOT EXISTS activity_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT NOT NULL,
        details TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    );
    
    -- Indexes for performance
    CREATE INDEX IF NOT EXISTS idx_products_barcode ON products(barcode);
    CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);
    CREATE INDEX IF NOT EXISTS idx_loans_type_status ON loans(loan_type, status);
    CREATE INDEX IF NOT EXISTS idx_sales_created ON sales(created_at);
    CREATE INDEX IF NOT EXISTS idx_activity_logs_user ON activity_logs(user_id);
    CREATE INDEX IF NOT EXISTS idx_activity_logs_timestamp ON activity_logs(timestamp);
    ''')
    
    # Insert default categories if empty
    cursor.execute("SELECT COUNT(*) FROM categories")
    if cursor.fetchone()[0] == 0:
        default_categories = [
            ('Fruits & Vegetables',),
            ('Dairy & Eggs',),
            ('Meat & Poultry',),
            ('Bakery',),
            ('Beverages',),
            ('Snacks',),
            ('Household',),
            ('Personal Care',)
        ]
        cursor.executemany("INSERT INTO categories (name_en) VALUES (?)", default_categories)
    
    # Create default admin user if not exists
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        password_hash = hash_password('admin123')
        cursor.execute('''
            INSERT INTO users (username, password_hash, full_name, role, language_preference)
            VALUES (?, ?, ?, ?, ?)
        ''', ('admin', password_hash, 'System Administrator', 'admin', 'en'))
    
    conn.commit()
    
    # Log initialization
    log_activity(1, "Database initialized")
    
    return True

def hash_password(password: str) -> str:
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    """
    Authenticate a user and return user data if successful.
    Returns None if authentication fails.
    """
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        password_hash = hash_password(password)
        cursor.execute('''
            SELECT user_id, username, full_name, role, language_preference, theme_preference
            FROM users 
            WHERE username = ? AND password_hash = ? AND role != 'inactive'
        ''', (username, password_hash))
        
        user = cursor.fetchone()
        
        if user:
            # Update last login
            cursor.execute('''
                UPDATE users 
                SET last_login = CURRENT_TIMESTAMP 
                WHERE user_id = ?
            ''', (user['user_id'],))
            conn.commit()
            
            # Log successful login
            log_activity(user['user_id'], "User logged in")
            
            return dict(user)
        return None
    except sqlite3.Error:
        return None

def load_users() -> List[Dict[str, Any]]:
    """Load all users from database."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT user_id, username, full_name, role, language_preference, 
               theme_preference, last_login, created_at
        FROM users
        ORDER BY created_at DESC
    ''')
    
    return [dict(row) for row in cursor.fetchall()]

def get_all_products(search: str = "", category_id: int = None) -> List[Dict[str, Any]]:
    """
    Get all products with optional search and category filter.
    """
    conn = get_db()
    cursor = conn.cursor()
    
    query = '''
        SELECT p.*, c.name_en as category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.category_id
        WHERE p.is_active = 1
    '''
    params = []
    
    if search:
        query += " AND (p.name_en LIKE ? OR p.barcode LIKE ?)"
        search_term = f"%{search}%"
        params.extend([search_term, search_term])
    
    if category_id:
        query += " AND p.category_id = ?"
        params.append(category_id)
    
    query += " ORDER BY p.name_en"
    
    cursor.execute(query, params)
    return [dict(row) for row in cursor.fetchall()]

def get_categories() -> List[Dict[str, Any]]:
    """Get all product categories."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT category_id, name_en
        FROM categories
        ORDER BY name_en
    ''')
    
    return [dict(row) for row in cursor.fetchall()]

def add_product(product_data: Dict[str, Any]) -> bool:
    """Add a new product to the database."""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO products 
            (barcode, name_en, category_id, purchase_price, selling_price, 
             current_stock, expiry_date, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            product_data.get('barcode'),
            product_data['name_en'],
            product_data.get('category_id'),
            product_data['purchase_price'],
            product_data['selling_price'],
            product_data.get('current_stock', 0),
            product_data.get('expiry_date'),
            product_data.get('is_active', 1)
        ))
        
        conn.commit()
        log_activity(product_data.get('user_id', 1), f"Added product: {product_data['name_en']}")
        return True
    except sqlite3.Error as e:
        print(f"Error adding product: {e}")
        return False

def update_product(product_id: int, product_data: Dict[str, Any]) -> bool:
    """Update an existing product."""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE products 
            SET barcode = ?, name_en = ?, category_id = ?, purchase_price = ?,
                selling_price = ?, current_stock = ?, expiry_date = ?, is_active = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE product_id = ?
        ''', (
            product_data.get('barcode'),
            product_data['name_en'],
            product_data.get('category_id'),
            product_data['purchase_price'],
            product_data['selling_price'],
            product_data.get('current_stock', 0),
            product_data.get('expiry_date'),
            product_data.get('is_active', 1),
            product_id
        ))
        
        conn.commit()
        log_activity(product_data.get('user_id', 1), f"Updated product ID: {product_id}")
        return True
    except sqlite3.Error as e:
        print(f"Error updating product: {e}")
        return False

def get_loan_summary() -> Dict[str, Any]:
    """
    Get summary statistics for loans.
    Returns dict with: total_given, total_received, active_given, 
    active_received, overdue_loans
    """
    conn = get_db()
    cursor = conn.cursor()
    
    summary = {}
    
    # Total given loans
    cursor.execute("SELECT SUM(total_amount) FROM loans WHERE loan_type = 'given'")
    summary['total_given'] = cursor.fetchone()[0] or 0
    
    # Total received loans
    cursor.execute("SELECT SUM(total_amount) FROM loans WHERE loan_type = 'received'")
    summary['total_received'] = cursor.fetchone()[0] or 0
    
    # Active given loans
    cursor.execute("""
        SELECT SUM(remaining_amount) 
        FROM loans 
        WHERE loan_type = 'given' AND status = 'active'
    """)
    summary['active_given'] = cursor.fetchone()[0] or 0
    
    # Active received loans
    cursor.execute("""
        SELECT SUM(remaining_amount) 
        FROM loans 
        WHERE loan_type = 'received' AND status = 'active'
    """)
    summary['active_received'] = cursor.fetchone()[0] or 0
    
    # Overdue loans
    cursor.execute("""
        SELECT COUNT(*) 
        FROM loans 
        WHERE status = 'overdue'
    """)
    summary['overdue_loans'] = cursor.fetchone()[0] or 0
    
    return summary

def load_loans(loan_type: str = None, status: str = None, search: str = "") -> List[Dict[str, Any]]:
    """
    Load loans with optional filters.
    """
    conn = get_db()
    cursor = conn.cursor()
    
    query = "SELECT * FROM loans WHERE 1=1"
    params = []
    
    if loan_type:
        query += " AND loan_type = ?"
        params.append(loan_type)
    
    if status:
        query += " AND status = ?"
        params.append(status)
    
    if search:
        query += " AND (person_name LIKE ? OR notes LIKE ?)"
        search_term = f"%{search}%"
        params.extend([search_term, search_term])
    
    query += " ORDER BY created_at DESC"
    
    cursor.execute(query, params)
    return [dict(row) for row in cursor.fetchall()]

def add_loan(loan_data: Dict[str, Any]) -> bool:
    """Add a new loan."""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO loans 
            (person_name, loan_type, total_amount, remaining_amount, 
             status, due_date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            loan_data['person_name'],
            loan_data['loan_type'],
            loan_data['total_amount'],
            loan_data['remaining_amount'],
            loan_data.get('status', 'active'),
            loan_data.get('due_date'),
            loan_data.get('notes', '')
        ))
        
        conn.commit()
        log_activity(loan_data.get('user_id', 1), 
                    f"Added {loan_data['loan_type']} loan for {loan_data['person_name']}")
        return True
    except sqlite3.Error as e:
        print(f"Error adding loan: {e}")
        return False

def update_loan(loan_id: int, loan_data: Dict[str, Any]) -> bool:
    """Update an existing loan."""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE loans 
            SET person_name = ?, loan_type = ?, total_amount = ?, 
                remaining_amount = ?, status = ?, due_date = ?, notes = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE loan_id = ?
        ''', (
            loan_data['person_name'],
            loan_data['loan_type'],
            loan_data['total_amount'],
            loan_data['remaining_amount'],
            loan_data.get('status', 'active'),
            loan_data.get('due_date'),
            loan_data.get('notes', ''),
            loan_id
        ))
        
        conn.commit()
        log_activity(loan_data.get('user_id', 1), f"Updated loan ID: {loan_id}")
        return True
    except sqlite3.Error as e:
        print(f"Error updating loan: {e}")
        return False

def log_activity(user_id: int, action: str, details: str = None):
    """Log user activity."""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO activity_logs (user_id, action, details)
            VALUES (?, ?, ?)
        ''', (user_id, action, details))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error logging activity: {e}")

def get_recent_activities(limit: int = 50) -> List[Dict[str, Any]]:
    """Get recent activity logs."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.*, u.username, u.full_name
        FROM activity_logs a
        LEFT JOIN users u ON a.user_id = u.user_id
        ORDER BY a.timestamp DESC
        LIMIT ?
    ''', (limit,))
    
    return [dict(row) for row in cursor.fetchall()]

def get_translations(lang: str = 'en') -> Dict[str, str]:
    """
    Get translations for the specified language.
    Returns a dictionary of key-value translations.
    """
    # Basic English translations (you can expand this with more languages)
    translations = {
        'en': {
            'login': 'Login',
            'username': 'Username',
            'password': 'Password',
            'dashboard': 'Dashboard',
            'inventory': 'Inventory',
            'sales': 'Sales',
            'loans': 'Loans',
            'reports': 'Reports',
            'settings': 'Settings',
            'logout': 'Logout',
            'product_name': 'Product Name',
            'category': 'Category',
            'price': 'Price',
            'stock': 'Stock',
            'actions': 'Actions',
            'add_product': 'Add Product',
            'edit_product': 'Edit Product',
            'delete_product': 'Delete Product',
            'save': 'Save',
            'cancel': 'Cancel',
            'search': 'Search',
            'total_sales': 'Total Sales',
            'today_sales': "Today's Sales",
            'active_loans': 'Active Loans',
            'low_stock': 'Low Stock Items',
            'loan_type': 'Loan Type',
            'person_name': 'Person Name',
            'amount': 'Amount',
            'status': 'Status',
            'due_date': 'Due Date',
            'add_loan': 'Add Loan',
            'edit_loan': 'Edit Loan',
            'given': 'Given',
            'received': 'Received',
            'active': 'Active',
            'paid': 'Paid',
            'overdue': 'Overdue',
            'users': 'Users',
            'roles': 'Roles',
            'themes': 'Themes',
            'languages': 'Languages',
            'dark_mode': 'Dark Mode',
            'light_mode': 'Light Mode'
        }
    }
    
    # Return requested language or fall back to English
    return translations.get(lang, translations['en'])

def get_dashboard_stats() -> Dict[str, Any]:
    """Get statistics for dashboard."""
    conn = get_db()
    cursor = conn.cursor()
    
    stats = {}
    
    # Today's sales
    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0) 
        FROM sales 
        WHERE DATE(created_at) = DATE('now')
    """)
    stats['today_sales'] = cursor.fetchone()[0]
    
    # Total sales
    cursor.execute("SELECT COALESCE(SUM(total_amount), 0) FROM sales")
    stats['total_sales'] = cursor.fetchone()[0]
    
    # Low stock products (less than 10)
    cursor.execute("SELECT COUNT(*) FROM products WHERE current_stock < 10 AND is_active = 1")
    stats['low_stock'] = cursor.fetchone()[0]
    
    # Active users count
    cursor.execute("SELECT COUNT(*) FROM users WHERE role != 'inactive'")
    stats['active_users'] = cursor.fetchone()[0]
    
    return stats

def create_sale(sale_data: Dict[str, Any], items: List[Dict[str, Any]]) -> bool:
    """
    Create a sale record with items.
    """
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Start transaction
        cursor.execute("BEGIN TRANSACTION")
        
        # Create sale record
        cursor.execute('''
            INSERT INTO sales (total_amount, user_id)
            VALUES (?, ?)
        ''', (sale_data['total_amount'], sale_data['user_id']))
        
        sale_id = cursor.lastrowid
        
        # Add sale items and update stock
        for item in items:
            cursor.execute('''
                INSERT INTO sale_items (sale_id, product_id, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?)
            ''', (sale_id, item['product_id'], item['quantity'], 
                  item['unit_price'], item['total_price']))
            
            # Update product stock
            cursor.execute('''
                UPDATE products 
                SET current_stock = current_stock - ?
                WHERE product_id = ?
            ''', (item['quantity'], item['product_id']))
        
        conn.commit()
        
        log_activity(sale_data['user_id'], 
                    f"Created sale #{sale_id} for ${sale_data['total_amount']:.2f}")
        return True
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error creating sale: {e}")
        return False

def get_sales_report(start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
    """
    Get sales report for a date range.
    """
    conn = get_db()
    cursor = conn.cursor()
    
    query = '''
        SELECT s.*, u.username, u.full_name,
               (SELECT COUNT(*) FROM sale_items si WHERE si.sale_id = s.sale_id) as item_count
        FROM sales s
        LEFT JOIN users u ON s.user_id = u.user_id
        WHERE 1=1
    '''
    params = []
    
    if start_date:
        query += " AND DATE(s.created_at) >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND DATE(s.created_at) <= ?"
        params.append(end_date)
    
    query += " ORDER BY s.created_at DESC"
    
    cursor.execute(query, params)
    return [dict(row) for row in cursor.fetchall()]

def backup_database(backup_path: str = None) -> bool:
    """
    Create a backup of the database.
    """
    try:
        if backup_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"backup_supermarket_{timestamp}.db"
        
        conn = get_db()
        backup_conn = sqlite3.connect(backup_path)
        
        # Use SQLite's backup API
        conn.backup(backup_conn)
        
        backup_conn.close()
        log_activity(1, f"Database backed up to {backup_path}")
        return True
    except Exception as e:
        print(f"Error backing up database: {e}")
        return False

# Initialize database when module is imported
if __name__ != "__main__":
    # Check if database needs initialization
    if not os.path.exists("supermarket.db"):
        init_database()
    else:
        # Update schema if needed (add new columns, etc.)
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            # Check if sale_items table exists (for backward compatibility)
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sale_items'")
            if not cursor.fetchone():
                init_database()
        except:
            pass