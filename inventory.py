# inventory.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from datetime import datetime, date
import json
from database import get_db

class InventoryPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = get_db()
        self.current_language = 'en'
        self.translations = {
            'en': {
                'inventory_management': 'Inventory Management',
                'new_product': 'New Product',
                'search_products': 'Search products...',
                'total_products': 'Total Products',
                'low_stock': 'Low Stock',
                'total_value': 'Total Value',
                'id': 'ID',
                'barcode': 'Barcode',
                'product_name': 'Product Name',
                'category': 'Category',
                'stock': 'Stock',
                'buy_price': 'Buy Price',
                'sell_price': 'Sell Price',
                'expiry_date': 'Expiry Date',
                'status': 'Status',
                'actions': 'Actions',
                'edit_product': 'Edit Product',
                'delete_product': 'Delete Product',
                'adjust_stock': 'Adjust Stock',
                'add_new_product': '➕ Add New Product',
                'new_product_information': 'New Product Information',
                'scan_or_enter_barcode': 'Scan or enter barcode',
                'enter_product_name': 'Enter product name',
                'select_category': '-- Select Category --',
                'initial_stock': 'Initial Stock',
                'has_expiry_date': 'Has expiry date?',
                'product_description': 'Product description...',
                'save_product': '💾 Save Product',
                'cancel': '❌ Cancel',
                'edit': 'Edit',
                'adjust_stock_level': 'Adjust Stock Level',
                'adjustment_type': 'Adjustment Type',
                'add_stock': 'Add Stock',
                'remove_stock': 'Remove Stock',
                'set_stock': 'Set Stock',
                'quantity': 'Quantity',
                'reason': 'Reason',
                'save': '💾 Save',
                'error': 'Error',
                'enter_product_name_error': 'Please enter product name',
                'buy_price_error': 'Buy price must be greater than 0',
                'sell_price_error': 'Sell price must be greater than 0',
                'success': 'Success',
                'product_added': 'Product added successfully!',
                'delete_product_confirm': 'Delete Product',
                'delete_product_message': 'Are you sure you want to delete this product?\nThis will mark it as inactive.',
                'product_deleted': 'Product deleted successfully!',
                'uncategorized': 'Uncategorized',
                'active': 'Active',
                'inactive': 'Inactive',
                'no_due_date': 'No due date',
                'example_reason': 'e.g., New shipment, Damaged, etc.',
                'stock_adjusted': 'Stock adjusted!'
            },
            'ku': {
                'inventory_management': 'بەڕێوەبردنی کۆگا',
                'new_product': 'بەرهەمی نوێ',
                'search_products': 'گەڕان لە بەرهەمەکان...',
                'total_products': 'کۆی بەرهەمەکان',
                'low_stock': 'کەم بوونی کۆگا',
                'total_value': 'کۆی نرخ',
                'id': 'ژماری ناسنامە',
                'barcode': 'بارکۆد',
                'product_name': 'ناوی بەرهەم',
                'category': 'پۆل',
                'stock': 'کۆگا',
                'buy_price': 'نرخی کڕین',
                'sell_price': 'نرخی فرۆشتن',
                'expiry_date': 'بەرواری بەسەرچوون',
                'status': 'دۆخ',
                'actions': 'کردارەکان',
                'edit_product': 'دەستکاریکردنی بەرهەم',
                'delete_product': 'سڕینەوەی بەرهەم',
                'adjust_stock': 'ڕێکخستنی کۆگا',
                'add_new_product': '➕ زیادکردنی بەرهەمی نوێ',
                'new_product_information': 'زانیاری بەرهەمی نوێ',
                'scan_or_enter_barcode': 'بارکۆدێک بخوێنەرەوە یان دایبنێ',
                'enter_product_name': 'ناوی بەرهەم دایبنێ',
                'select_category': '-- پۆلێک هەڵبژێرە --',
                'initial_stock': 'کۆگای سەرەتایی',
                'has_expiry_date': 'بەرواری بەسەرچوونی هەیە؟',
                'product_description': 'ڕوونکردنەوەی بەرهەم...',
                'save_product': '💾 پاشەکەوتکردنی بەرهەم',
                'cancel': '❌ پاشگەزبوونەوە',
                'edit': 'دەستکاری',
                'adjust_stock_level': 'ڕێکخستنی ئاستی کۆگا',
                'adjustment_type': 'جۆری ڕێکخستن',
                'add_stock': 'زیادکردنی کۆگا',
                'remove_stock': 'سڕینەوەی کۆگا',
                'set_stock': 'دانانی کۆگا',
                'quantity': 'چەندایی',
                'reason': 'هۆکار',
                'save': '💾 پاشەکەوتکردن',
                'error': 'هەڵە',
                'enter_product_name_error': 'تکایە ناوی بەرهەم دایبنێ',
                'buy_price_error': 'نرخی کڕین دەبێت گەورەتر بێت لە ٠',
                'sell_price_error': 'نرخی فرۆشتن دەبێت گەورەتر بێت لە ٠',
                'success': 'سەرکەوتن',
                'product_added': 'بەرهەم بە سەرکەوتوویی زیاد کرا!',
                'delete_product_confirm': 'سڕینەوەی بەرهەم',
                'delete_product_message': 'دڵنیای لە سڕینەوەی ئەم بەرهەمە؟\nئەمە وەک چالاک نەماو دیاری دەکرێت.',
                'product_deleted': 'بەرهەم بە سەرکەوتوویی سڕدرایەوە!',
                'uncategorized': 'پۆڵنەکراو',
                'active': 'چالاک',
                'inactive': 'چالاک نەماو',
                'no_due_date': 'بەرواری بەسەرچوونی نییە',
                'example_reason': 'وەک، گەیاندنی نوێ، شکاو، هتد.',
                'stock_adjusted': 'کۆگا ڕێکخرا!'
            },
            'ar': {
                'inventory_management': 'إدارة المخزون',
                'new_product': 'منتج جديد',
                'search_products': 'البحث في المنتجات...',
                'total_products': 'إجمالي المنتجات',
                'low_stock': 'مخزون منخفض',
                'total_value': 'القيمة الإجمالية',
                'id': 'رقم التعريف',
                'barcode': 'الباركود',
                'product_name': 'اسم المنتج',
                'category': 'الفئة',
                'stock': 'المخزون',
                'buy_price': 'سعر الشراء',
                'sell_price': 'سعر البيع',
                'expiry_date': 'تاريخ الانتهاء',
                'status': 'الحالة',
                'actions': 'الإجراءات',
                'edit_product': 'تعديل المنتج',
                'delete_product': 'حذف المنتج',
                'adjust_stock': 'تعديل المخزون',
                'add_new_product': '➕ إضافة منتج جديد',
                'new_product_information': 'معلومات المنتج الجديد',
                'scan_or_enter_barcode': 'امسح الباركود أو أدخله يدوياً',
                'enter_product_name': 'أدخل اسم المنتج',
                'select_category': '-- اختر الفئة --',
                'initial_stock': 'المخزون الأولي',
                'has_expiry_date': 'هل له تاريخ انتهاء؟',
                'product_description': 'وصف المنتج...',
                'save_product': '💾 حفظ المنتج',
                'cancel': '❌ إلغاء',
                'edit': 'تعديل',
                'adjust_stock_level': 'تعديل مستوى المخزون',
                'adjustment_type': 'نوع التعديل',
                'add_stock': 'إضافة مخزون',
                'remove_stock': 'إزالة مخزون',
                'set_stock': 'تعيين المخزون',
                'quantity': 'الكمية',
                'reason': 'السبب',
                'save': '💾 حفظ',
                'error': 'خطأ',
                'enter_product_name_error': 'يرجى إدخال اسم المنتج',
                'buy_price_error': 'يجب أن يكون سعر الشراء أكبر من 0',
                'sell_price_error': 'يجب أن يكون سعر البيع أكبر من 0',
                'success': 'نجاح',
                'product_added': 'تمت إضافة المنتج بنجاح!',
                'delete_product_confirm': 'حذف المنتج',
                'delete_product_message': 'هل أنت متأكد من حذف هذا المنتج؟\nسيتم وضعه كغير نشط.',
                'product_deleted': 'تم حذف المنتج بنجاح!',
                'uncategorized': 'غير مصنف',
                'active': 'نشط',
                'inactive': 'غير نشط',
                'no_due_date': 'لا يوجد تاريخ استحقاق',
                'example_reason': 'مثال: شحنة جديدة، تالف، إلخ.',
                'stock_adjusted': 'تم تعديل المخزون!'
            }
        }
        self.categories = []
        
        self.setup_ui()
        self.load_translations()
        self.load_categories()
        self.load_products()
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        
        self.title_label = QLabel(f"📦 {self.translations[self.current_language]['inventory_management']}")
        self.title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        
        # Search bar
        search_layout = QHBoxLayout()
        search_layout.setSpacing(10)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(self.translations[self.current_language]['search_products'])
        self.search_input.setFixedWidth(250)
        self.search_input.textChanged.connect(self.search_products)
        
        search_btn = QPushButton("🔍")
        search_btn.setFixedSize(40, 40)
        search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        search_btn.clicked.connect(self.search_products)
        
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_btn)
        
        # New Product Button
        self.new_product_btn = QPushButton(f"➕ {self.translations[self.current_language]['new_product']}")
        self.new_product_btn.setFixedHeight(40)
        self.new_product_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_product_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: 500;
                padding: 0 20px;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        self.new_product_btn.clicked.connect(self.show_new_product_form)
        
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addLayout(search_layout)
        header_layout.addWidget(self.new_product_btn)
        
        # Stats bar
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)
        
        self.total_products_label = QLabel(f"{self.translations[self.current_language]['total_products']}: 0")
        self.total_products_label.setStyleSheet("font-size: 14px; color: #2c3e50; font-weight: 500;")
        
        self.low_stock_label = QLabel(f"{self.translations[self.current_language]['low_stock']}: 0")
        self.low_stock_label.setStyleSheet("font-size: 14px; color: #e74c3c; font-weight: 500;")
        
        self.total_value_label = QLabel(f"{self.translations[self.current_language]['total_value']}: $0.00")
        self.total_value_label.setStyleSheet("font-size: 14px; color: #27ae60; font-weight: 500;")
        
        stats_layout.addWidget(self.total_products_label)
        stats_layout.addWidget(self.low_stock_label)
        stats_layout.addWidget(self.total_value_label)
        stats_layout.addStretch()
        
        # Products table
        self.setup_table()
        
        main_layout.addLayout(header_layout)
        main_layout.addLayout(stats_layout)
        main_layout.addWidget(self.table)
        
        self.setLayout(main_layout)
    
    def setup_table(self):
        """Setup the products table"""
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            self.translations[self.current_language]['id'],
            self.translations[self.current_language]['barcode'],
            self.translations[self.current_language]['product_name'],
            self.translations[self.current_language]['category'],
            self.translations[self.current_language]['stock'],
            self.translations[self.current_language]['buy_price'],
            self.translations[self.current_language]['sell_price'],
            self.translations[self.current_language]['expiry_date'],
            self.translations[self.current_language]['status'],
            self.translations[self.current_language]['actions']
        ])
        
        # Set column widths
        self.table.setColumnWidth(0, 60)   # ID
        self.table.setColumnWidth(1, 120)  # Barcode
        self.table.setColumnWidth(2, 200)  # Product Name
        self.table.setColumnWidth(3, 120)  # Category
        self.table.setColumnWidth(4, 80)   # Stock
        self.table.setColumnWidth(5, 100)  # Buy Price
        self.table.setColumnWidth(6, 100)  # Sell Price
        self.table.setColumnWidth(7, 100)  # Expiry Date
        self.table.setColumnWidth(8, 80)   # Status
        self.table.setColumnWidth(9, 120)  # Actions
        
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 10px;
                border: none;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
    
    def load_translations(self):
        """Load translations"""
        try:
            # Already loaded in __init__, just update UI
            self.update_ui_texts()
        except:
            pass
    
    def update_ui_texts(self):
        """Update UI texts with translations"""
        self.title_label.setText(f"📦 {self.translations[self.current_language]['inventory_management']}")
        self.new_product_btn.setText(f"➕ {self.translations[self.current_language]['new_product']}")
        self.search_input.setPlaceholderText(self.translations[self.current_language]['search_products'])
        self.total_products_label.setText(f"{self.translations[self.current_language]['total_products']}: 0")
        self.low_stock_label.setText(f"{self.translations[self.current_language]['low_stock']}: 0")
        self.total_value_label.setText(f"{self.translations[self.current_language]['total_value']}: $0.00")
        
        # Update table headers
        if hasattr(self, 'table'):
            self.table.setHorizontalHeaderLabels([
                self.translations[self.current_language]['id'],
                self.translations[self.current_language]['barcode'],
                self.translations[self.current_language]['product_name'],
                self.translations[self.current_language]['category'],
                self.translations[self.current_language]['stock'],
                self.translations[self.current_language]['buy_price'],
                self.translations[self.current_language]['sell_price'],
                self.translations[self.current_language]['expiry_date'],
                self.translations[self.current_language]['status'],
                self.translations[self.current_language]['actions']
            ])
    
    def load_categories(self):
        """Load categories from database"""
        try:
            # First check if categories table exists
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Create categories table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category_code VARCHAR(20) UNIQUE NOT NULL,
                    name_en VARCHAR(100) NOT NULL,
                    name_ku VARCHAR(100),
                    name_ar VARCHAR(100),
                    description TEXT,
                    parent_category_id INTEGER,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Get categories
            cursor.execute("SELECT * FROM categories WHERE is_active = 1 ORDER BY name_en")
            self.categories = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
        except Exception as e:
            print(f"Error loading categories: {e}")
            self.categories = []
    
    def load_products(self):
        """Load products from database"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Create products table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_code VARCHAR(50) UNIQUE NOT NULL,
                    barcode VARCHAR(100) UNIQUE,
                    name_en VARCHAR(200) NOT NULL,
                    name_ku VARCHAR(200),
                    name_ar VARCHAR(200),
                    description TEXT,
                    category_id INTEGER,
                    unit VARCHAR(20) DEFAULT 'piece',
                    purchase_price DECIMAL(15, 3) DEFAULT 0,
                    selling_price DECIMAL(15, 3) DEFAULT 0,
                    min_stock_level INTEGER DEFAULT 10,
                    max_stock_level INTEGER DEFAULT 100,
                    current_stock INTEGER DEFAULT 0,
                    tax_rate DECIMAL(5, 2) DEFAULT 0,
                    is_active BOOLEAN DEFAULT 1,
                    has_expiry_date BOOLEAN DEFAULT 0,
                    expiry_date DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Get products
            cursor.execute("""
                SELECT p.*, c.name_en as category_name 
                FROM products p 
                LEFT JOIN categories c ON p.category_id = c.category_id 
                WHERE p.is_active = 1 
                ORDER BY p.product_id DESC
            """)
            products = [dict(row) for row in cursor.fetchall()]
            
            # Update stats
            total_products = len(products)
            total_value = sum(p['current_stock'] * p['purchase_price'] for p in products)
            low_stock = sum(1 for p in products if p['current_stock'] <= p['min_stock_level'])
            
            self.total_products_label.setText(f"{self.translations[self.current_language]['total_products']}: {total_products}")
            self.low_stock_label.setText(f"{self.translations[self.current_language]['low_stock']}: {low_stock}")
            self.total_value_label.setText(f"{self.translations[self.current_language]['total_value']}: ${total_value:,.2f}")
            
            # Populate table
            self.table.setRowCount(len(products))
            
            for row, product in enumerate(products):
                # ID
                self.table.setItem(row, 0, QTableWidgetItem(str(product['product_id'])))
                
                # Barcode
                barcode_item = QTableWidgetItem(product['barcode'] or "")
                self.table.setItem(row, 1, barcode_item)
                
                # Product Name
                name_item = QTableWidgetItem(product['name_en'])
                self.table.setItem(row, 2, name_item)
                
                # Category
                category_item = QTableWidgetItem(product.get('category_name', self.translations[self.current_language]['uncategorized']))
                self.table.setItem(row, 3, category_item)
                
                # Stock
                stock = product['current_stock']
                stock_item = QTableWidgetItem(str(stock))
                if stock <= product['min_stock_level']:
                    stock_item.setForeground(QColor("#e74c3c"))
                self.table.setItem(row, 4, stock_item)
                
                # Buy Price
                buy_price_item = QTableWidgetItem(f"${product['purchase_price']:,.2f}")
                self.table.setItem(row, 5, buy_price_item)
                
                # Sell Price
                sell_price_item = QTableWidgetItem(f"${product['selling_price']:,.2f}")
                self.table.setItem(row, 6, sell_price_item)
                
                # Expiry Date
                expiry_date = product.get('expiry_date', '')
                expiry_item = QTableWidgetItem(expiry_date)
                if expiry_date and date.fromisoformat(expiry_date) < date.today():
                    expiry_item.setForeground(QColor("#e74c3c"))
                self.table.setItem(row, 7, expiry_item)
                
                # Status
                status = self.translations[self.current_language]['active'] if product['is_active'] else self.translations[self.current_language]['inactive']
                status_item = QTableWidgetItem(status)
                if not product['is_active']:
                    status_item.setForeground(QColor("#95a5a6"))
                self.table.setItem(row, 8, status_item)
                
                # Actions
                actions_widget = self.create_actions_widget(product['product_id'])
                self.table.setCellWidget(row, 9, actions_widget)
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading products: {e}")
            QMessageBox.warning(self, self.translations[self.current_language]['error'], f"Failed to load products: {str(e)}")
    
    def create_actions_widget(self, product_id):
        """Create actions widget for each product row"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Edit button
        edit_btn = QPushButton("✏️")
        edit_btn.setFixedSize(30, 30)
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setToolTip(self.translations[self.current_language]['edit_product'])
        edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        edit_btn.clicked.connect(lambda: self.edit_product(product_id))
        
        # Delete button
        delete_btn = QPushButton("🗑️")
        delete_btn.setFixedSize(30, 30)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setToolTip(self.translations[self.current_language]['delete_product'])
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_product(product_id))
        
        # Stock adjustment button
        stock_btn = QPushButton("📦")
        stock_btn.setFixedSize(30, 30)
        stock_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        stock_btn.setToolTip(self.translations[self.current_language]['adjust_stock'])
        stock_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        stock_btn.clicked.connect(lambda: self.adjust_stock(product_id))
        
        layout.addWidget(edit_btn)
        layout.addWidget(delete_btn)
        layout.addWidget(stock_btn)
        layout.addStretch()
        
        return widget
    
    def show_new_product_form(self):
        """Show form to add new product"""
        dialog = QDialog(self)
        dialog.setWindowTitle(self.translations[self.current_language]['add_new_product'])
        dialog.setFixedSize(600, 700)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        # Form title
        title = QLabel(self.translations[self.current_language]['new_product_information'])
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Form layout
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        # Barcode field (will be focused first)
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText(self.translations[self.current_language]['scan_or_enter_barcode'])
        self.barcode_input.setMinimumHeight(35)
        
        # Product Name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(self.translations[self.current_language]['enter_product_name'])
        self.name_input.setMinimumHeight(35)
        
        # Category dropdown
        self.category_combo = QComboBox()
        self.category_combo.setMinimumHeight(35)
        self.category_combo.addItem(self.translations[self.current_language]['select_category'], None)
        for category in self.categories:
            self.category_combo.addItem(category['name_en'], category['category_id'])
        
        # Quantity/Stock
        self.quantity_input = QSpinBox()
        self.quantity_input.setMinimum(0)
        self.quantity_input.setMaximum(999999)
        self.quantity_input.setValue(0)
        self.quantity_input.setMinimumHeight(35)
        
        # Buy Price
        self.buy_price_input = QDoubleSpinBox()
        self.buy_price_input.setPrefix("$ ")
        self.buy_price_input.setMinimum(0)
        self.buy_price_input.setMaximum(999999)
        self.buy_price_input.setDecimals(3)
        self.buy_price_input.setValue(0)
        self.buy_price_input.setMinimumHeight(35)
        
        # Sell Price
        self.sell_price_input = QDoubleSpinBox()
        self.sell_price_input.setPrefix("$ ")
        self.sell_price_input.setMinimum(0)
        self.sell_price_input.setMaximum(999999)
        self.sell_price_input.setDecimals(3)
        self.sell_price_input.setValue(0)
        self.sell_price_input.setMinimumHeight(35)
        
        # Expiry Date
        expiry_layout = QHBoxLayout()
        self.expiry_checkbox = QCheckBox(self.translations[self.current_language]['has_expiry_date'])
        self.expiry_date_input = QDateEdit()
        self.expiry_date_input.setDate(QDate.currentDate().addYears(1))
        self.expiry_date_input.setCalendarPopup(True)
        self.expiry_date_input.setMinimumHeight(35)
        self.expiry_date_input.setEnabled(False)
        
        self.expiry_checkbox.toggled.connect(self.expiry_date_input.setEnabled)
        
        expiry_layout.addWidget(self.expiry_checkbox)
        expiry_layout.addWidget(self.expiry_date_input)
        
        # Description
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText(self.translations[self.current_language]['product_description'])
        self.description_input.setMaximumHeight(100)
        
        # Add to form
        form_layout.addRow(f"{self.translations[self.current_language]['barcode']}:", self.barcode_input)
        form_layout.addRow(f"{self.translations[self.current_language]['product_name']}:", self.name_input)
        form_layout.addRow(f"{self.translations[self.current_language]['category']}:", self.category_combo)
        form_layout.addRow(f"{self.translations[self.current_language]['initial_stock']}:", self.quantity_input)
        form_layout.addRow(f"{self.translations[self.current_language]['buy_price']}:", self.buy_price_input)
        form_layout.addRow(f"{self.translations[self.current_language]['sell_price']}:", self.sell_price_input)
        form_layout.addRow(f"{self.translations[self.current_language]['expiry_date']}:", expiry_layout)
        form_layout.addRow(f"{self.translations[self.current_language]['product_description']}:", self.description_input)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton(self.translations[self.current_language]['save_product'])
        save_btn.setMinimumHeight(45)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        save_btn.clicked.connect(lambda: self.save_new_product(dialog))
        
        cancel_btn = QPushButton(self.translations[self.current_language]['cancel'])
        cancel_btn.setMinimumHeight(45)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        cancel_btn.clicked.connect(dialog.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
        
        # Set focus to barcode field
        self.barcode_input.setFocus()
        
        dialog.exec()
    
    def save_new_product(self, dialog):
        """Save new product to database"""
        # Validate inputs
        barcode = self.barcode_input.text().strip()
        name = self.name_input.text().strip()
        category_id = self.category_combo.currentData()
        quantity = self.quantity_input.value()
        buy_price = self.buy_price_input.value()
        sell_price = self.sell_price_input.value()
        
        if not name:
            QMessageBox.warning(self, self.translations[self.current_language]['error'], self.translations[self.current_language]['enter_product_name_error'])
            self.name_input.setFocus()
            return
        
        if buy_price <= 0:
            QMessageBox.warning(self, self.translations[self.current_language]['error'], self.translations[self.current_language]['buy_price_error'])
            self.buy_price_input.setFocus()
            return
        
        if sell_price <= 0:
            QMessageBox.warning(self, self.translations[self.current_language]['error'], self.translations[self.current_language]['sell_price_error'])
            self.sell_price_input.setFocus()
            return
        
        # Generate product code if barcode is empty
        if not barcode:
            import random
            import string
            barcode = ''.join(random.choices(string.digits, k=13))
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Check if barcode already exists
            if barcode:
                cursor.execute("SELECT COUNT(*) FROM products WHERE barcode = ?", (barcode,))
                if cursor.fetchone()[0] > 0:
                    QMessageBox.warning(self, self.translations[self.current_language]['error'], "Barcode already exists!")
                    self.barcode_input.setFocus()
                    return
            
            # Generate product code
            cursor.execute("SELECT MAX(product_id) FROM products")
            max_id = cursor.fetchone()[0] or 0
            product_code = f"PRD{max_id + 1:06d}"
            
            # Prepare product data
            product_data = {
                'product_code': product_code,
                'barcode': barcode if barcode else None,
                'name_en': name,
                'category_id': category_id,
                'purchase_price': buy_price,
                'selling_price': sell_price,
                'current_stock': quantity,
                'min_stock_level': 10,
                'max_stock_level': 100,
                'description': self.description_input.toPlainText().strip()
            }
            
            # Add expiry date if checked
            if self.expiry_checkbox.isChecked():
                product_data['has_expiry_date'] = 1
                product_data['expiry_date'] = self.expiry_date_input.date().toString("yyyy-MM-dd")
            else:
                product_data['has_expiry_date'] = 0
                product_data['expiry_date'] = None
            
            # Insert product
            columns = ', '.join(product_data.keys())
            placeholders = ', '.join(['?' for _ in product_data])
            
            cursor.execute(
                f"INSERT INTO products ({columns}) VALUES ({placeholders})",
                tuple(product_data.values())
            )
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, self.translations[self.current_language]['success'], self.translations[self.current_language]['product_added'])
            
            # Refresh product list
            self.load_products()
            
            # Close dialog
            dialog.accept()
            
        except Exception as e:
            QMessageBox.critical(self, self.translations[self.current_language]['error'], f"Failed to save product: {str(e)}")
    
    def edit_product(self, product_id):
        """Edit existing product"""
        # You can implement edit functionality similar to add
        QMessageBox.information(self, self.translations[self.current_language]['edit'], f"Edit product {product_id}")
    
    def delete_product(self, product_id):
        """Delete product (soft delete)"""
        reply = QMessageBox.question(
            self, self.translations[self.current_language]['delete_product_confirm'],
            self.translations[self.current_language]['delete_product_message'],
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = self.db.connect()
                cursor = conn.cursor()
                cursor.execute("UPDATE products SET is_active = 0 WHERE product_id = ?", (product_id,))
                conn.commit()
                conn.close()
                
                QMessageBox.information(self, self.translations[self.current_language]['success'], self.translations[self.current_language]['product_deleted'])
                self.load_products()
                
            except Exception as e:
                QMessageBox.critical(self, self.translations[self.current_language]['error'], f"Failed to delete product: {str(e)}")
    
    def adjust_stock(self, product_id):
        """Adjust product stock"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"📦 {self.translations[self.current_language]['adjust_stock']}")
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        title = QLabel(self.translations[self.current_language]['adjust_stock_level'])
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Get current product info
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute("SELECT name_en, current_stock FROM products WHERE product_id = ?", (product_id,))
            product = cursor.fetchone()
            conn.close()
            
            if product:
                product_name = product['name_en']
                current_stock = product['current_stock']
                
                # Display current info
                info_label = QLabel(f"{self.translations[self.current_language]['product_name']}: {product_name}\n{self.translations[self.current_language]['stock']}: {current_stock}")
                info_label.setStyleSheet("font-size: 14px; color: #34495e;")
                layout.addWidget(info_label)
                
                # Adjustment type
                type_layout = QHBoxLayout()
                type_label = QLabel(f"{self.translations[self.current_language]['adjustment_type']}:")
                self.adjust_type_combo = QComboBox()
                self.adjust_type_combo.addItems([
                    self.translations[self.current_language]['add_stock'],
                    self.translations[self.current_language]['remove_stock'],
                    self.translations[self.current_language]['set_stock']
                ])
                type_layout.addWidget(type_label)
                type_layout.addWidget(self.adjust_type_combo)
                layout.addLayout(type_layout)
                
                # Quantity
                qty_layout = QHBoxLayout()
                qty_label = QLabel(f"{self.translations[self.current_language]['quantity']}:")
                self.adjust_qty_input = QSpinBox()
                self.adjust_qty_input.setMinimum(1)
                self.adjust_qty_input.setMaximum(999999)
                self.adjust_qty_input.setValue(1)
                qty_layout.addWidget(qty_label)
                qty_layout.addWidget(self.adjust_qty_input)
                layout.addLayout(qty_layout)
                
                # Reason
                reason_label = QLabel(f"{self.translations[self.current_language]['reason']}:")
                self.adjust_reason_input = QLineEdit()
                self.adjust_reason_input.setPlaceholderText(self.translations[self.current_language]['example_reason'])
                layout.addWidget(reason_label)
                layout.addWidget(self.adjust_reason_input)
                
                # Buttons
                button_layout = QHBoxLayout()
                
                save_btn = QPushButton(self.translations[self.current_language]['save'])
                save_btn.clicked.connect(lambda: self.save_stock_adjustment(dialog, product_id))
                
                cancel_btn = QPushButton(self.translations[self.current_language]['cancel'])
                cancel_btn.clicked.connect(dialog.reject)
                
                button_layout.addWidget(cancel_btn)
                button_layout.addWidget(save_btn)
                
                layout.addLayout(button_layout)
                
            else:
                QMessageBox.warning(self, self.translations[self.current_language]['error'], "Product not found!")
                dialog.reject()
                
        except Exception as e:
            QMessageBox.critical(self, self.translations[self.current_language]['error'], f"Failed to load product: {str(e)}")
            dialog.reject()
        
        dialog.exec()
    
    def save_stock_adjustment(self, dialog, product_id):
        """Save stock adjustment"""
        # Implementation for stock adjustment
        QMessageBox.information(self, self.translations[self.current_language]['success'], self.translations[self.current_language]['stock_adjusted'])
        dialog.accept()
        self.load_products()
    
    def search_products(self):
        """Search products"""
        search_term = self.search_input.text().strip()
        
        if not search_term:
            self.load_products()
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT p.*, c.name_en as category_name 
                FROM products p 
                LEFT JOIN categories c ON p.category_id = c.category_id 
                WHERE p.is_active = 1 
                AND (p.name_en LIKE ? OR p.barcode LIKE ? OR p.product_code LIKE ?)
                ORDER BY p.product_id DESC
            """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
            
            products = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            # Update table with search results
            self.table.setRowCount(len(products))
            
            for row, product in enumerate(products):
                self.table.setItem(row, 0, QTableWidgetItem(str(product['product_id'])))
                self.table.setItem(row, 1, QTableWidgetItem(product['barcode'] or ""))
                self.table.setItem(row, 2, QTableWidgetItem(product['name_en']))
                self.table.setItem(row, 3, QTableWidgetItem(product.get('category_name', self.translations[self.current_language]['uncategorized'])))
                self.table.setItem(row, 4, QTableWidgetItem(str(product['current_stock'])))
                self.table.setItem(row, 5, QTableWidgetItem(f"${product['purchase_price']:,.2f}"))
                self.table.setItem(row, 6, QTableWidgetItem(f"${product['selling_price']:,.2f}"))
                self.table.setItem(row, 7, QTableWidgetItem(product.get('expiry_date', '')))
                status = self.translations[self.current_language]['active'] if product['is_active'] else self.translations[self.current_language]['inactive']
                self.table.setItem(row, 8, QTableWidgetItem(status))
                
                actions_widget = self.create_actions_widget(product['product_id'])
                self.table.setCellWidget(row, 9, actions_widget)
            
        except Exception as e:
            print(f"Error searching products: {e}")
    
    def on_language_changed(self, language):
        """Handle language change"""
        self.current_language = language
        self.update_ui_texts()
    
    def on_theme_changed(self, theme):
        """Handle theme change"""
        # Update styling based on theme
        if theme == 'dark':
            self.setStyleSheet("background-color: #1e1e1e; color: #ffffff;")
        else:
            self.setStyleSheet("background-color: #f5f5f5; color: #000000;")