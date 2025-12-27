# settings.py - FIXED VERSION
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import json
import csv
import os
from datetime import datetime
from database import get_db

class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent_window = parent  # Reference to main window for navigation/updates
        self.db = get_db()
        self.current_language = 'en'
        self.current_theme = 'light'
        self.translations = {}
        
        self.setup_ui()
        self.load_translations()
        self.load_settings()
        self.load_categories()
        self.load_users()
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("⚙️ Settings")
        title_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # Tab widget for different settings sections
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #f8f9fa;
                padding: 10px 20px;
                margin-right: 2px;
                border: 1px solid #ddd;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: white;
                font-weight: bold;
                color: #3498db;
            }
            QTabBar::tab:hover {
                background-color: #e9ecef;
            }
        """)
        
        # Create all tabs
        self.tab_widget.addTab(self.create_general_tab(), "General")
        self.tab_widget.addTab(self.create_appearance_tab(), "Appearance")
        self.tab_widget.addTab(self.create_category_tab(), "Categories")
        self.tab_widget.addTab(self.create_shop_tab(), "Shop Info")
        self.tab_widget.addTab(self.create_backup_tab(), "Backup")
        self.tab_widget.addTab(self.create_users_tab(), "Users")
        
        main_layout.addWidget(self.tab_widget)
        
        # Save button
        save_btn = QPushButton("💾 Save All Settings")
        save_btn.setMinimumHeight(50)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        save_btn.clicked.connect(self.save_all_settings)
        main_layout.addWidget(save_btn)
        
        self.setLayout(main_layout)
    
    # ==================== GENERAL TAB ====================
    
    def create_general_tab(self):
        """Create general settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Shop Information Section
        shop_group = QGroupBox("🏪 Shop Information")
        shop_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """)
        
        shop_layout = QFormLayout(shop_group)
        shop_layout.setSpacing(15)
        
        # Shop Name
        self.shop_name_en = QLineEdit()
        self.shop_name_en.setPlaceholderText("Shop name in English")
        self.shop_name_en.setMinimumHeight(35)
        
        self.shop_name_ku = QLineEdit()
        self.shop_name_ku.setPlaceholderText("ناوی دوکان بە کوردی")
        self.shop_name_ku.setMinimumHeight(35)
        
        self.shop_name_ar = QLineEdit()
        self.shop_name_ar.setPlaceholderText("اسم المتجر بالعربية")
        self.shop_name_ar.setMinimumHeight(35)
        
        shop_layout.addRow("Shop Name (EN):", self.shop_name_en)
        shop_layout.addRow("Shop Name (KU):", self.shop_name_ku)
        shop_layout.addRow("Shop Name (AR):", self.shop_name_ar)
        
        # Address and Contact
        self.shop_address = QTextEdit()
        self.shop_address.setPlaceholderText("Shop address")
        self.shop_address.setMaximumHeight(70)
        
        self.shop_phone = QLineEdit()
        self.shop_phone.setPlaceholderText("Phone number")
        self.shop_phone.setMinimumHeight(35)
        
        self.shop_email = QLineEdit()
        self.shop_email.setPlaceholderText("Email address")
        self.shop_email.setMinimumHeight(35)
        
        self.shop_website = QLineEdit()
        self.shop_website.setPlaceholderText("Website URL")
        self.shop_website.setMinimumHeight(35)
        
        self.tax_number = QLineEdit()
        self.tax_number.setPlaceholderText("Tax identification number")
        self.tax_number.setMinimumHeight(35)
        
        shop_layout.addRow("Address:", self.shop_address)
        shop_layout.addRow("Phone:", self.shop_phone)
        shop_layout.addRow("Email:", self.shop_email)
        shop_layout.addRow("Website:", self.shop_website)
        shop_layout.addRow("Tax Number:", self.tax_number)
        
        layout.addWidget(shop_group)
        
        # Invoice Settings Section
        invoice_group = QGroupBox("🧾 Invoice Settings")
        invoice_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #9b59b6;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        invoice_layout = QFormLayout(invoice_group)
        invoice_layout.setSpacing(12)
        
        self.invoice_prefix = QLineEdit()
        self.invoice_prefix.setPlaceholderText("e.g., INV")
        self.invoice_prefix.setMinimumHeight(35)
        
        self.next_invoice_number = QSpinBox()
        self.next_invoice_number.setMinimum(1)
        self.next_invoice_number.setMaximum(999999)
        self.next_invoice_number.setMinimumHeight(35)
        
        self.tax_rate = QDoubleSpinBox()
        self.tax_rate.setSuffix("%")
        self.tax_rate.setMinimum(0)
        self.tax_rate.setMaximum(100)
        self.tax_rate.setDecimals(2)
        self.tax_rate.setMinimumHeight(35)
        
        invoice_layout.addRow("Invoice Prefix:", self.invoice_prefix)
        invoice_layout.addRow("Next Invoice Number:", self.next_invoice_number)
        invoice_layout.addRow("Default Tax Rate:", self.tax_rate)
        
        layout.addWidget(invoice_group)
        layout.addStretch()
        
        return tab
    
    # ==================== APPEARANCE TAB ====================
    
    def create_appearance_tab(self):
        """Create appearance settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Language Selection
        lang_group = QGroupBox("🌐 Language")
        lang_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        lang_layout = QVBoxLayout(lang_group)
        
        lang_buttons = QWidget()
        lang_btn_layout = QHBoxLayout(lang_buttons)
        
        self.lang_en = QRadioButton("English")
        self.lang_ku = QRadioButton("کوردی")
        self.lang_ar = QRadioButton("العربية")
        
        # Set font for Kurdish and Arabic
        font_ku_ar = QFont()
        font_ku_ar.setPointSize(12)
        self.lang_ku.setFont(font_ku_ar)
        self.lang_ar.setFont(font_ku_ar)
        
        lang_btn_layout.addWidget(self.lang_en)
        lang_btn_layout.addWidget(self.lang_ku)
        lang_btn_layout.addWidget(self.lang_ar)
        lang_btn_layout.addStretch()
        
        # Group the radio buttons
        self.language_group = QButtonGroup()
        self.language_group.addButton(self.lang_en)
        self.language_group.addButton(self.lang_ku)
        self.language_group.addButton(self.lang_ar)
        
        lang_layout.addWidget(lang_buttons)
        layout.addWidget(lang_group)
        
        # Theme Selection
        theme_group = QGroupBox("🎨 Theme")
        theme_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #9b59b6;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        theme_layout = QVBoxLayout(theme_group)
        
        theme_buttons = QWidget()
        theme_btn_layout = QHBoxLayout(theme_buttons)
        
        self.theme_light = QRadioButton("Light")
        self.theme_dark = QRadioButton("Dark")
        
        theme_btn_layout.addWidget(self.theme_light)
        theme_btn_layout.addWidget(self.theme_dark)
        theme_btn_layout.addStretch()
        
        # Group the theme buttons
        self.theme_group = QButtonGroup()
        self.theme_group.addButton(self.theme_light)
        self.theme_group.addButton(self.theme_dark)
        
        theme_layout.addWidget(theme_buttons)
        layout.addWidget(theme_group)
        
        # Currency Selection
        currency_group = QGroupBox("💰 Currency")
        currency_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #f39c12;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        currency_layout = QVBoxLayout(currency_group)
        
        currency_buttons = QWidget()
        currency_btn_layout = QHBoxLayout(currency_buttons)
        
        self.currency_usd = QRadioButton("USD $")
        self.currency_iqd = QRadioButton("IQD ع.د")
        self.currency_dinar = QRadioButton("د.ع")
        
        # Set font for Arabic
        font_arabic = QFont()
        font_arabic.setPointSize(12)
        self.currency_dinar.setFont(font_arabic)
        
        currency_btn_layout.addWidget(self.currency_usd)
        currency_btn_layout.addWidget(self.currency_iqd)
        currency_btn_layout.addWidget(self.currency_dinar)
        currency_btn_layout.addStretch()
        
        # Group the currency buttons
        self.currency_group = QButtonGroup()
        self.currency_group.addButton(self.currency_usd)
        self.currency_group.addButton(self.currency_iqd)
        self.currency_group.addButton(self.currency_dinar)
        
        currency_layout.addWidget(currency_buttons)
        layout.addWidget(currency_group)
        
        # Receipt Customization
        receipt_group = QGroupBox("🧾 Receipt Customization")
        receipt_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #2ecc71;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        receipt_layout = QFormLayout(receipt_group)
        receipt_layout.setSpacing(12)
        
        self.receipt_header = QTextEdit()
        self.receipt_header.setPlaceholderText("Receipt header text...")
        self.receipt_header.setMaximumHeight(80)
        
        self.receipt_footer = QTextEdit()
        self.receipt_footer.setPlaceholderText("Receipt footer text...")
        self.receipt_footer.setMaximumHeight(80)
        
        receipt_layout.addRow("Receipt Header:", self.receipt_header)
        receipt_layout.addRow("Receipt Footer:", self.receipt_footer)
        
        layout.addWidget(receipt_group)
        layout.addStretch()
        
        return tab
    
    # ==================== CATEGORY TAB ====================
    
    def create_category_tab(self):
        """Create category management tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        cat_title = QLabel("📂 Category Management")
        cat_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        
        self.add_category_btn = QPushButton("➕ Add Category")
        self.add_category_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_category_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        self.add_category_btn.clicked.connect(self.show_add_category_form)
        
        header_layout.addWidget(cat_title)
        header_layout.addStretch()
        header_layout.addWidget(self.add_category_btn)
        layout.addLayout(header_layout)
        
        # Categories table
        self.cat_table = QTableWidget()
        self.cat_table.setColumnCount(6)
        self.cat_table.setHorizontalHeaderLabels([
            "ID", "Code", "Name (EN)", "Name (KU)", "Name (AR)", "Actions"
        ])
        
        # Set column widths
        self.cat_table.setColumnWidth(0, 60)
        self.cat_table.setColumnWidth(1, 100)
        self.cat_table.setColumnWidth(2, 150)
        self.cat_table.setColumnWidth(3, 150)
        self.cat_table.setColumnWidth(4, 150)
        self.cat_table.setColumnWidth(5, 100)
        
        self.cat_table.horizontalHeader().setStretchLastSection(True)
        self.cat_table.setAlternatingRowColors(True)
        self.cat_table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 12px;
                border: none;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        
        layout.addWidget(self.cat_table)
        
        return tab
    
    # ==================== SHOP INFO TAB ====================
    
    def create_shop_tab(self):
        """Create shop information tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Business Hours
        hours_group = QGroupBox("🕒 Business Hours")
        hours_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        hours_layout = QVBoxLayout(hours_group)
        
        self.business_hours = QTextEdit()
        self.business_hours.setPlaceholderText("Example:\nMonday-Friday: 8:00 AM - 10:00 PM\nSaturday-Sunday: 9:00 AM - 8:00 PM")
        self.business_hours.setMaximumHeight(150)
        
        hours_layout.addWidget(self.business_hours)
        layout.addWidget(hours_group)
        
        # Stock Settings
        stock_group = QGroupBox("📊 Stock Settings")
        stock_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #e74c3c;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        stock_layout = QFormLayout(stock_group)
        stock_layout.setSpacing(12)
        
        self.low_stock_threshold = QSpinBox()
        self.low_stock_threshold.setMinimum(1)
        self.low_stock_threshold.setMaximum(1000)
        self.low_stock_threshold.setValue(10)
        self.low_stock_threshold.setMinimumHeight(35)
        
        self.default_min_stock = QSpinBox()
        self.default_min_stock.setMinimum(0)
        self.default_min_stock.setMaximum(1000)
        self.default_min_stock.setValue(10)
        self.default_min_stock.setMinimumHeight(35)
        
        self.default_max_stock = QSpinBox()
        self.default_max_stock.setMinimum(1)
        self.default_max_stock.setMaximum(10000)
        self.default_max_stock.setValue(100)
        self.default_max_stock.setMinimumHeight(35)
        
        stock_layout.addRow("Low Stock Threshold:", self.low_stock_threshold)
        stock_layout.addRow("Default Min Stock:", self.default_min_stock)
        stock_layout.addRow("Default Max Stock:", self.default_max_stock)
        
        layout.addWidget(stock_group)
        
        # Timezone
        timezone_group = QGroupBox("⏰ Timezone")
        timezone_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #f39c12;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        timezone_layout = QFormLayout(timezone_group)
        
        self.timezone = QComboBox()
        self.timezone.addItems([
            "Asia/Baghdad",
            "Asia/Tehran",
            "Asia/Dubai",
            "Europe/London",
            "America/New_York"
        ])
        self.timezone.setMinimumHeight(35)
        
        timezone_layout.addRow("Timezone:", self.timezone)
        layout.addWidget(timezone_group)
        
        layout.addStretch()
        return tab
    
    # ==================== BACKUP TAB ====================
    
    def create_backup_tab(self):
        """Create backup and restore tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Backup Section
        backup_group = QGroupBox("💾 Backup Database")
        backup_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        backup_layout = QVBoxLayout(backup_group)
        
        backup_btn = QPushButton("📂 Create Backup")
        backup_btn.setMinimumHeight(45)
        backup_btn.setStyleSheet("""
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
        backup_btn.clicked.connect(self.create_backup)
        
        backup_layout.addWidget(backup_btn)
        layout.addWidget(backup_group)
        
        # Auto Backup Settings
        auto_backup_group = QGroupBox("🔄 Auto Backup")
        auto_backup_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #9b59b6;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        auto_backup_layout = QFormLayout(auto_backup_group)
        
        self.auto_backup_days = QComboBox()
        self.auto_backup_days.addItems([
            "Never",
            "Daily",
            "Every 3 days",
            "Weekly",
            "Monthly"
        ])
        self.auto_backup_days.setMinimumHeight(35)
        
        auto_backup_layout.addRow("Auto Backup:", self.auto_backup_days)
        layout.addWidget(auto_backup_group)
        
        # Export Section
        export_group = QGroupBox("📤 Export Data")
        export_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #f39c12;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        export_layout = QVBoxLayout(export_group)
        
        export_btn = QPushButton("📊 Export to CSV")
        export_btn.setMinimumHeight(45)
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        export_btn.clicked.connect(self.export_data)
        
        export_layout.addWidget(export_btn)
        layout.addWidget(export_group)
        
        # Restore Section
        restore_group = QGroupBox("📥 Restore Data")
        restore_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #e74c3c;
                border-radius: 10px;
                padding-top: 15px;
                margin-top: 20px;
            }
        """)
        
        restore_layout = QVBoxLayout(restore_group)
        
        restore_btn = QPushButton("🔄 Restore from Backup")
        restore_btn.setMinimumHeight(45)
        restore_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        restore_btn.clicked.connect(self.restore_backup)
        
        restore_layout.addWidget(restore_btn)
        layout.addWidget(restore_group)
        
        layout.addStretch()
        return tab
    
    # ==================== USERS TAB ====================
    
    def create_users_tab(self):
        """Create user management tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        users_title = QLabel("👥 User Management")
        users_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        
        self.add_user_btn = QPushButton("➕ Add User")
        self.add_user_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        self.add_user_btn.clicked.connect(self.show_add_user_form)
        
        header_layout.addWidget(users_title)
        header_layout.addStretch()
        header_layout.addWidget(self.add_user_btn)
        layout.addLayout(header_layout)
        
        # Users table
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(6)
        self.users_table.setHorizontalHeaderLabels([
            "ID", "Username", "Full Name", "Role", "Status", "Actions"
        ])
        
        # Set column widths
        self.users_table.setColumnWidth(0, 60)
        self.users_table.setColumnWidth(1, 120)
        self.users_table.setColumnWidth(2, 150)
        self.users_table.setColumnWidth(3, 100)
        self.users_table.setColumnWidth(4, 80)
        self.users_table.setColumnWidth(5, 100)
        
        self.users_table.horizontalHeader().setStretchLastSection(True)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 12px;
                border: none;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        
        layout.addWidget(self.users_table)
        
        return tab
    
    # ==================== CATEGORY METHODS ====================
    
    def load_categories(self):
        """Load categories into table"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM categories WHERE is_active = 1 ORDER BY category_id")
            categories = [dict(row) for row in cursor.fetchall()]
            
            self.cat_table.setRowCount(len(categories))
            
            for row, category in enumerate(categories):
                self.cat_table.setItem(row, 0, QTableWidgetItem(str(category['category_id'])))
                self.cat_table.setItem(row, 1, QTableWidgetItem(category['category_code']))
                self.cat_table.setItem(row, 2, QTableWidgetItem(category['name_en']))
                self.cat_table.setItem(row, 3, QTableWidgetItem(category.get('name_ku', '')))
                self.cat_table.setItem(row, 4, QTableWidgetItem(category.get('name_ar', '')))
                
                actions_widget = self.create_category_actions(category['category_id'])
                self.cat_table.setCellWidget(row, 5, actions_widget)
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading categories: {e}")
    
    def create_category_actions(self, category_id):
        """Create actions widget for category row"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        edit_btn = QPushButton("✏️")
        edit_btn.setFixedSize(30, 30)
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setToolTip("Edit Category")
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
        edit_btn.clicked.connect(lambda: self.edit_category(category_id))
        
        delete_btn = QPushButton("🗑️")
        delete_btn.setFixedSize(30, 30)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setToolTip("Delete Category")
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
        delete_btn.clicked.connect(lambda: self.delete_category(category_id))
        
        layout.addWidget(edit_btn)
        layout.addWidget(delete_btn)
        layout.addStretch()
        
        return widget
    
    def show_add_category_form(self):
        """Show form to add new category"""
        dialog = QDialog(self)
        dialog.setWindowTitle("➕ Add New Category")
        dialog.setFixedSize(500, 400)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        title = QLabel("New Category Information")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        # Generate default code
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(category_id) FROM categories")
            max_id = cursor.fetchone()[0] or 0
            default_code = f"CAT{max_id + 1:03d}"
            conn.close()
        except:
            default_code = "CAT001"
        
        self.cat_code_input = QLineEdit(default_code)
        self.cat_code_input.setMinimumHeight(35)
        
        self.cat_name_en_input = QLineEdit()
        self.cat_name_en_input.setPlaceholderText("Category name in English")
        self.cat_name_en_input.setMinimumHeight(35)
        
        self.cat_name_ku_input = QLineEdit()
        self.cat_name_ku_input.setPlaceholderText("ناوی پۆل بە کوردی")
        self.cat_name_ku_input.setMinimumHeight(35)
        
        self.cat_name_ar_input = QLineEdit()
        self.cat_name_ar_input.setPlaceholderText("اسم الفئة بالعربية")
        self.cat_name_ar_input.setMinimumHeight(35)
        
        self.cat_desc_input = QTextEdit()
        self.cat_desc_input.setPlaceholderText("Category description...")
        self.cat_desc_input.setMaximumHeight(80)
        
        form_layout.addRow("Category Code:", self.cat_code_input)
        form_layout.addRow("Name (English):", self.cat_name_en_input)
        form_layout.addRow("Name (Kurdish):", self.cat_name_ku_input)
        form_layout.addRow("Name (Arabic):", self.cat_name_ar_input)
        form_layout.addRow("Description:", self.cat_desc_input)
        
        layout.addLayout(form_layout)
        
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 Save Category")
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
        save_btn.clicked.connect(lambda: self.save_new_category(dialog))
        
        cancel_btn = QPushButton("❌ Cancel")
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
        self.cat_name_en_input.setFocus()
        dialog.exec()
    
    def save_new_category(self, dialog):
        """Save new category to database"""
        code = self.cat_code_input.text().strip()
        name_en = self.cat_name_en_input.text().strip()
        
        if not code:
            QMessageBox.warning(self, "Error", "Please enter category code")
            self.cat_code_input.setFocus()
            return
        
        if not name_en:
            QMessageBox.warning(self, "Error", "Please enter category name in English")
            self.cat_name_en_input.setFocus()
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM categories WHERE category_code = ?", (code,))
            if cursor.fetchone()[0] > 0:
                QMessageBox.warning(self, "Error", "Category code already exists!")
                self.cat_code_input.setFocus()
                return
            
            category_data = {
                'category_code': code,
                'name_en': name_en,
                'name_ku': self.cat_name_ku_input.text().strip() or None,
                'name_ar': self.cat_name_ar_input.text().strip() or None,
                'description': self.cat_desc_input.toPlainText().strip() or None
            }
            
            columns = ', '.join(category_data.keys())
            placeholders = ', '.join(['?' for _ in category_data])
            
            cursor.execute(
                f"INSERT INTO categories ({columns}) VALUES ({placeholders})",
                tuple(category_data.values())
            )
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", "Category added successfully!")
            self.load_categories()
            dialog.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save category: {str(e)}")
    
    def edit_category(self, category_id):
        """Edit existing category"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM categories WHERE category_id = ?", (category_id,))
            category = cursor.fetchone()
            conn.close()
            
            if not category:
                QMessageBox.warning(self, "Error", "Category not found!")
                return
            
            dialog = QDialog(self)
            dialog.setWindowTitle("✏️ Edit Category")
            dialog.setFixedSize(500, 400)
            
            layout = QVBoxLayout(dialog)
            layout.setSpacing(15)
            
            title = QLabel("Edit Category Information")
            title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(title)
            
            form_layout = QFormLayout()
            form_layout.setSpacing(12)
            
            cat_code_label = QLabel(category['category_code'])
            cat_code_label.setStyleSheet("font-weight: bold; color: #2c3e50; padding: 8px;")
            
            cat_name_en_input = QLineEdit(category['name_en'])
            cat_name_en_input.setMinimumHeight(35)
            
            cat_name_ku_input = QLineEdit(category.get('name_ku', ''))
            cat_name_ku_input.setMinimumHeight(35)
            
            cat_name_ar_input = QLineEdit(category.get('name_ar', ''))
            cat_name_ar_input.setMinimumHeight(35)
            
            cat_desc_input = QTextEdit(category.get('description', ''))
            cat_desc_input.setMaximumHeight(80)
            
            form_layout.addRow("Category Code:", cat_code_label)
            form_layout.addRow("Name (English):", cat_name_en_input)
            form_layout.addRow("Name (Kurdish):", cat_name_ku_input)
            form_layout.addRow("Name (Arabic):", cat_name_ar_input)
            form_layout.addRow("Description:", cat_desc_input)
            
            layout.addLayout(form_layout)
            
            button_layout = QHBoxLayout()
            
            save_btn = QPushButton("💾 Update")
            save_btn.setMinimumHeight(45)
            save_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    font-size: 14px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)
            save_btn.clicked.connect(lambda: self.update_category(
                dialog, category_id, cat_name_en_input.text().strip(),
                cat_name_ku_input.text().strip(), cat_name_ar_input.text().strip(),
                cat_desc_input.toPlainText().strip()
            ))
            
            cancel_btn = QPushButton("❌ Cancel")
            cancel_btn.clicked.connect(dialog.reject)
            
            button_layout.addWidget(cancel_btn)
            button_layout.addWidget(save_btn)
            
            layout.addLayout(button_layout)
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load category: {str(e)}")
    
    def update_category(self, dialog, category_id, name_en, name_ku, name_ar, description):
        """Update category in database"""
        if not name_en:
            QMessageBox.warning(self, "Error", "Please enter category name in English")
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE categories 
                SET name_en = ?, name_ku = ?, name_ar = ?, description = ?
                WHERE category_id = ?
            """, (name_en, name_ku or None, name_ar or None, description or None, category_id))
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", "Category updated successfully!")
            self.load_categories()
            dialog.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update category: {str(e)}")
    
    def delete_category(self, category_id):
        """Delete category (soft delete)"""
        reply = QMessageBox.question(
            self, "Delete Category",
            "Are you sure you want to delete this category?\n\n"
            "Note: Products in this category will become uncategorized.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = self.db.connect()
                cursor = conn.cursor()
                
                cursor.execute("UPDATE categories SET is_active = 0 WHERE category_id = ?", (category_id,))
                cursor.execute("UPDATE products SET category_id = NULL WHERE category_id = ?", (category_id,))
                
                conn.commit()
                conn.close()
                
                QMessageBox.information(self, "Success", "Category deleted successfully!")
                self.load_categories()
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete category: {str(e)}")
    
    # ==================== USER METHODS ====================
    
    def load_users(self):
        """Load users into table"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM users ORDER BY user_id")
            users = [dict(row) for row in cursor.fetchall()]
            
            self.users_table.setRowCount(len(users))
            
            for row, user in enumerate(users):
                self.users_table.setItem(row, 0, QTableWidgetItem(str(user['user_id'])))
                self.users_table.setItem(row, 1, QTableWidgetItem(user['username']))
                self.users_table.setItem(row, 2, QTableWidgetItem(user['full_name']))
                self.users_table.setItem(row, 3, QTableWidgetItem(user['role'].title()))
                
                status = "Active" if user['is_active'] else "Inactive"
                status_item = QTableWidgetItem(status)
                if not user['is_active']:
                    status_item.setForeground(QColor("#95a5a6"))
                self.users_table.setItem(row, 4, status_item)
                
                actions_widget = self.create_user_actions(user['user_id'], user['username'])
                self.users_table.setCellWidget(row, 5, actions_widget)
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading users: {e}")
    
    def create_user_actions(self, user_id, username):
        """Create actions widget for user row"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        edit_btn = QPushButton("✏️")
        edit_btn.setFixedSize(30, 30)
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setToolTip("Edit User")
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
        edit_btn.clicked.connect(lambda: self.edit_user(user_id))
        
        delete_btn = QPushButton("🗑️")
        delete_btn.setFixedSize(30, 30)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setToolTip("Delete User")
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
        delete_btn.clicked.connect(lambda: self.delete_user(user_id, username))
        
        layout.addWidget(edit_btn)
        layout.addWidget(delete_btn)
        layout.addStretch()
        
        return widget
    
    def show_add_user_form(self):
        """Show form to add new user"""
        dialog = QDialog(self)
        dialog.setWindowTitle("➕ Add New User")
        dialog.setFixedSize(500, 500)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        title = QLabel("New User Information")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        self.new_username = QLineEdit()
        self.new_username.setPlaceholderText("Username")
        self.new_username.setMinimumHeight(35)
        
        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText("Password")
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password.setMinimumHeight(35)
        
        self.confirm_password = QLineEdit()
        self.confirm_password.setPlaceholderText("Confirm Password")
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setMinimumHeight(35)
        
        self.full_name = QLineEdit()
        self.full_name.setPlaceholderText("Full Name")
        self.full_name.setMinimumHeight(35)
        
        self.user_role = QComboBox()
        self.user_role.addItems(["admin", "manager", "cashier", "staff"])
        self.user_role.setMinimumHeight(35)
        
        self.user_email = QLineEdit()
        self.user_email.setPlaceholderText("Email (optional)")
        self.user_email.setMinimumHeight(35)
        
        self.user_phone = QLineEdit()
        self.user_phone.setPlaceholderText("Phone (optional)")
        self.user_phone.setMinimumHeight(35)
        
        form_layout.addRow("Username:", self.new_username)
        form_layout.addRow("Password:", self.new_password)
        form_layout.addRow("Confirm Password:", self.confirm_password)
        form_layout.addRow("Full Name:", self.full_name)
        form_layout.addRow("Role:", self.user_role)
        form_layout.addRow("Email:", self.user_email)
        form_layout.addRow("Phone:", self.user_phone)
        
        layout.addLayout(form_layout)
        
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 Save User")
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
        save_btn.clicked.connect(lambda: self.save_new_user(dialog))
        
        cancel_btn = QPushButton("❌ Cancel")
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
        dialog.exec()
    
    def save_new_user(self, dialog):
        """Save new user to database"""
        username = self.new_username.text().strip()
        password = self.new_password.text()
        confirm_password = self.confirm_password.text()
        full_name = self.full_name.text().strip()
        role = self.user_role.currentText()
        
        if not username:
            QMessageBox.warning(self, "Error", "Please enter username")
            self.new_username.setFocus()
            return
        
        if not password:
            QMessageBox.warning(self, "Error", "Please enter password")
            self.new_password.setFocus()
            return
        
        if password != confirm_password:
            QMessageBox.warning(self, "Error", "Passwords do not match")
            self.confirm_password.setFocus()
            return
        
        if not full_name:
            QMessageBox.warning(self, "Error", "Please enter full name")
            self.full_name.setFocus()
            return
        
        try:
            import hashlib
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            # Use direct SQL execution since db.create_user method might not exist
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Check if username already exists
            cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
            if cursor.fetchone()[0] > 0:
                QMessageBox.warning(self, "Error", "Username already exists!")
                self.new_username.setFocus()
                return
            
            # Insert new user
            cursor.execute("""
                INSERT INTO users (username, password_hash, full_name, role, email, phone)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                username, 
                password_hash, 
                full_name, 
                role,
                self.user_email.text().strip() or None,
                self.user_phone.text().strip() or None
            ))
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", "User added successfully!")
            self.load_users()
            dialog.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save user: {str(e)}")
    
    def edit_user(self, user_id):
        """Edit existing user"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            user = cursor.fetchone()
            conn.close()
            
            if not user:
                QMessageBox.warning(self, "Error", "User not found!")
                return
            
            dialog = QDialog(self)
            dialog.setWindowTitle("✏️ Edit User")
            dialog.setFixedSize(500, 450)
            
            layout = QVBoxLayout(dialog)
            layout.setSpacing(15)
            
            title = QLabel("Edit User Information")
            title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(title)
            
            form_layout = QFormLayout()
            form_layout.setSpacing(12)
            
            username_label = QLabel(user['username'])
            username_label.setStyleSheet("font-weight: bold; color: #2c3e50; padding: 8px;")
            
            full_name_input = QLineEdit(user['full_name'])
            full_name_input.setMinimumHeight(35)
            
            role_combo = QComboBox()
            role_combo.addItems(["admin", "manager", "cashier", "staff"])
            role_combo.setCurrentText(user['role'])
            role_combo.setMinimumHeight(35)
            
            email_input = QLineEdit(user.get('email', ''))
            email_input.setMinimumHeight(35)
            
            phone_input = QLineEdit(user.get('phone', ''))
            phone_input.setMinimumHeight(35)
            
            # Status checkbox
            status_checkbox = QCheckBox("Active")
            status_checkbox.setChecked(user['is_active'] == 1)
            
            form_layout.addRow("Username:", username_label)
            form_layout.addRow("Full Name:", full_name_input)
            form_layout.addRow("Role:", role_combo)
            form_layout.addRow("Email:", email_input)
            form_layout.addRow("Phone:", phone_input)
            form_layout.addRow("Status:", status_checkbox)
            
            layout.addLayout(form_layout)
            
            button_layout = QHBoxLayout()
            
            save_btn = QPushButton("💾 Update")
            save_btn.setMinimumHeight(45)
            save_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    font-size: 14px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)
            save_btn.clicked.connect(lambda: self.update_user(
                dialog, user_id, full_name_input.text().strip(),
                role_combo.currentText(), email_input.text().strip(),
                phone_input.text().strip(), status_checkbox.isChecked()
            ))
            
            cancel_btn = QPushButton("❌ Cancel")
            cancel_btn.clicked.connect(dialog.reject)
            
            button_layout.addWidget(cancel_btn)
            button_layout.addWidget(save_btn)
            
            layout.addLayout(button_layout)
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load user: {str(e)}")
    
    def update_user(self, dialog, user_id, full_name, role, email, phone, is_active):
        """Update user in database"""
        if not full_name:
            QMessageBox.warning(self, "Error", "Please enter full name")
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE users 
                SET full_name = ?, role = ?, email = ?, phone = ?, is_active = ?
                WHERE user_id = ?
            """, (
                full_name, 
                role, 
                email or None, 
                phone or None,
                1 if is_active else 0,
                user_id
            ))
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", "User updated successfully!")
            self.load_users()
            dialog.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update user: {str(e)}")
    
    def delete_user(self, user_id, username):
        """Delete user (soft delete)"""
        if username == "admin":
            QMessageBox.warning(self, "Error", "Cannot delete admin user!")
            return
        
        reply = QMessageBox.question(
            self, "Delete User",
            f"Are you sure you want to delete user '{username}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = self.db.connect()
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET is_active = 0 WHERE user_id = ?", (user_id,))
                conn.commit()
                conn.close()
                
                QMessageBox.information(self, "Success", "User deleted successfully!")
                self.load_users()
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete user: {str(e)}")
    
    # ==================== SETTINGS METHODS ====================
    
    def load_translations(self):
        """Load translations"""
        try:
            self.translations = self.db.get_translations(self.current_language)
        except:
            pass
    
    def load_settings(self):
        """Load settings from database"""
        try:
            # Get shop settings from database
            settings = self.db.get_shop_settings()
            
            if settings:
                self.shop_name_en.setText(settings.get('shop_name_en', ''))
                self.shop_name_ku.setText(settings.get('shop_name_ku', ''))
                self.shop_name_ar.setText(settings.get('shop_name_ar', ''))
                self.shop_address.setPlainText(settings.get('address', ''))
                self.shop_phone.setText(settings.get('phone', ''))
                self.shop_email.setText(settings.get('email', ''))
                self.shop_website.setText(settings.get('website', ''))
                self.tax_number.setText(settings.get('tax_number', ''))
                self.invoice_prefix.setText(settings.get('invoice_prefix', 'INV'))
                self.next_invoice_number.setValue(settings.get('next_invoice_number', 1001))
                self.tax_rate.setValue(settings.get('tax_rate', 0))
                self.low_stock_threshold.setValue(settings.get('low_stock_threshold', 10))
                self.timezone.setCurrentText(settings.get('timezone', 'Asia/Baghdad'))
                self.receipt_header.setPlainText(settings.get('receipt_header', ''))
                self.receipt_footer.setPlainText(settings.get('receipt_footer', ''))
                self.business_hours.setPlainText(settings.get('business_hours', ''))
            
            # Set language, theme, currency from user preferences or defaults
            self.set_language(self.current_language)
            self.set_theme(self.current_theme)
            
        except Exception as e:
            print(f"Error loading settings: {e}")
    
    def set_language(self, language):
        """Set language radio button"""
        if language == 'en':
            self.lang_en.setChecked(True)
        elif language == 'ku':
            self.lang_ku.setChecked(True)
        elif language == 'ar':
            self.lang_ar.setChecked(True)
    
    def set_theme(self, theme):
        """Set theme radio button"""
        if theme == 'light':
            self.theme_light.setChecked(True)
        else:
            self.theme_dark.setChecked(True)
    
    def save_all_settings(self):
        """Save all settings to database"""
        try:
            # Prepare settings data
            settings_data = {
                'shop_name_en': self.shop_name_en.text(),
                'shop_name_ku': self.shop_name_ku.text(),
                'shop_name_ar': self.shop_name_ar.text(),
                'address': self.shop_address.toPlainText(),
                'phone': self.shop_phone.text(),
                'email': self.shop_email.text(),
                'website': self.shop_website.text(),
                'tax_number': self.tax_number.text(),
                'invoice_prefix': self.invoice_prefix.text(),
                'next_invoice_number': self.next_invoice_number.value(),
                'tax_rate': self.tax_rate.value(),
                'low_stock_threshold': self.low_stock_threshold.value(),
                'timezone': self.timezone.currentText(),
                'receipt_header': self.receipt_header.toPlainText(),
                'receipt_footer': self.receipt_footer.toPlainText(),
                'business_hours': self.business_hours.toPlainText()
            }
            
            # Update in database
            success = self.db.update_shop_settings(settings_data)
            
            if not success:
                QMessageBox.critical(self, "Error", "Failed to save shop settings")
                return
            
            # Update current language and theme
            if self.lang_en.isChecked():
                new_language = 'en'
            elif self.lang_ku.isChecked():
                new_language = 'ku'
            elif self.lang_ar.isChecked():
                new_language = 'ar'
            else:
                new_language = 'en'
            
            if self.theme_light.isChecked():
                new_theme = 'light'
            else:
                new_theme = 'dark'
            
            # Update user preferences if changed
            if new_language != self.current_language or new_theme != self.current_theme:
                try:
                    conn = self.db.connect()
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE users SET 
                        language_preference = ?, theme_preference = ? 
                        WHERE user_id = 1
                    """, (new_language, new_theme))
                    conn.commit()
                    conn.close()
                    
                    self.current_language = new_language
                    self.current_theme = new_theme
                    
                except Exception as e:
                    print(f"Error updating user preferences: {e}")
            
            QMessageBox.information(self, "Success", "Settings saved successfully!")
            
            # Notify parent window about theme/language changes
            if self.parent_window:
                if hasattr(self.parent_window, 'change_language'):
                    self.parent_window.change_language(new_language)
                if hasattr(self.parent_window, 'change_theme'):
                    self.parent_window.change_theme(new_theme)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save settings: {str(e)}")
    
    def create_backup(self):
        """Create database backup"""
        try:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"backup_supermarket_{timestamp}.db"
            
            success = self.db.backup_database(backup_file)
            
            if success:
                QMessageBox.information(self, "Success", f"Backup created: {backup_file}")
            else:
                QMessageBox.critical(self, "Error", "Failed to create backup")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create backup: {str(e)}")
    
    def export_data(self):
        """Export data to CSV"""
        try:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = f"export_products_{timestamp}.csv"
            
            success = self.db.export_table_to_csv("products", file_path)
            
            if success:
                QMessageBox.information(self, "Success", f"Data exported to: {file_path}")
            else:
                QMessageBox.critical(self, "Error", "Failed to export data")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export data: {str(e)}")
    
    def restore_backup(self):
        """Restore from backup"""
        try:
            # Get backup file
            file_filter = "Database Files (*.db);;All Files (*.*)"
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Backup File", "backups", file_filter
            )
            
            if not file_path:
                return
            
            # Confirm restore
            reply = QMessageBox.question(
                self, "Restore Backup",
                "WARNING: This will replace the current database.\n\n"
                "Are you sure you want to restore from backup?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                import shutil
                import os
                
                # Close database connection first
                try:
                    if self.db.connection:
                        self.db.connection.close()
                except:
                    pass
                
                # Backup current database first
                current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
                shutil.copy2("supermarket.db", f"supermarket_backup_before_restore_{current_time}.db")
                
                # Restore from backup
                shutil.copy2(file_path, "supermarket.db")
                
                # Reinitialize database
                self.db.init_database()
                
                QMessageBox.information(self, "Success", 
                    "Database restored successfully!\n\n"
                    f"Restored from: {os.path.basename(file_path)}\n"
                    "Please restart the application for changes to take effect.")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to restore backup: {str(e)}")
    
    def on_language_changed(self, language):
        """Handle language change"""
        self.current_language = language
        self.load_translations()