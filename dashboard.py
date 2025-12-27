# dashboard.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from datetime import datetime, timedelta
import json
import webbrowser
import sqlite3
from database import get_db

class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent_window = parent  # Reference to main window for navigation
        self.db = get_db()
        self.current_language = 'en'
        self.translations = {
            'en': {
                'dashboard': 'Dashboard',
                'refresh': 'Refresh',
                'quick_notes': 'Quick Notes',
                'clear_all': 'Clear All',
                'useful_links': 'Useful Links',
                'add_link': 'Add Link',
                'recent_activities': 'Recent Activities',
                'total_products': 'Total Products',
                'low_stock_items': 'Low Stock Items',
                'near_expiry': 'Near Expiry',
                'total_value': 'Total Value',
                'active_loans': 'Active Loans',
                'loan_amount': 'Loan Amount',
                'today_expenses': 'Today\'s Expenses',
                'active_suppliers': 'Active Suppliers',
                'today_sales': 'Today\'s Sales',
                'total_customers': 'Total Customers',
                'inventory_value': 'Inventory Value',
                'no_notes': 'No notes yet. Add your first note above!',
                'no_links': 'No links yet. Add your first link!',
                'no_activities': 'No recent activities found.',
                'type_note': 'Type your note here...',
                'add_note': 'Add Note',
                'add_new_link': 'Add New Link',
                'link_name': 'Link Name',
                'url': 'URL',
                'category': 'Category (optional)',
                'example_link_name': 'e.g., Google Drive',
                'example_url': 'https://example.com',
                'example_category': 'e.g., Cloud Storage, Finance, etc.',
                'error': 'Error',
                'fill_both': 'Please fill in both name and URL',
                'delete_link': 'Delete Link',
                'confirm_delete_link': 'Are you sure you want to delete this link?',
                'clear_notes': 'Clear All Notes',
                'confirm_clear_notes': 'Are you sure you want to delete all notes?',
                'delete_note': 'Delete Note',
                'navigation': 'Navigation'
            },
            'ku': {
                'dashboard': 'داشبۆرد',
                'refresh': 'نوێکردنەوە',
                'quick_notes': 'تێبینی خێرا',
                'clear_all': 'سڕینەوەی هەموو',
                'useful_links': 'لینکی بەسوود',
                'add_link': 'زیادکردنی لینک',
                'recent_activities': 'چالاکییەتی نوێیەکان',
                'total_products': 'کۆی بەرهەمەکان',
                'low_stock_items': 'کەم بوونی کۆگا',
                'near_expiry': 'نزیک بە بەسەرچوون',
                'total_value': 'کۆی نرخ',
                'active_loans': 'وەبەرهێنەی چالاک',
                'loan_amount': 'بڕی وەبەرهێنان',
                'today_expenses': 'خەرجییەکانی ئەمڕۆ',
                'active_suppliers': 'دابینکەری چالاک',
                'today_sales': 'فرۆشی ئەمڕۆ',
                'total_customers': 'کۆی کڕیارەکان',
                'inventory_value': 'نرخی کۆگا',
                'no_notes': 'هێشتا تێبینی نییە. یەکەم تێبینی زیاد بکە!',
                'no_links': 'هێشتا لینک نییە. یەکەم لینک زیاد بکە!',
                'no_activities': 'هیچ چالاکییەتی نوێ نەدۆزرایەوە.',
                'type_note': 'تێبینیەکەت لێرە بنووسە...',
                'add_note': 'زیادکردنی تێبینی',
                'add_new_link': 'زیادکردنی لینکی نوێ',
                'link_name': 'ناوی لینک',
                'url': 'ناونیشانی ئینتەرنێت',
                'category': 'پۆل (ئارەزوویانە)',
                'example_link_name': 'وەک، گووگڵ درایڤ',
                'example_url': 'https://example.com',
                'example_category': 'وەک، کۆگا وەرگەڕ، دارایی، هتد.',
                'error': 'هەڵە',
                'fill_both': 'تکایە ناو و ناونیشانی ئینتەرنێت پڕ بکەرەوە',
                'delete_link': 'سڕینەوەی لینک',
                'confirm_delete_link': 'دڵنیای لە سڕینەوەی ئەم لینکە؟',
                'clear_notes': 'سڕینەوەی هەموو تێبینیەکان',
                'confirm_clear_notes': 'دڵنیای لە سڕینەوەی هەموو تێبینیەکان؟',
                'delete_note': 'سڕینەوەی تێبینی',
                'navigation': 'ڕێنیشاندەر'
            },
            'ar': {
                'dashboard': 'لوحة التحكم',
                'refresh': 'تحديث',
                'quick_notes': 'ملاحظات سريعة',
                'clear_all': 'مسح الكل',
                'useful_links': 'روابط مفيدة',
                'add_link': 'إضافة رابط',
                'recent_activities': 'الأنشطة الأخيرة',
                'total_products': 'إجمالي المنتجات',
                'low_stock_items': 'منتجات قليلة المخزون',
                'near_expiry': 'قريب من انتهاء الصلاحية',
                'total_value': 'القيمة الإجمالية',
                'active_loans': 'القروض النشطة',
                'loan_amount': 'مبلغ القرض',
                'today_expenses': 'مصروفات اليوم',
                'active_suppliers': 'الموردون النشطون',
                'today_sales': 'مبيعات اليوم',
                'total_customers': 'إجمالي العملاء',
                'inventory_value': 'قيمة المخزون',
                'no_notes': 'لا توجد ملاحظات بعد. أضف ملاحظتك الأولى!',
                'no_links': 'لا توجد روابط بعد. أضف رابطك الأول!',
                'no_activities': 'لم يتم العثور على أنشطة حديثة.',
                'type_note': 'اكتب ملاحظتك هنا...',
                'add_note': 'إضافة ملاحظة',
                'add_new_link': 'إضافة رابط جديد',
                'link_name': 'اسم الرابط',
                'url': 'رابط الإنترنت',
                'category': 'الفئة (اختياري)',
                'example_link_name': 'مثال، جوجل درايف',
                'example_url': 'https://example.com',
                'example_category': 'مثال، التخزين السحابي، المالية، إلخ.',
                'error': 'خطأ',
                'fill_both': 'يرجى ملء كل من الاسم ورابط الإنترنت',
                'delete_link': 'حذف الرابط',
                'confirm_delete_link': 'هل أنت متأكد من حذف هذا الرابط؟',
                'clear_notes': 'مسح جميع الملاحظات',
                'confirm_clear_notes': 'هل أنت متأكد من حذف جميع الملاحظات؟',
                'delete_note': 'حذف الملاحظة',
                'navigation': 'التنقل'
            }
        }
        self.notes = []
        self.links = []
        self.activities = []
        
        # Stats that will be fetched from database
        self.stats_data = {}
        
        self.setup_ui()
        self.refresh_all_data()
        
        # Auto-refresh timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_all_data)
        self.refresh_timer.start(30000)  # Refresh every 30 seconds
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Refresh button
        refresh_btn = QPushButton(f"🔄 {self.translations[self.current_language]['refresh']}")
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.setFixedWidth(100)
        refresh_btn.clicked.connect(self.refresh_all_data)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        # Title with refresh
        title_layout = QHBoxLayout()
        title_label = QLabel(f"🏠 {self.translations[self.current_language]['dashboard']}")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        title_layout.addWidget(refresh_btn)
        main_layout.addLayout(title_layout)
        
        # Stats Grid - WILL BE POPULATED DYNAMICALLY
        self.stats_grid = QGridLayout()
        self.stats_grid.setSpacing(10)
        main_layout.addLayout(self.stats_grid)
        
        # Middle Section (Notes and Links) - MAKE THEM BIGGER
        middle_section = QHBoxLayout()
        middle_section.setSpacing(15)
        
        # Notes Section - MAKE BIGGER
        self.notes_widget = self.create_notes_section()
        middle_section.addWidget(self.notes_widget, 2)  # Increased from 1 to 2 for bigger size
        
        # Links Section - MAKE BIGGER
        self.links_widget = self.create_links_section()
        middle_section.addWidget(self.links_widget, 2)  # Increased from 1 to 2 for bigger size
        
        main_layout.addLayout(middle_section, 2)  # Give more space to middle section
        
        # Recent Activities
        self.activities_widget = self.create_activities_section()
        main_layout.addWidget(self.activities_widget)
        
        self.setLayout(main_layout)
    
    def refresh_all_data(self):
        """Refresh all dashboard data from database"""
        try:
            # Clear existing stats
            while self.stats_grid.count():
                item = self.stats_grid.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # Get dynamic stats from database
            self.fetch_dynamic_stats()
            
            # Update notes and links
            self.load_notes_from_db()
            self.load_links_from_db()
            self.load_recent_activities()
            
            # Update UI
            self.update_notes_display()
            self.update_links_display()
            self.update_activities_display()
            
            # Update timestamp
            current_time = datetime.now().strftime("%H:%M:%S")
            print(f"Dashboard refreshed at {current_time}")
            
        except Exception as e:
            print(f"Error refreshing dashboard: {e}")
    
    def check_table_exists(self, cursor, table_name):
        """Check if a table exists in the database"""
        try:
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            return cursor.fetchone() is not None
        except:
            return False
    
    def fetch_dynamic_stats(self):
        """Fetch statistics from available sections only"""
        try:
            conn = sqlite3.connect("supermarket.db")
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            stats = []
            
            # 1. First, let's check what tables actually exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            existing_tables = [row['name'] for row in cursor.fetchall()]
            
            print(f"Existing tables: {existing_tables}")
            
            # 2. Inventory Stats - only if products table exists
            if 'products' in existing_tables:
                try:
                    cursor.execute("SELECT COUNT(*) as total FROM products WHERE is_active = 1")
                    total_products = cursor.fetchone()['total'] or 0
                    
                    cursor.execute("""
                        SELECT COUNT(*) as low_stock FROM products 
                        WHERE current_stock <= min_stock_level AND is_active = 1
                    """)
                    low_stock = cursor.fetchone()['low_stock'] or 0
                    
                    # Near Expiry Items (next 30 days)
                    cursor.execute("""
                        SELECT COUNT(*) as near_expiry FROM products 
                        WHERE expiry_date IS NOT NULL 
                        AND expiry_date <= date('now', '+30 days')
                        AND expiry_date > date('now')
                        AND is_active = 1
                    """)
                    near_expiry = cursor.fetchone()['near_expiry'] or 0
                    
                    # Calculate total inventory value
                    cursor.execute("""
                        SELECT COALESCE(SUM(current_stock * purchase_price), 0) as total_value 
                        FROM products WHERE is_active = 1
                    """)
                    total_value = cursor.fetchone()['total_value'] or 0
                    
                    stats.append(("📦", self.translations[self.current_language]['total_products'], str(total_products), "#e74c3c", "inventory"))
                    stats.append(("⚠️", self.translations[self.current_language]['low_stock_items'], str(low_stock), "#e67e22", "inventory"))
                    stats.append(("⏰", self.translations[self.current_language]['near_expiry'], str(near_expiry), "#f39c12", "inventory"))
                    stats.append(("💰", self.translations[self.current_language]['total_value'], f"${total_value:,.2f}", "#27ae60", "inventory"))
                    
                except Exception as e:
                    print(f"Error loading inventory stats: {e}")
                    # Add basic stats even if there's an error
                    stats.append(("📦", self.translations[self.current_language]['total_products'], "0", "#e74c3c", "inventory"))
                    stats.append(("⚠️", self.translations[self.current_language]['low_stock_items'], "0", "#e67e22", "inventory"))
                    stats.append(("⏰", self.translations[self.current_language]['near_expiry'], "0", "#f39c12", "inventory"))
            else:
                print("Products table doesn't exist yet")
                # Show placeholder inventory stats
                stats.append(("📦", self.translations[self.current_language]['total_products'], "0", "#e74c3c", "inventory"))
                stats.append(("⚠️", self.translations[self.current_language]['low_stock_items'], "0", "#e67e22", "inventory"))
                stats.append(("⏰", self.translations[self.current_language]['near_expiry'], "0", "#f39c12", "inventory"))
            
            # 3. Loans Stats - only if loans table exists
            if 'loans' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT COUNT(*) as active_loans,
                               COALESCE(SUM(remaining_amount), 0) as total_loans
                        FROM loans WHERE status = 'active'
                    """)
                    loans_data = cursor.fetchone()
                    active_loans = loans_data['active_loans'] or 0
                    total_loans = loans_data['total_loans'] or 0
                    
                    stats.append(("📈", self.translations[self.current_language]['active_loans'], str(active_loans), "#f39c12", "loans"))
                    stats.append(("💳", self.translations[self.current_language]['loan_amount'], f"${total_loans:,.2f}", "#e84393", "loans"))
                except Exception as e:
                    print(f"Error loading loans stats: {e}")
                    stats.append(("📈", self.translations[self.current_language]['active_loans'], "0", "#f39c12", "loans"))
            else:
                # If loans table doesn't exist, check for customers table
                if 'customers' in existing_tables:
                    try:
                        cursor.execute("SELECT COUNT(*) as total FROM customers WHERE is_active = 1")
                        total_customers = cursor.fetchone()['total'] or 0
                        stats.append(("👥", self.translations[self.current_language]['total_customers'], str(total_customers), "#9b59b6", "customers"))
                    except:
                        pass
            
            # 4. Expenses Stats - check if table exists
            if 'expenses' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT COALESCE(SUM(amount), 0) as today_expenses
                        FROM expenses WHERE DATE(expense_date) = DATE('now')
                    """)
                    today_expenses = cursor.fetchone()['today_expenses'] or 0
                    stats.append(("💸", self.translations[self.current_language]['today_expenses'], f"${today_expenses:,.2f}", "#00cec9", "expenses"))
                except Exception as e:
                    print(f"Error loading expenses stats: {e}")
            
            # 5. Suppliers Stats - check if table exists
            if 'suppliers' in existing_tables:
                try:
                    cursor.execute("SELECT COUNT(*) as total FROM suppliers WHERE is_active = 1")
                    total_suppliers = cursor.fetchone()['total'] or 0
                    stats.append(("🏢", self.translations[self.current_language]['active_suppliers'], str(total_suppliers), "#1abc9c", "suppliers"))
                except Exception as e:
                    print(f"Error loading suppliers stats: {e}")
            
            # 6. Sales Stats - check if table exists
            if 'sales' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT COALESCE(SUM(total_amount), 0) as today_sales
                        FROM sales WHERE DATE(sale_date) = DATE('now')
                    """)
                    today_sales = cursor.fetchone()['today_sales'] or 0
                    stats.append(("💰", self.translations[self.current_language]['today_sales'], f"${today_sales:,.2f}", "#2ecc71", "sales"))
                except Exception as e:
                    print(f"Error loading sales stats: {e}")
            
            conn.close()
            
            # If no stats were added (no tables exist yet), show basic stats
            if not stats:
                stats = [
                    ("📦", self.translations[self.current_language]['total_products'], "0", "#e74c3c", "inventory"),
                    ("⚠️", self.translations[self.current_language]['low_stock_items'], "0", "#e67e22", "inventory"),
                    ("⏰", self.translations[self.current_language]['near_expiry'], "0", "#f39c12", "inventory"),
                    ("💰", self.translations[self.current_language]['inventory_value'], "$0.00", "#27ae60", "inventory")
                ]
            
            # Display stats in grid (max 4 per row)
            for i, (icon, title, value, color, section) in enumerate(stats):
                card = self.create_stat_card(icon, title, value, color, section)
                row = i // 4
                col = i % 4
                self.stats_grid.addWidget(card, row, col)
                
        except Exception as e:
            print(f"Error fetching stats: {e}")
            # Fallback to basic stats
            self.display_basic_stats()
    
    def display_basic_stats(self):
        """Display basic stats when no tables exist"""
        basic_stats = [
            ("📦", self.translations[self.current_language]['total_products'], "0", "#e74c3c", "inventory"),
            ("⚠️", self.translations[self.current_language]['low_stock_items'], "0", "#e67e22", "inventory"),
            ("⏰", self.translations[self.current_language]['near_expiry'], "0", "#f39c12", "inventory"),
            ("💰", self.translations[self.current_language]['inventory_value'], "$0.00", "#27ae60", "inventory")
        ]
        
        for i, (icon, title, value, color, section) in enumerate(basic_stats):
            card = self.create_stat_card(icon, title, value, color, section)
            row = i // 4
            col = i % 4
            self.stats_grid.addWidget(card, row, col)
    
    def create_stat_card(self, icon, title, value, color, section):
        """Create a statistic card widget"""
        card = QWidget()
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.mousePressEvent = lambda e, s=section: self.navigate_to_section(s)
        card.setStyleSheet(f"""
            QWidget {{
                background-color: white;
                border-radius: 10px;
                border-left: 5px solid {color};
                padding: 15px;
                margin: 5px;
            }}
            QWidget:hover {{
                background-color: #f8f9fa;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(5)
        
        # Icon and title row
        header_layout = QHBoxLayout()
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 20px; color: {color};")
        
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #555;")
        
        header_layout.addWidget(icon_label)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        # Value
        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #333;")
        
        layout.addLayout(header_layout)
        layout.addWidget(value_label)
        
        return card
    
    def navigate_to_section(self, section):
        """Navigate to the clicked section"""
        print(f"Navigate to: {section}")
        
        # Try to call parent window's navigation if available
        if self.parent_window and hasattr(self.parent_window, 'show_page'):
            self.parent_window.show_page(section)
        else:
            # Try to find the main window through parent hierarchy
            parent = self.parent()
            while parent and not hasattr(parent, 'show_page'):
                parent = parent.parent()
            
            if parent and hasattr(parent, 'show_page'):
                parent.show_page(section)
            else:
                print(f"Warning: Could not navigate to section '{section}' - navigation not available")
                QMessageBox.information(self, self.translations[self.current_language]['navigation'], f"Would navigate to: {section}")
    
    def create_notes_section(self):
        """Create notes section with database storage - MADE BIGGER"""
        widget = QWidget()
        widget.setMinimumHeight(400)  # Made bigger
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 10px;
                padding: 20px;  /* Increased padding */
            }
        """)
        
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)  # Increased spacing
        
        # Header
        header = QHBoxLayout()
        title = QLabel(f"📝 {self.translations[self.current_language]['quick_notes']}")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")  # Bigger font
        
        clear_btn = QPushButton(f"🗑️ {self.translations[self.current_language]['clear_all']}")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 6px 12px;  /* Slightly bigger */
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        clear_btn.clicked.connect(self.clear_all_notes)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(clear_btn)
        layout.addLayout(header)
        
        # Notes display area - MADE BIGGER
        self.notes_scroll = QScrollArea()
        self.notes_scroll.setWidgetResizable(True)
        self.notes_scroll.setMinimumHeight(250)  # Made taller
        self.notes_scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: #f8f9fa;
            }
            QScrollBar:vertical {
                width: 12px;
                background-color: #f5f5f5;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #3498db;
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #2980b9;
            }
        """)
        
        self.notes_container = QWidget()
        self.notes_layout = QVBoxLayout(self.notes_container)
        self.notes_layout.setSpacing(12)  # Increased spacing
        self.notes_layout.setContentsMargins(12, 12, 12, 12)  # Increased margins
        
        self.notes_scroll.setWidget(self.notes_container)
        layout.addWidget(self.notes_scroll, 1)  # Give it stretch factor
        
        # Add note input - MADE BIGGER
        add_note_layout = QHBoxLayout()
        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText(self.translations[self.current_language]['type_note'])
        self.note_input.setMinimumHeight(40)  # Taller input
        self.note_input.setStyleSheet("font-size: 14px;")  # Bigger font
        self.note_input.returnPressed.connect(self.add_note)
        
        add_btn = QPushButton(self.translations[self.current_language]['add_note'])
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setMinimumHeight(40)  # Taller button
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 10px 20px;
                font-size: 14px;  /* Bigger font */
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        add_btn.clicked.connect(self.add_note)
        
        add_note_layout.addWidget(self.note_input)
        add_note_layout.addWidget(add_btn)
        layout.addLayout(add_note_layout)
        
        return widget
    
    def load_notes_from_db(self):
        """Load notes from database"""
        try:
            conn = sqlite3.connect("supermarket.db")
            cursor = conn.cursor()
            
            # Create notes table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS dashboard_notes (
                    note_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    note_text TEXT NOT NULL,
                    created_by INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            """)
            
            cursor.execute("SELECT * FROM dashboard_notes WHERE is_active = 1 ORDER BY created_at DESC")
            self.notes = cursor.fetchall()
            conn.close()
        except Exception as e:
            print(f"Error loading notes: {e}")
            self.notes = []
    
    def update_notes_display(self):
        """Update notes display area"""
        # Clear existing notes
        while self.notes_layout.count():
            item = self.notes_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add notes
        for note in self.notes[:15]:  # Show more notes (increased from 10 to 15)
            note_widget = self.create_note_widget(note)
            self.notes_layout.addWidget(note_widget)
        
        if not self.notes:
            empty_label = QLabel(self.translations[self.current_language]['no_notes'])
            empty_label.setStyleSheet("color: #95a5a6; font-style: italic; font-size: 14px; text-align: center; padding: 40px;")  # Bigger text
            self.notes_layout.addWidget(empty_label)
        
        self.notes_layout.addStretch()
    
    def create_note_widget(self, note):
        """Create a single note widget - MADE BIGGER"""
        note_id = note[0]
        note_text = note[1]
        created_at = note[3]
        
        widget = QWidget()
        widget.setMinimumHeight(80)  # Taller notes
        widget.setStyleSheet("""
            QWidget {
                background-color: #fffde7;
                border: 1px solid #ffeaa7;
                border-radius: 8px;  /* Bigger radius */
                padding: 15px;  /* More padding */
            }
        """)
        
        layout = QVBoxLayout(widget)
        layout.setSpacing(8)  # More spacing
        
        # Note text
        text_label = QLabel(note_text)
        text_label.setWordWrap(True)
        text_label.setStyleSheet("color: #333; font-size: 14px;")  # Bigger font
        
        # Footer with timestamp and delete button
        footer = QHBoxLayout()
        
        # Format timestamp nicely
        if created_at:
            try:
                dt = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
                time_str = dt.strftime("%b %d, %H:%M")
            except:
                time_str = str(created_at)[:19]
        else:
            time_str = ""
            
        time_label = QLabel(time_str)
        time_label.setStyleSheet("color: #95a5a6; font-size: 12px;")  # Slightly bigger
        
        delete_btn = QPushButton("×")
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setFixedSize(24, 24)  # Bigger button
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff7675;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 14px;  /* Bigger font */
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d63031;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_note(note_id))
        
        footer.addWidget(time_label)
        footer.addStretch()
        footer.addWidget(delete_btn)
        
        layout.addWidget(text_label)
        layout.addLayout(footer)
        
        return widget
    
    def add_note(self):
        """Add a new note"""
        note_text = self.note_input.text().strip()
        if note_text:
            try:
                conn = sqlite3.connect("supermarket.db")
                cursor = conn.cursor()
                cursor.execute("INSERT INTO dashboard_notes (note_text) VALUES (?)", (note_text,))
                conn.commit()
                conn.close()
                
                self.note_input.clear()
                self.load_notes_from_db()
                self.update_notes_display()
                
            except Exception as e:
                QMessageBox.warning(self, self.translations[self.current_language]['error'], f"Failed to save note: {str(e)}")
    
    def delete_note(self, note_id):
        """Delete a note"""
        try:
            conn = sqlite3.connect("supermarket.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE dashboard_notes SET is_active = 0 WHERE note_id = ?", (note_id,))
            conn.commit()
            conn.close()
            
            self.load_notes_from_db()
            self.update_notes_display()
            
        except Exception as e:
            print(f"Error deleting note: {e}")
    
    def clear_all_notes(self):
        """Clear all notes"""
        reply = QMessageBox.question(
            self, self.translations[self.current_language]['clear_notes'],
            self.translations[self.current_language]['confirm_clear_notes'],
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = sqlite3.connect("supermarket.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE dashboard_notes SET is_active = 0")
                conn.commit()
                conn.close()
                
                self.load_notes_from_db()
                self.update_notes_display()
                
            except Exception as e:
                QMessageBox.warning(self, self.translations[self.current_language]['error'], f"Failed to clear notes: {str(e)}")
    
    def create_links_section(self):
        """Create online links section - MADE BIGGER"""
        widget = QWidget()
        widget.setMinimumHeight(400)  # Made bigger
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 10px;
                padding: 20px;  /* Increased padding */
            }
        """)
        
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)  # Increased spacing
        
        # Header
        header = QHBoxLayout()
        title = QLabel(f"🔗 {self.translations[self.current_language]['useful_links']}")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")  # Bigger font
        
        add_link_btn = QPushButton(f"➕ {self.translations[self.current_language]['add_link']}")
        add_link_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_link_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 6px 12px;  /* Slightly bigger */
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        add_link_btn.clicked.connect(self.show_add_link_dialog)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(add_link_btn)
        layout.addLayout(header)
        
        # Links display area - MADE BIGGER
        self.links_scroll = QScrollArea()
        self.links_scroll.setWidgetResizable(True)
        self.links_scroll.setMinimumHeight(300)  # Made taller
        self.links_scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: #f8f9fa;
            }
            QScrollBar:vertical {
                width: 12px;
                background-color: #f5f5f5;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #2ecc71;
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #27ae60;
            }
        """)
        
        self.links_container = QWidget()
        self.links_layout = QVBoxLayout(self.links_container)
        self.links_layout.setSpacing(10)  # Increased spacing
        self.links_layout.setContentsMargins(12, 12, 12, 12)  # Increased margins
        
        self.links_scroll.setWidget(self.links_container)
        layout.addWidget(self.links_scroll, 1)  # Give it stretch factor
        
        return widget
    
    def load_links_from_db(self):
        """Load links from database"""
        try:
            conn = sqlite3.connect("supermarket.db")
            cursor = conn.cursor()
            
            # Create links table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS dashboard_links (
                    link_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    link_name TEXT NOT NULL,
                    link_url TEXT NOT NULL,
                    category TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            """)
            
            # Insert default links if table is empty
            cursor.execute("SELECT COUNT(*) FROM dashboard_links")
            if cursor.fetchone()[0] == 0:
                default_links = [
                    ("Google Drive", "https://drive.google.com", "Cloud Storage"),
                    ("Supplier Portal", "https://example.com/suppliers", "Business"),
                    ("Bank Website", "https://bank.example.com", "Finance"),
                    ("Email", "https://mail.google.com", "Communication"),
                    ("Analytics", "https://analytics.example.com", "Reports")
                ]
                for name, url, category in default_links:
                    cursor.execute(
                        "INSERT INTO dashboard_links (link_name, link_url, category) VALUES (?, ?, ?)",
                        (name, url, category)
                    )
                conn.commit()
            
            cursor.execute("SELECT * FROM dashboard_links WHERE is_active = 1 ORDER BY link_name")
            self.links = cursor.fetchall()
            conn.close()
        except Exception as e:
            print(f"Error loading links: {e}")
            self.links = []
    
    def update_links_display(self):
        """Update links display area"""
        # Clear existing links
        while self.links_layout.count():
            item = self.links_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add links
        for link in self.links:
            link_widget = self.create_link_widget(link)
            self.links_layout.addWidget(link_widget)
        
        if not self.links:
            empty_label = QLabel(self.translations[self.current_language]['no_links'])
            empty_label.setStyleSheet("color: #95a5a6; font-style: italic; font-size: 14px; text-align: center; padding: 40px;")  # Bigger text
            self.links_layout.addWidget(empty_label)
        
        self.links_layout.addStretch()
    
    def create_link_widget(self, link):
        """Create a single link widget - MADE BIGGER"""
        link_id = link[0]
        link_name = link[1]
        link_url = link[2]
        category = link[3]
        
        widget = QWidget()
        widget.setMinimumHeight(70)  # Taller links
        widget.setCursor(Qt.CursorShape.PointingHandCursor)
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 1px solid #dfe6e9;
                border-radius: 8px;  /* Bigger radius */
                padding: 12px;  /* More padding */
            }
            QWidget:hover {
                background-color: #f1f2f6;
                border-color: #3498db;
            }
        """)
        
        layout = QHBoxLayout(widget)
        layout.setSpacing(12)  # More spacing
        
        # Link icon and name
        link_icon = QLabel("🔗")
        link_icon.setFixedWidth(40)  # Bigger icon
        link_icon.setStyleSheet("font-size: 18px;")  # Bigger icon
        
        link_info = QVBoxLayout()
        link_info.setSpacing(4)
        
        name_label = QLabel(link_name)
        name_label.setStyleSheet("font-weight: 500; color: #2d3436; font-size: 14px;")  # Bigger font
        
        # Truncate URL for display
        display_url = link_url
        if len(link_url) > 60:
            display_url = link_url[:50] + "..." + link_url[-10:]
        url_label = QLabel(display_url)
        url_label.setStyleSheet("color: #636e72; font-size: 12px;")  # Slightly bigger
        
        link_info.addWidget(name_label)
        link_info.addWidget(url_label)
        
        # Category badge
        category_widget = QWidget()
        if category:
            category_label = QLabel(category)
            category_label.setStyleSheet("""
                QLabel {
                    background-color: #dfe6e9;
                    color: #2d3436;
                    padding: 3px 8px;  /* Bigger padding */
                    border-radius: 4px;
                    font-size: 11px;  /* Slightly bigger */
                }
            """)
            category_widget = category_label
        
        # Delete button
        delete_btn = QPushButton("×")
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setFixedSize(24, 24)  # Bigger button
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff7675;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 14px;  /* Bigger font */
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d63031;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_link(link_id))
        
        layout.addWidget(link_icon)
        layout.addLayout(link_info, 1)
        if category:
            layout.addWidget(category_widget)
        layout.addWidget(delete_btn)
        
        # Open link on click
        widget.mousePressEvent = lambda e, url=link_url: webbrowser.open(url)
        
        return widget
    
    def show_add_link_dialog(self):
        """Show dialog to add new link - MADE BIGGER"""
        dialog = QDialog(self)
        dialog.setWindowTitle(self.translations[self.current_language]['add_new_link'])
        dialog.setFixedSize(450, 250)  # Bigger dialog
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        form = QFormLayout()
        form.setSpacing(10)
        
        name_input = QLineEdit()
        name_input.setPlaceholderText(self.translations[self.current_language]['example_link_name'])
        name_input.setMinimumHeight(35)  # Taller input
        
        url_input = QLineEdit()
        url_input.setPlaceholderText(self.translations[self.current_language]['example_url'])
        url_input.setMinimumHeight(35)  # Taller input
        
        category_input = QLineEdit()
        category_input.setPlaceholderText(self.translations[self.current_language]['example_category'])
        category_input.setMinimumHeight(35)  # Taller input
        
        form.addRow(f"{self.translations[self.current_language]['link_name']}:", name_input)
        form.addRow(f"{self.translations[self.current_language]['url']}:", url_input)
        form.addRow(f"{self.translations[self.current_language]['category']}:", category_input)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(lambda: self.save_link(
            dialog, name_input.text(), url_input.text(), category_input.text()
        ))
        buttons.rejected.connect(dialog.reject)
        
        layout.addLayout(form)
        layout.addWidget(buttons)
        dialog.exec()
    
    def save_link(self, dialog, name, url, category):
        """Save new link to database"""
        if not name or not url:
            QMessageBox.warning(self, self.translations[self.current_language]['error'], self.translations[self.current_language]['fill_both'])
            return
        
        # Basic URL validation
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        try:
            conn = sqlite3.connect("supermarket.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO dashboard_links (link_name, link_url, category) VALUES (?, ?, ?)",
                (name.strip(), url.strip(), category.strip() if category else None)
            )
            conn.commit()
            conn.close()
            
            self.load_links_from_db()
            self.update_links_display()
            dialog.accept()
            
        except Exception as e:
            QMessageBox.warning(self, self.translations[self.current_language]['error'], f"Failed to save link: {str(e)}")
    
    def delete_link(self, link_id):
        """Delete a link"""
        reply = QMessageBox.question(
            self, self.translations[self.current_language]['delete_link'],
            self.translations[self.current_language]['confirm_delete_link'],
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = sqlite3.connect("supermarket.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE dashboard_links SET is_active = 0 WHERE link_id = ?", (link_id,))
                conn.commit()
                conn.close()
                
                self.load_links_from_db()
                self.update_links_display()
                
            except Exception as e:
                print(f"Error deleting link: {e}")
    
    def create_activities_section(self):
        """Create recent activities section"""
        widget = QWidget()
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        
        layout = QVBoxLayout(widget)
        
        title = QLabel(f"📋 {self.translations[self.current_language]['recent_activities']}")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title)
        
        self.activities_scroll = QScrollArea()
        self.activities_scroll.setWidgetResizable(True)
        self.activities_scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: #f8f9fa;
            }
        """)
        
        self.activities_container = QWidget()
        self.activities_layout = QVBoxLayout(self.activities_container)
        self.activities_layout.setSpacing(5)
        self.activities_layout.setContentsMargins(10, 10, 10, 10)
        
        self.activities_scroll.setWidget(self.activities_container)
        layout.addWidget(self.activities_scroll)
        
        return widget
    
    def load_recent_activities(self):
        """Load recent activities from all tables"""
        activities = []
        
        try:
            conn = sqlite3.connect("supermarket.db")
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # First check what tables exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            existing_tables = [row['name'] for row in cursor.fetchall()]
            
            # Check for sales activities - only if sales table exists
            if 'sales' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT '💰 Sale' as type, invoice_number as description, sale_date as timestamp
                        FROM sales ORDER BY sale_date DESC LIMIT 3
                    """)
                    activities.extend(cursor.fetchall())
                except Exception as e:
                    print(f"Error loading sales activities: {e}")
            
            # Check for inventory adjustments - only if table exists
            if 'inventory_adjustments' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT '📦 Adjustment' as type, reason as description, adjustment_date as timestamp
                        FROM inventory_adjustments ORDER BY adjustment_date DESC LIMIT 3
                    """)
                    activities.extend(cursor.fetchall())
                except Exception as e:
                    print(f"Error loading inventory activities: {e}")
            
            # Check for expenses - only if table exists
            if 'expenses' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT '💸 Expense' as type, description, expense_date as timestamp
                        FROM expenses ORDER BY expense_date DESC LIMIT 3
                    """)
                    activities.extend(cursor.fetchall())
                except Exception as e:
                    print(f"Error loading expense activities: {e}")
            
            # Check for purchases - only if table exists
            if 'purchases' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT '🏢 Purchase' as type, invoice_number as description, purchase_date as timestamp
                        FROM purchases ORDER BY purchase_date DESC LIMIT 3
                    """)
                    activities.extend(cursor.fetchall())
                except Exception as e:
                    print(f"Error loading purchase activities: {e}")
            
            # Check for new products added
            if 'products' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT '📦 New Product' as type, name_en as description, created_at as timestamp
                        FROM products ORDER BY created_at DESC LIMIT 2
                    """)
                    activities.extend(cursor.fetchall())
                except Exception as e:
                    print(f"Error loading product activities: {e}")
            
            # Check for new categories added
            if 'categories' in existing_tables:
                try:
                    cursor.execute("""
                        SELECT '📂 New Category' as type, name_en as description, created_at as timestamp
                        FROM categories ORDER BY created_at DESC LIMIT 2
                    """)
                    activities.extend(cursor.fetchall())
                except Exception as e:
                    print(f"Error loading category activities: {e}")
            
            conn.close()
            
            # Sort by timestamp and limit
            def get_timestamp(activity):
                ts = activity.get('timestamp', '')
                return ts if ts else ''
            
            activities.sort(key=get_timestamp, reverse=True)
            self.activities = activities[:10]  # Get only 10 most recent
            
        except Exception as e:
            print(f"Error loading activities: {e}")
            self.activities = []
    
    def update_activities_display(self):
        """Update activities display area"""
        # Clear existing activities
        while self.activities_layout.count():
            item = self.activities_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add activities
        for activity in self.activities:
            activity_widget = self.create_activity_widget(activity)
            self.activities_layout.addWidget(activity_widget)
        
        if not self.activities:
            empty_label = QLabel(self.translations[self.current_language]['no_activities'])
            empty_label.setStyleSheet("color: #95a5a6; font-style: italic; text-align: center; padding: 20px;")
            self.activities_layout.addWidget(empty_label)
        
        self.activities_layout.addStretch()
    
    def create_activity_widget(self, activity):
        """Create a single activity widget"""
        widget = QWidget()
        
        layout = QHBoxLayout(widget)
        layout.setSpacing(10)
        
        # Icon based on type
        activity_type = activity.get('type', 'Activity') if isinstance(activity, dict) else 'Activity'
        icon = self.get_activity_icon(activity_type)
        
        icon_label = QLabel(icon)
        icon_label.setFixedWidth(30)
        
        # Activity info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        desc = activity.get('description', 'Activity') if isinstance(activity, dict) else str(activity)
        desc_label = QLabel(str(desc)[:80] + "..." if len(str(desc)) > 80 else str(desc))
        desc_label.setStyleSheet("color: #2d3436;")
        
        timestamp = activity.get('timestamp', '') if isinstance(activity, dict) else ''
        time_label = QLabel(str(timestamp)[:19] if timestamp else "")
        time_label.setStyleSheet("color: #95a5a6; font-size: 11px;")
        
        info_layout.addWidget(desc_label)
        info_layout.addWidget(time_label)
        
        layout.addWidget(icon_label)
        layout.addLayout(info_layout, 1)
        
        return widget
    
    def get_activity_icon(self, activity_type):
        """Get appropriate icon for activity type"""
        icons = {
            '💰 Sale': '💰',
            '📦 Adjustment': '📦',
            '📦 New Product': '📦',
            '📂 New Category': '📂',
            '💸 Expense': '💸',
            '🏢 Purchase': '🏢',
            '📊 Loan': '📊',
            '👥 Customer': '👥',
            '⚙️ Settings': '⚙️',
            '📈 Report': '📈'
        }
        return icons.get(activity_type, '📋')
    
    def on_language_changed(self, language):
        """Handle language change"""
        self.current_language = language
        # Update UI elements that use translations
        self.refresh_all_data()
    
    def on_theme_changed(self, theme):
        """Handle theme change"""
        # Update styling based on theme
        pass