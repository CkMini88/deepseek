# accounts.py - Advanced Accounts Management System
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import sqlite3
import hashlib
import json
import os
from datetime import datetime, timedelta
from database import get_db

class AccountsPage(QWidget):
    def __init__(self, parent=None, current_user=None):
        super().__init__()
        self.db = get_db()
        self.parent_window = parent
        self.current_user = current_user or {}
        self.current_language = self.current_user.get('language_preference', 'en')
        self.translations = {}
        self.user_permissions = {}
        
        self.setup_ui()
        self.load_translations()
        self.load_user_permissions()
        self.load_users()
        self.load_activity_logs()
        self.load_current_user_info()
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        self.title_label = QLabel("👥 Accounts Management")
        self.title_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #2c3e50;")
        main_layout.addWidget(self.title_label)
        
        # Tab widget for different sections
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QTabBar::tab {
                padding: 10px 20px;
                background-color: #f8f9fa;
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
        self.my_account_tab = self.create_my_account_tab()
        self.users_tab = self.create_users_tab()
        self.add_user_tab = self.create_add_user_tab()
        self.activity_tab = self.create_activity_tab()
        self.permissions_tab = self.create_permissions_tab()
        
        # Add tabs (some tabs only for admin)
        self.tab_widget.addTab(self.my_account_tab, "")
        self.tab_widget.addTab(self.users_tab, "")
        
        if self.current_user.get('role') == 'admin':
            self.tab_widget.addTab(self.add_user_tab, "")
            self.tab_widget.addTab(self.activity_tab, "")
            self.tab_widget.addTab(self.permissions_tab, "")
        
        main_layout.addWidget(self.tab_widget)
        
        self.setLayout(main_layout)
    
    def create_my_account_tab(self):
        """Create 'My Account' tab for current user"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Header
        header_label = QLabel("")
        header_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #3498db;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header_label)
        
        # User info section
        info_group = QGroupBox("")
        info_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        info_layout = QGridLayout(info_group)
        info_layout.setSpacing(15)
        
        # User info labels
        self.username_label = QLabel("")
        self.full_name_label = QLabel("")
        self.email_label = QLabel("")
        self.phone_label = QLabel("")
        self.role_label = QLabel("")
        self.status_label = QLabel("")
        self.created_label = QLabel("")
        self.last_login_label = QLabel("")
        
        for label in [self.username_label, self.full_name_label, self.email_label, 
                     self.phone_label, self.role_label, self.status_label,
                     self.created_label, self.last_login_label]:
            label.setStyleSheet("font-size: 14px; color: #34495e; padding: 5px;")
        
        info_layout.addWidget(QLabel(""), 0, 0)
        info_layout.addWidget(self.username_label, 0, 1)
        info_layout.addWidget(QLabel(""), 1, 0)
        info_layout.addWidget(self.full_name_label, 1, 1)
        info_layout.addWidget(QLabel(""), 2, 0)
        info_layout.addWidget(self.email_label, 2, 1)
        info_layout.addWidget(QLabel(""), 3, 0)
        info_layout.addWidget(self.phone_label, 3, 1)
        info_layout.addWidget(QLabel(""), 0, 2)
        info_layout.addWidget(self.role_label, 0, 3)
        info_layout.addWidget(QLabel(""), 1, 2)
        info_layout.addWidget(self.status_label, 1, 3)
        info_layout.addWidget(QLabel(""), 2, 2)
        info_layout.addWidget(self.created_label, 2, 3)
        info_layout.addWidget(QLabel(""), 3, 2)
        info_layout.addWidget(self.last_login_label, 3, 3)
        
        layout.addWidget(info_group)
        
        # Change password section
        password_group = QGroupBox("")
        password_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #27ae60;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        password_layout = QGridLayout(password_group)
        password_layout.setSpacing(12)
        
        self.current_password = QLineEdit()
        self.current_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.current_password.setMinimumHeight(35)
        
        self.new_password = QLineEdit()
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password.setMinimumHeight(35)
        
        self.confirm_password = QLineEdit()
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setMinimumHeight(35)
        
        self.show_password_check = QCheckBox("")
        
        self.change_password_btn = QPushButton("")
        self.change_password_btn.setMinimumHeight(40)
        self.change_password_btn.setStyleSheet("""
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
        self.change_password_btn.clicked.connect(self.change_password)
        
        password_layout.addWidget(QLabel(""), 0, 0)
        password_layout.addWidget(self.current_password, 0, 1)
        password_layout.addWidget(QLabel(""), 1, 0)
        password_layout.addWidget(self.new_password, 1, 1)
        password_layout.addWidget(QLabel(""), 2, 0)
        password_layout.addWidget(self.confirm_password, 2, 1)
        password_layout.addWidget(self.show_password_check, 3, 0, 1, 2)
        password_layout.addWidget(self.change_password_btn, 4, 0, 1, 2)
        
        # Show password toggle
        self.show_password_check.toggled.connect(self.toggle_password_visibility)
        
        layout.addWidget(password_group)
        
        # Personal info update section
        personal_group = QGroupBox("")
        personal_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #f39c12;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        personal_layout = QGridLayout(personal_group)
        personal_layout.setSpacing(12)
        
        self.update_full_name = QLineEdit()
        self.update_full_name.setMinimumHeight(35)
        
        self.update_email = QLineEdit()
        self.update_email.setMinimumHeight(35)
        
        self.update_phone = QLineEdit()
        self.update_phone.setMinimumHeight(35)
        
        self.update_info_btn = QPushButton("")
        self.update_info_btn.setMinimumHeight(40)
        self.update_info_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        self.update_info_btn.clicked.connect(self.update_personal_info)
        
        personal_layout.addWidget(QLabel(""), 0, 0)
        personal_layout.addWidget(self.update_full_name, 0, 1)
        personal_layout.addWidget(QLabel(""), 1, 0)
        personal_layout.addWidget(self.update_email, 1, 1)
        personal_layout.addWidget(QLabel(""), 2, 0)
        personal_layout.addWidget(self.update_phone, 2, 1)
        personal_layout.addWidget(self.update_info_btn, 3, 0, 1, 2)
        
        layout.addWidget(personal_group)
        layout.addStretch()
        
        return tab
    
    def create_users_tab(self):
        """Create users management tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header with search
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        
        users_title = QLabel("")
        users_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50;")
        
        self.user_search = QLineEdit()
        self.user_search.setPlaceholderText("")
        self.user_search.setMinimumHeight(35)
        self.user_search.setMaximumWidth(300)
        self.user_search.textChanged.connect(self.filter_users)
        
        self.refresh_users_btn = QPushButton("🔄")
        self.refresh_users_btn.setToolTip("")
        self.refresh_users_btn.setFixedSize(40, 40)
        self.refresh_users_btn.setStyleSheet("""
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
        self.refresh_users_btn.clicked.connect(self.load_users)
        
        header_layout.addWidget(users_title)
        header_layout.addStretch()
        header_layout.addWidget(self.user_search)
        header_layout.addWidget(self.refresh_users_btn)
        
        layout.addWidget(header_widget)
        
        # Users table
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(8)
        self.users_table.setHorizontalHeaderLabels([
            "ID", "Username", "Full Name", "Role", "Status", "Last Login", "Created", "Actions"
        ])
        
        self.users_table.setColumnWidth(0, 60)
        self.users_table.setColumnWidth(1, 120)
        self.users_table.setColumnWidth(2, 150)
        self.users_table.setColumnWidth(3, 100)
        self.users_table.setColumnWidth(4, 80)
        self.users_table.setColumnWidth(5, 120)
        self.users_table.setColumnWidth(6, 100)
        self.users_table.setColumnWidth(7, 120)
        
        self.users_table.horizontalHeader().setStretchLastSection(True)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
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
        
        # Statistics
        stats_widget = QWidget()
        stats_layout = QHBoxLayout(stats_widget)
        stats_layout.setSpacing(20)
        
        self.total_users_label = self.create_stat_box("", "0", "#3498db")
        self.active_users_label = self.create_stat_box("", "0", "#27ae60")
        self.inactive_users_label = self.create_stat_box("", "0", "#e74c3c")
        self.admin_users_label = self.create_stat_box("", "0", "#f39c12")
        
        stats_layout.addWidget(self.total_users_label)
        stats_layout.addWidget(self.active_users_label)
        stats_layout.addWidget(self.inactive_users_label)
        stats_layout.addWidget(self.admin_users_label)
        stats_layout.addStretch()
        
        layout.addWidget(stats_widget)
        
        return tab
    
    def create_add_user_tab(self):
        """Create add new user tab (admin only)"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Header
        header_label = QLabel("")
        header_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #27ae60;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header_label)
        
        # User creation form
        form_group = QGroupBox("")
        form_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #9b59b6;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        form_layout = QGridLayout(form_group)
        form_layout.setSpacing(15)
        
        # Username
        self.new_username = QLineEdit()
        self.new_username.setPlaceholderText("")
        self.new_username.setMinimumHeight(40)
        
        # Password
        self.new_user_password = QLineEdit()
        self.new_user_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_user_password.setMinimumHeight(40)
        
        # Confirm Password
        self.new_user_confirm_password = QLineEdit()
        self.new_user_confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_user_confirm_password.setMinimumHeight(40)
        
        # Full Name
        self.new_user_full_name = QLineEdit()
        self.new_user_full_name.setPlaceholderText("")
        self.new_user_full_name.setMinimumHeight(40)
        
        # Email
        self.new_user_email = QLineEdit()
        self.new_user_email.setPlaceholderText("")
        self.new_user_email.setMinimumHeight(40)
        
        # Phone
        self.new_user_phone = QLineEdit()
        self.new_user_phone.setPlaceholderText("")
        self.new_user_phone.setMinimumHeight(40)
        
        # Role
        self.new_user_role = QComboBox()
        self.new_user_role.addItems(["admin", "manager", "cashier", "staff"])
        self.new_user_role.setMinimumHeight(40)
        
        # Status
        self.new_user_status = QComboBox()
        self.new_user_status.addItems(["active", "inactive"])
        self.new_user_status.setMinimumHeight(40)
        
        # Generate password button
        generate_pass_btn = QPushButton("🎲")
        generate_pass_btn.setToolTip("")
        generate_pass_btn.setFixedSize(40, 40)
        generate_pass_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        generate_pass_btn.clicked.connect(self.generate_password)
        
        # Show password checkbox
        self.new_user_show_pass = QCheckBox("")
        
        # Create user button
        create_user_btn = QPushButton("")
        create_user_btn.setMinimumHeight(50)
        create_user_btn.setStyleSheet("""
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
        create_user_btn.clicked.connect(self.create_new_user)
        
        # Add to form layout
        row = 0
        form_layout.addWidget(QLabel(""), row, 0)
        form_layout.addWidget(self.new_username, row, 1)
        
        row += 1
        form_layout.addWidget(QLabel(""), row, 0)
        form_layout.addWidget(self.new_user_password, row, 1)
        form_layout.addWidget(generate_pass_btn, row, 2)
        
        row += 1
        form_layout.addWidget(QLabel(""), row, 0)
        form_layout.addWidget(self.new_user_confirm_password, row, 1)
        
        row += 1
        form_layout.addWidget(self.new_user_show_pass, row, 1, 1, 2)
        
        row += 1
        form_layout.addWidget(QLabel(""), row, 0)
        form_layout.addWidget(self.new_user_full_name, row, 1, 1, 2)
        
        row += 1
        form_layout.addWidget(QLabel(""), row, 0)
        form_layout.addWidget(self.new_user_email, row, 1, 1, 2)
        
        row += 1
        form_layout.addWidget(QLabel(""), row, 0)
        form_layout.addWidget(self.new_user_phone, row, 1, 1, 2)
        
        row += 1
        form_layout.addWidget(QLabel(""), row, 0)
        form_layout.addWidget(self.new_user_role, row, 1, 1, 2)
        
        row += 1
        form_layout.addWidget(QLabel(""), row, 0)
        form_layout.addWidget(self.new_user_status, row, 1, 1, 2)
        
        row += 1
        form_layout.addWidget(create_user_btn, row, 0, 1, 3)
        
        # Show password toggle
        self.new_user_show_pass.toggled.connect(self.toggle_new_password_visibility)
        
        layout.addWidget(form_group)
        
        # Password strength indicator
        self.password_strength_label = QLabel("")
        self.password_strength_label.setStyleSheet("font-size: 12px; color: #7f8c8d;")
        self.password_strength_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.password_strength_label)
        
        # Connect password strength check
        self.new_user_password.textChanged.connect(self.check_password_strength)
        
        layout.addStretch()
        return tab
    
    def create_activity_tab(self):
        """Create activity logs tab (admin only)"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header with filters
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        
        activity_title = QLabel("")
        activity_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50;")
        
        # Date filter
        self.activity_date_from = QDateEdit()
        self.activity_date_from.setDate(QDate.currentDate().addMonths(-1))
        self.activity_date_from.setCalendarPopup(True)
        self.activity_date_from.setMaximumHeight(35)
        
        self.activity_date_to = QDateEdit()
        self.activity_date_to.setDate(QDate.currentDate())
        self.activity_date_to.setCalendarPopup(True)
        self.activity_date_to.setMaximumHeight(35)
        
        # User filter
        self.activity_user_filter = QComboBox()
        self.activity_user_filter.addItem("")
        self.activity_user_filter.setMaximumHeight(35)
        self.activity_user_filter.setMaximumWidth(150)
        
        # Action type filter
        self.activity_type_filter = QComboBox()
        self.activity_type_filter.addItem("")
        self.activity_type_filter.addItems(["login", "logout", "sale", "purchase", "settings", "user", "inventory"])
        self.activity_type_filter.setMaximumHeight(35)
        self.activity_type_filter.setMaximumWidth(150)
        
        # Filter button
        filter_btn = QPushButton("🔍")
        filter_btn.setToolTip("")
        filter_btn.setFixedSize(40, 40)
        filter_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        filter_btn.clicked.connect(self.filter_activities)
        
        # Export button
        export_btn = QPushButton("📤")
        export_btn.setToolTip("")
        export_btn.setFixedSize(40, 40)
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        export_btn.clicked.connect(self.export_activities)
        
        # Cleanup old logs button
        cleanup_btn = QPushButton("🗑️")
        cleanup_btn.setToolTip("")
        cleanup_btn.setFixedSize(40, 40)
        cleanup_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        cleanup_btn.clicked.connect(self.cleanup_old_logs)
        
        header_layout.addWidget(activity_title)
        header_layout.addStretch()
        header_layout.addWidget(QLabel(""))
        header_layout.addWidget(self.activity_date_from)
        header_layout.addWidget(QLabel(""))
        header_layout.addWidget(self.activity_date_to)
        header_layout.addWidget(QLabel(""))
        header_layout.addWidget(self.activity_user_filter)
        header_layout.addWidget(QLabel(""))
        header_layout.addWidget(self.activity_type_filter)
        header_layout.addWidget(filter_btn)
        header_layout.addWidget(export_btn)
        header_layout.addWidget(cleanup_btn)
        
        layout.addWidget(header_widget)
        
        # Activity table
        self.activity_table = QTableWidget()
        self.activity_table.setColumnCount(7)
        self.activity_table.setHorizontalHeaderLabels([
            "ID", "Timestamp", "Username", "Action Type", "Description", "IP Address", "Details"
        ])
        
        self.activity_table.setColumnWidth(0, 60)
        self.activity_table.setColumnWidth(1, 150)
        self.activity_table.setColumnWidth(2, 120)
        self.activity_table.setColumnWidth(3, 100)
        self.activity_table.setColumnWidth(4, 250)
        self.activity_table.setColumnWidth(5, 120)
        self.activity_table.setColumnWidth(6, 200)
        
        self.activity_table.horizontalHeader().setStretchLastSection(True)
        self.activity_table.setAlternatingRowColors(True)
        self.activity_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.activity_table.setStyleSheet("""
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
        
        layout.addWidget(self.activity_table, 1)
        
        # Activity statistics
        stats_widget = QWidget()
        stats_layout = QHBoxLayout(stats_widget)
        stats_layout.setSpacing(20)
        
        self.total_activities_label = self.create_stat_box("", "0", "#3498db")
        self.today_activities_label = self.create_stat_box("", "0", "#27ae60")
        self.login_activities_label = self.create_stat_box("", "0", "#f39c12")
        self.sale_activities_label = self.create_stat_box("", "0", "#9b59b6")
        
        stats_layout.addWidget(self.total_activities_label)
        stats_layout.addWidget(self.today_activities_label)
        stats_layout.addWidget(self.login_activities_label)
        stats_layout.addWidget(self.sale_activities_label)
        stats_layout.addStretch()
        
        layout.addWidget(stats_widget)
        
        return tab
    
    def create_permissions_tab(self):
        """Create permissions management tab (admin only)"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Header
        header_label = QLabel("")
        header_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #9b59b6;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header_label)
        
        # User selector
        selector_widget = QWidget()
        selector_layout = QHBoxLayout(selector_widget)
        
        selector_layout.addWidget(QLabel(""))
        
        self.permission_user_combo = QComboBox()
        self.permission_user_combo.setMinimumHeight(40)
        self.permission_user_combo.setMinimumWidth(200)
        self.permission_user_combo.currentIndexChanged.connect(self.load_user_permissions)
        selector_layout.addWidget(self.permission_user_combo)
        
        selector_layout.addStretch()
        
        layout.addWidget(selector_widget)
        
        # Permissions grid
        permissions_group = QGroupBox("")
        permissions_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #f39c12;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        permissions_layout = QGridLayout(permissions_group)
        permissions_layout.setSpacing(15)
        
        # Define all system modules/sections
        self.system_modules = {
            'dashboard': '',
            'inventory': '',
            'sales': '',
            'loans': '',
            'expenses': '',
            'reports': '',
            'suppliers': '',
            'safe': '',
            'settings': '',
            'accounts': '',
            'customers': '',
            'products': '',
            'purchases': '',
            'transactions': '',
            'backup': ''
        }
        
        # Create checkboxes for each module
        self.permission_checkboxes = {}
        row, col = 0, 0
        
        for module_id, module_name in self.system_modules.items():
            checkbox = QCheckBox("")
            checkbox.setObjectName(f"perm_{module_id}")
            checkbox.setStyleSheet("QCheckBox { font-size: 14px; padding: 8px; }")
            self.permission_checkboxes[module_id] = checkbox
            
            permissions_layout.addWidget(checkbox, row, col)
            col += 1
            if col > 2:  # 3 columns
                col = 0
                row += 1
        
        layout.addWidget(permissions_group)
        
        # Action buttons
        button_widget = QWidget()
        button_layout = QHBoxLayout(button_widget)
        
        self.select_all_btn = QPushButton("")
        self.select_all_btn.setMinimumHeight(40)
        self.select_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.select_all_btn.clicked.connect(self.select_all_permissions)
        
        self.deselect_all_btn = QPushButton("")
        self.deselect_all_btn.setMinimumHeight(40)
        self.deselect_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.deselect_all_btn.clicked.connect(self.deselect_all_permissions)
        
        self.save_permissions_btn = QPushButton("")
        self.save_permissions_btn.setMinimumHeight(50)
        self.save_permissions_btn.setStyleSheet("""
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
        self.save_permissions_btn.clicked.connect(self.save_permissions)
        
        button_layout.addWidget(self.select_all_btn)
        button_layout.addWidget(self.deselect_all_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.save_permissions_btn)
        
        layout.addWidget(button_widget)
        layout.addStretch()
        
        return tab
    
    def create_stat_box(self, title, value, color):
        """Create a statistics box widget"""
        widget = QWidget()
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 15px;
            }}
        """)
        
        layout = QVBoxLayout(widget)
        layout.setSpacing(5)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 12px; color: #7f8c8d;")
        title_label.setObjectName("stat_title")
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {color};")
        value_label.setObjectName("stat_value")
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        return widget
    
    # ==================== LOADING METHODS ====================
    
    def load_translations(self):
        """Load translations for current language"""
        try:
            self.translations = self.db.get_translations(self.current_language)
            self.update_ui_texts()
        except Exception as e:
            print(f"Error loading translations: {e}")
            # Default English translations
            self.translations = self.get_default_translations()
    
    def get_default_translations(self):
        """Get default English translations"""
        return {
            # Tab titles
            'my_account': 'My Account',
            'users': 'Users',
            'add_user': 'Add User',
            'activity_logs': 'Activity Logs',
            'permissions': 'Permissions',
            
            # My Account tab
            'my_account_info': 'My Account Information',
            'change_password': 'Change Password',
            'update_info': 'Update Personal Information',
            'current_password': 'Current Password',
            'new_password': 'New Password',
            'confirm_password': 'Confirm Password',
            'show_password': 'Show Password',
            'update': 'Update',
            'full_name': 'Full Name',
            'email': 'Email',
            'phone': 'Phone',
            'role': 'Role',
            'status': 'Status',
            'created': 'Created',
            'last_login': 'Last Login',
            'username': 'Username',
            'active': 'Active',
            'inactive': 'Inactive',
            
            # Users tab
            'users_management': 'Users Management',
            'search_users': 'Search users...',
            'refresh': 'Refresh',
            'total_users': 'Total Users',
            'active_users': 'Active Users',
            'inactive_users': 'Inactive Users',
            'admin_users': 'Admin Users',
            'actions': 'Actions',
            
            # Add User tab
            'create_new_user': 'Create New User',
            'generate_password': 'Generate Password',
            'create_user': 'Create User',
            'password_strength': 'Password Strength',
            'weak': 'Weak',
            'medium': 'Medium',
            'strong': 'Strong',
            'very_strong': 'Very Strong',
            
            # Activity tab
            'activity_logs_management': 'Activity Logs Management',
            'filter_by_date': 'Filter by date',
            'all_users': 'All Users',
            'all_actions': 'All Actions',
            'filter': 'Filter',
            'export_logs': 'Export Logs',
            'cleanup_old_logs': 'Cleanup Old Logs (30+ days)',
            'total_activities': 'Total Activities',
            'today_activities': "Today's Activities",
            'login_activities': 'Login Activities',
            'sale_activities': 'Sale Activities',
            
            # Permissions tab
            'permissions_management': 'Permissions Management',
            'select_user': 'Select User',
            'select_all': 'Select All',
            'deselect_all': 'Deselect All',
            'save_permissions': 'Save Permissions',
            
            # System modules
            'dashboard': 'Dashboard',
            'inventory': 'Inventory',
            'sales': 'Sales',
            'loans': 'Loans',
            'expenses': 'Expenses',
            'reports': 'Reports',
            'suppliers': 'Suppliers',
            'safe': 'Safe',
            'settings': 'Settings',
            'accounts': 'Accounts',
            'customers': 'Customers',
            'products': 'Products',
            'purchases': 'Purchases',
            'transactions': 'Transactions',
            'backup': 'Backup',
            
            # Actions
            'edit': 'Edit',
            'delete': 'Delete',
            'activate': 'Activate',
            'deactivate': 'Deactivate',
            'reset_password': 'Reset Password',
            'view_details': 'View Details',
            
            # Messages
            'success': 'Success',
            'error': 'Error',
            'warning': 'Warning',
            'info': 'Information',
            'confirm': 'Confirm',
            'cancel': 'Cancel',
            
            # Validation messages
            'password_mismatch': 'Passwords do not match',
            'password_weak': 'Password is too weak',
            'username_exists': 'Username already exists',
            'invalid_email': 'Invalid email address',
            'field_required': 'This field is required',
            'permission_denied': 'Permission denied',
            
            # Success messages
            'password_changed': 'Password changed successfully',
            'info_updated': 'Information updated successfully',
            'user_created': 'User created successfully',
            'user_updated': 'User updated successfully',
            'user_deleted': 'User deleted successfully',
            'permissions_saved': 'Permissions saved successfully',
            'logs_exported': 'Logs exported successfully',
            'logs_cleaned': 'Old logs cleaned successfully'
        }
    
    def update_ui_texts(self):
        """Update all UI texts with translations"""
        # Tab titles
        self.tab_widget.setTabText(0, f"👤 {self.translations.get('my_account', 'My Account')}")
        self.tab_widget.setTabText(1, f"👥 {self.translations.get('users', 'Users')}")
        
        if self.current_user.get('role') == 'admin':
            self.tab_widget.setTabText(2, f"➕ {self.translations.get('add_user', 'Add User')}")
            self.tab_widget.setTabText(3, f"📝 {self.translations.get('activity_logs', 'Activity Logs')}")
            self.tab_widget.setTabText(4, f"🔐 {self.translations.get('permissions', 'Permissions')}")
        
        # Title
        self.title_label.setText(f"👥 {self.translations.get('accounts', 'Accounts Management')}")
        
        # Update My Account tab
        self.update_my_account_tab_texts()
        self.update_users_tab_texts()
        self.update_add_user_tab_texts()
        self.update_activity_tab_texts()
        self.update_permissions_tab_texts()
    
    def update_my_account_tab_texts(self):
        """Update My Account tab texts"""
        # Header
        header_label = self.my_account_tab.findChild(QLabel, "")
        if header_label:
            header_label.setText(self.translations.get('my_account_info', 'My Account Information'))
        
        # Info group
        info_group = self.my_account_tab.findChild(QGroupBox, "")
        if info_group:
            info_group.setTitle(self.translations.get('my_account_info', 'My Account Information'))
        
        # Update labels in info group
        labels = self.my_account_tab.findChildren(QLabel)
        for label in labels:
            text = label.text()
            if text == "Username:":
                label.setText(f"{self.translations.get('username', 'Username')}:")
            elif text == "Full Name:":
                label.setText(f"{self.translations.get('full_name', 'Full Name')}:")
            elif text == "Email:":
                label.setText(f"{self.translations.get('email', 'Email')}:")
            elif text == "Phone:":
                label.setText(f"{self.translations.get('phone', 'Phone')}:")
            elif text == "Role:":
                label.setText(f"{self.translations.get('role', 'Role')}:")
            elif text == "Status:":
                label.setText(f"{self.translations.get('status', 'Status')}:")
            elif text == "Created:":
                label.setText(f"{self.translations.get('created', 'Created')}:")
            elif text == "Last Login:":
                label.setText(f"{self.translations.get('last_login', 'Last Login')}:")
        
        # Password group
        password_group = self.my_account_tab.findChild(QGroupBox, "")
        if password_group:
            password_group.setTitle(self.translations.get('change_password', 'Change Password'))
        
        # Update password fields
        password_labels = self.my_account_tab.findChildren(QLabel)
        for label in password_labels:
            text = label.text()
            if text == "Current Password:":
                label.setText(f"{self.translations.get('current_password', 'Current Password')}:")
            elif text == "New Password:":
                label.setText(f"{self.translations.get('new_password', 'New Password')}:")
            elif text == "Confirm Password:":
                label.setText(f"{self.translations.get('confirm_password', 'Confirm Password')}:")
        
        self.show_password_check.setText(self.translations.get('show_password', 'Show Password'))
        self.change_password_btn.setText(self.translations.get('change_password', 'Change Password'))
        
        # Personal info group
        personal_group = self.my_account_tab.findChild(QGroupBox, "")
        if personal_group:
            personal_group.setTitle(self.translations.get('update_info', 'Update Personal Information'))
        
        # Update personal info fields
        personal_labels = self.my_account_tab.findChildren(QLabel)
        for label in personal_labels:
            text = label.text()
            if text == "Full Name:":
                label.setText(f"{self.translations.get('full_name', 'Full Name')}:")
            elif text == "Email:":
                label.setText(f"{self.translations.get('email', 'Email')}:")
            elif text == "Phone:":
                label.setText(f"{self.translations.get('phone', 'Phone')}:")
        
        self.update_info_btn.setText(self.translations.get('update', 'Update'))
    
    def update_users_tab_texts(self):
        """Update Users tab texts"""
        # Title
        title_label = self.users_tab.findChild(QLabel, "")
        if title_label:
            title_label.setText(self.translations.get('users_management', 'Users Management'))
        
        # Search field
        self.user_search.setPlaceholderText(self.translations.get('search_users', 'Search users...'))
        
        # Refresh button tooltip
        self.refresh_users_btn.setToolTip(self.translations.get('refresh', 'Refresh'))
        
        # Table headers
        headers = [
            "ID",
            self.translations.get('username', 'Username'),
            self.translations.get('full_name', 'Full Name'),
            self.translations.get('role', 'Role'),
            self.translations.get('status', 'Status'),
            self.translations.get('last_login', 'Last Login'),
            self.translations.get('created', 'Created'),
            self.translations.get('actions', 'Actions')
        ]
        self.users_table.setHorizontalHeaderLabels(headers)
        
        # Statistics boxes
        stats_boxes = [
            (self.total_users_label, 'total_users'),
            (self.active_users_label, 'active_users'),
            (self.inactive_users_label, 'inactive_users'),
            (self.admin_users_label, 'admin_users')
        ]
        
        for widget, key in stats_boxes:
            title_label = widget.findChild(QLabel, "stat_title")
            if title_label:
                title_label.setText(self.translations.get(key, key.replace('_', ' ').title()))
    
    def update_add_user_tab_texts(self):
        """Update Add User tab texts"""
        if not hasattr(self, 'new_username'):
            return
        
        # Header
        header_label = self.add_user_tab.findChild(QLabel, "")
        if header_label:
            header_label.setText(self.translations.get('create_new_user', 'Create New User'))
        
        # Form group
        form_group = self.add_user_tab.findChild(QGroupBox, "")
        if form_group:
            form_group.setTitle(self.translations.get('create_new_user', 'Create New User'))
        
        # Update all labels and placeholders
        labels = self.add_user_tab.findChildren(QLabel)
        for label in labels:
            text = label.text()
            if text == "Username:":
                label.setText(f"{self.translations.get('username', 'Username')}:")
            elif text == "Password:":
                label.setText(f"{self.translations.get('new_password', 'New Password')}:")
            elif text == "Confirm Password:":
                label.setText(f"{self.translations.get('confirm_password', 'Confirm Password')}:")
            elif text == "Full Name:":
                label.setText(f"{self.translations.get('full_name', 'Full Name')}:")
            elif text == "Email:":
                label.setText(f"{self.translations.get('email', 'Email')}:")
            elif text == "Phone:":
                label.setText(f"{self.translations.get('phone', 'Phone')}:")
            elif text == "Role:":
                label.setText(f"{self.translations.get('role', 'Role')}:")
            elif text == "Status:":
                label.setText(f"{self.translations.get('status', 'Status')}:")
        
        # Update placeholders
        self.new_username.setPlaceholderText(self.translations.get('username', 'Username'))
        self.new_user_full_name.setPlaceholderText(self.translations.get('full_name', 'Full Name'))
        self.new_user_email.setPlaceholderText(self.translations.get('email', 'Email'))
        self.new_user_phone.setPlaceholderText(self.translations.get('phone', 'Phone'))
        
        # Update buttons and checkboxes
        generate_pass_btn = self.add_user_tab.findChild(QPushButton, "")
        if generate_pass_btn:
            generate_pass_btn.setToolTip(self.translations.get('generate_password', 'Generate Password'))
        
        self.new_user_show_pass.setText(self.translations.get('show_password', 'Show Password'))
        self.create_user_btn.setText(self.translations.get('create_user', 'Create User'))
    
    def update_activity_tab_texts(self):
        """Update Activity tab texts"""
        if not hasattr(self, 'activity_table'):
            return
        
        # Title
        title_label = self.activity_tab.findChild(QLabel, "")
        if title_label:
            title_label.setText(self.translations.get('activity_logs_management', 'Activity Logs Management'))
        
        # Update labels
        labels = self.activity_tab.findChildren(QLabel)
        for label in labels:
            text = label.text()
            if text == "From:":
                label.setText(f"{self.translations.get('from', 'From')}:")
            elif text == "To:":
                label.setText(f"{self.translations.get('to', 'To')}:")
            elif text == "User:":
                label.setText(f"{self.translations.get('username', 'Username')}:")
            elif text == "Action:":
                label.setText(f"{self.translations.get('actions', 'Actions')}:")
        
        # Update combo boxes
        self.activity_user_filter.setItemText(0, self.translations.get('all_users', 'All Users'))
        self.activity_type_filter.setItemText(0, self.translations.get('all_actions', 'All Actions'))
        
        # Update button tooltips
        buttons = self.activity_tab.findChildren(QPushButton)
        for button in buttons:
            tooltip = button.toolTip()
            if tooltip == "Filter":
                button.setToolTip(self.translations.get('filter', 'Filter'))
            elif tooltip == "Export Logs":
                button.setToolTip(self.translations.get('export_logs', 'Export Logs'))
            elif tooltip == "Cleanup Old Logs":
                button.setToolTip(self.translations.get('cleanup_old_logs', 'Cleanup Old Logs (30+ days)'))
        
        # Table headers
        headers = [
            "ID",
            self.translations.get('timestamp', 'Timestamp'),
            self.translations.get('username', 'Username'),
            self.translations.get('action_type', 'Action Type'),
            self.translations.get('description', 'Description'),
            "IP Address",
            self.translations.get('details', 'Details')
        ]
        self.activity_table.setHorizontalHeaderLabels(headers)
        
        # Statistics boxes
        stats_boxes = [
            (self.total_activities_label, 'total_activities'),
            (self.today_activities_label, 'today_activities'),
            (self.login_activities_label, 'login_activities'),
            (self.sale_activities_label, 'sale_activities')
        ]
        
        for widget, key in stats_boxes:
            title_label = widget.findChild(QLabel, "stat_title")
            if title_label:
                title_label.setText(self.translations.get(key, key.replace('_', ' ').title()))
    
    def update_permissions_tab_texts(self):
        """Update Permissions tab texts"""
        if not hasattr(self, 'permission_user_combo'):
            return
        
        # Header
        header_label = self.permissions_tab.findChild(QLabel, "")
        if header_label:
            header_label.setText(self.translations.get('permissions_management', 'Permissions Management'))
        
        # User selector label
        labels = self.permissions_tab.findChildren(QLabel)
        for label in labels:
            if label.text() == "Select User:":
                label.setText(f"{self.translations.get('select_user', 'Select User')}:")
        
        # Permissions group
        permissions_group = self.permissions_tab.findChild(QGroupBox, "")
        if permissions_group:
            permissions_group.setTitle(self.translations.get('permissions', 'Permissions'))
        
        # Update module names in checkboxes
        for module_id, checkbox in self.permission_checkboxes.items():
            translated_name = self.translations.get(module_id, module_id.title())
            checkbox.setText(translated_name)
        
        # Update buttons
        self.select_all_btn.setText(self.translations.get('select_all', 'Select All'))
        self.deselect_all_btn.setText(self.translations.get('deselect_all', 'Deselect All'))
        self.save_permissions_btn.setText(self.translations.get('save_permissions', 'Save Permissions'))
    
    def load_current_user_info(self):
        """Load current user information"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT username, full_name, email, phone, role, is_active, 
                       created_at, last_login
                FROM users 
                WHERE user_id = ?
            """, (self.current_user.get('user_id'),))
            
            user = cursor.fetchone()
            
            if user:
                # Update labels with translations
                self.username_label.setText(f"{self.translations.get('username', 'Username')}: {user['username']}")
                self.full_name_label.setText(f"{self.translations.get('full_name', 'Full Name')}: {user['full_name']}")
                self.email_label.setText(f"{self.translations.get('email', 'Email')}: {user.get('email', 'N/A')}")
                self.phone_label.setText(f"{self.translations.get('phone', 'Phone')}: {user.get('phone', 'N/A')}")
                self.role_label.setText(f"{self.translations.get('role', 'Role')}: {user['role'].title()}")
                
                status_text = self.translations.get('active', 'Active') if user['is_active'] else self.translations.get('inactive', 'Inactive')
                self.status_label.setText(f"{self.translations.get('status', 'Status')}: {status_text}")
                
                self.created_label.setText(f"{self.translations.get('created', 'Created')}: {user['created_at'][:10]}")
                self.last_login_label.setText(f"{self.translations.get('last_login', 'Last Login')}: {user.get('last_login', 'Never')}")
                
                # Fill update fields
                self.update_full_name.setText(user['full_name'])
                self.update_email.setText(user.get('email', ''))
                self.update_phone.setText(user.get('phone', ''))
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading current user info: {e}")
    
    def load_users(self):
        """Load all users into table"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT user_id, username, full_name, role, is_active, 
                       created_at, last_login, email, phone
                FROM users 
                ORDER BY user_id
            """)
            
            users = [dict(row) for row in cursor.fetchall()]
            
            self.users_table.setRowCount(len(users))
            
            for row, user in enumerate(users):
                self.users_table.setItem(row, 0, QTableWidgetItem(str(user['user_id'])))
                self.users_table.setItem(row, 1, QTableWidgetItem(user['username']))
                self.users_table.setItem(row, 2, QTableWidgetItem(user['full_name']))
                self.users_table.setItem(row, 3, QTableWidgetItem(user['role'].title()))
                
                status = self.translations.get('active', 'Active') if user['is_active'] else self.translations.get('inactive', 'Inactive')
                status_item = QTableWidgetItem(status)
                if not user['is_active']:
                    status_item.setForeground(QColor("#e74c3c"))
                else:
                    status_item.setForeground(QColor("#27ae60"))
                self.users_table.setItem(row, 4, status_item)
                
                last_login = user.get('last_login', 'Never')
                self.users_table.setItem(row, 5, QTableWidgetItem(last_login))
                
                self.users_table.setItem(row, 6, QTableWidgetItem(user['created_at'][:10]))
                
                # Actions
                actions_widget = self.create_user_actions(user['user_id'], user['username'], user['is_active'])
                self.users_table.setCellWidget(row, 7, actions_widget)
            
            # Update statistics
            total_users = len(users)
            active_users = sum(1 for user in users if user['is_active'])
            admin_users = sum(1 for user in users if user['role'] == 'admin')
            
            self.update_stat_box(self.total_users_label, str(total_users))
            self.update_stat_box(self.active_users_label, str(active_users))
            self.update_stat_box(self.inactive_users_label, str(total_users - active_users))
            self.update_stat_box(self.admin_users_label, str(admin_users))
            
            # Load users into permission combo
            if hasattr(self, 'permission_user_combo'):
                self.permission_user_combo.clear()
                for user in users:
                    if user['user_id'] != self.current_user.get('user_id'):  # Don't include current user
                        self.permission_user_combo.addItem(f"{user['username']} ({user['role']})", user['user_id'])
            
            # Load users into activity filter
            if hasattr(self, 'activity_user_filter'):
                self.activity_user_filter.clear()
                self.activity_user_filter.addItem(self.translations.get('all_users', 'All Users'))
                for user in users:
                    self.activity_user_filter.addItem(user['username'], user['user_id'])
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading users: {e}")
    
    def create_user_actions(self, user_id, username, is_active):
        """Create actions widget for user row"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Only admin or user themselves can edit
        if self.current_user.get('role') == 'admin' or user_id == self.current_user.get('user_id'):
            edit_btn = QPushButton("✏️")
            edit_btn.setFixedSize(30, 30)
            edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            edit_btn.setToolTip(self.translations.get('edit', 'Edit'))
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
            layout.addWidget(edit_btn)
        
        # Only admin can delete/activate/deactivate
        if self.current_user.get('role') == 'admin':
            if user_id != 1 and username != 'admin':  # Can't delete main admin
                # Activate/Deactivate button
                if is_active:
                    status_btn = QPushButton("⏸️")
                    status_btn.setToolTip(self.translations.get('deactivate', 'Deactivate'))
                    status_btn.setStyleSheet("""
                        QPushButton {
                            background-color: #f39c12;
                            color: white;
                            border: none;
                            border-radius: 3px;
                        }
                        QPushButton:hover {
                            background-color: #e67e22;
                        }
                    """)
                else:
                    status_btn = QPushButton("▶️")
                    status_btn.setToolTip(self.translations.get('activate', 'Activate'))
                    status_btn.setStyleSheet("""
                        QPushButton {
                            background-color: #27ae60;
                            color: white;
                            border: none;
                            border-radius: 3px;
                        }
                        QPushButton:hover {
                            background-color: #219653;
                        }
                    """)
                
                status_btn.setFixedSize(30, 30)
                status_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                status_btn.clicked.connect(lambda: self.toggle_user_status(user_id, is_active))
                layout.addWidget(status_btn)
                
                # Delete button
                delete_btn = QPushButton("🗑️")
                delete_btn.setFixedSize(30, 30)
                delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                delete_btn.setToolTip(self.translations.get('delete', 'Delete'))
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
                layout.addWidget(delete_btn)
            
            # Reset password button
            reset_pass_btn = QPushButton("🔑")
            reset_pass_btn.setFixedSize(30, 30)
            reset_pass_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            reset_pass_btn.setToolTip(self.translations.get('reset_password', 'Reset Password'))
            reset_pass_btn.setStyleSheet("""
                QPushButton {
                    background-color: #9b59b6;
                    color: white;
                    border: none;
                    border-radius: 3px;
                }
                QPushButton:hover {
                    background-color: #8e44ad;
                }
            """)
            reset_pass_btn.clicked.connect(lambda: self.reset_user_password(user_id))
            layout.addWidget(reset_pass_btn)
        
        layout.addStretch()
        return widget
    
    def update_stat_box(self, widget, value):
        """Update value in stat box widget"""
        value_label = widget.findChild(QLabel, "stat_value")
        if value_label:
            value_label.setText(value)
    
    def load_user_permissions(self, user_id=None):
        """Load permissions for selected user"""
        if not user_id:
            if hasattr(self, 'permission_user_combo'):
                user_id = self.permission_user_combo.currentData()
                if not user_id:
                    return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Get user permissions
            cursor.execute("SELECT permissions FROM users WHERE user_id = ?", (user_id,))
            result = cursor.fetchone()
            
            if result and result['permissions']:
                permissions = json.loads(result['permissions'])
            else:
                # Default permissions based on role
                cursor.execute("SELECT role FROM users WHERE user_id = ?", (user_id,))
                user_role = cursor.fetchone()['role']
                
                if user_role == 'admin':
                    permissions = {module: True for module in self.system_modules.keys()}
                else:
                    permissions = {module: False for module in self.system_modules.keys()}
                    # Basic permissions for non-admin users
                    basic_permissions = ['dashboard', 'sales', 'inventory']
                    for perm in basic_permissions:
                        if perm in permissions:
                            permissions[perm] = True
            
            # Update checkboxes
            for module_id, checkbox in self.permission_checkboxes.items():
                checkbox.setChecked(permissions.get(module_id, False))
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading permissions: {e}")
    
    def load_activity_logs(self):
        """Load activity logs"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Create activity_logs table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS activity_logs (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    username VARCHAR(100),
                    action_type VARCHAR(50),
                    description TEXT,
                    ip_address VARCHAR(50),
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Auto-clean logs older than 30 days
            cursor.execute("""
                DELETE FROM activity_logs 
                WHERE timestamp < DATE('now', '-30 days')
            """)
            
            # Load logs
            cursor.execute("""
                SELECT al.*, u.full_name
                FROM activity_logs al
                LEFT JOIN users u ON al.user_id = u.user_id
                ORDER BY al.timestamp DESC
                LIMIT 500
            """)
            
            logs = [dict(row) for row in cursor.fetchall()]
            
            self.activity_table.setRowCount(len(logs))
            
            for row, log in enumerate(logs):
                self.activity_table.setItem(row, 0, QTableWidgetItem(str(log['log_id'])))
                self.activity_table.setItem(row, 1, QTableWidgetItem(log['timestamp']))
                self.activity_table.setItem(row, 2, QTableWidgetItem(log['username']))
                self.activity_table.setItem(row, 3, QTableWidgetItem(log['action_type']))
                self.activity_table.setItem(row, 4, QTableWidgetItem(log['description']))
                self.activity_table.setItem(row, 5, QTableWidgetItem(log.get('ip_address', 'N/A')))
                
                details = log.get('details', '')
                if details:
                    try:
                        details_dict = json.loads(details)
                        details_text = json.dumps(details_dict, indent=2)
                    except:
                        details_text = details
                else:
                    details_text = ''
                
                self.activity_table.setItem(row, 6, QTableWidgetItem(details_text[:100] + '...' if len(details_text) > 100 else details_text))
            
            # Update statistics
            cursor.execute("SELECT COUNT(*) as total FROM activity_logs")
            total_logs = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as today FROM activity_logs WHERE DATE(timestamp) = DATE('now')")
            today_logs = cursor.fetchone()['today']
            
            cursor.execute("SELECT COUNT(*) as logins FROM activity_logs WHERE action_type = 'login'")
            login_logs = cursor.fetchone()['logins']
            
            cursor.execute("SELECT COUNT(*) as sales FROM activity_logs WHERE action_type = 'sale'")
            sale_logs = cursor.fetchone()['sales']
            
            self.update_stat_box(self.total_activities_label, str(total_logs))
            self.update_stat_box(self.today_activities_label, str(today_logs))
            self.update_stat_box(self.login_activities_label, str(login_logs))
            self.update_stat_box(self.sale_activities_label, str(sale_logs))
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading activity logs: {e}")
    
    # ==================== ACTION METHODS ====================
    
    def log_activity(self, action_type, description, details=None):
        """Log user activity"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            activity_data = {
                'user_id': self.current_user.get('user_id'),
                'username': self.current_user.get('username'),
                'action_type': action_type,
                'description': description,
                'ip_address': '127.0.0.1',  # In real app, get from request
                'details': json.dumps(details) if details else None
            }
            
            columns = ', '.join(activity_data.keys())
            placeholders = ', '.join(['?' for _ in activity_data])
            
            cursor.execute(
                f"INSERT INTO activity_logs ({columns}) VALUES ({placeholders})",
                tuple(activity_data.values())
            )
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error logging activity: {e}")
    
    def change_password(self):
        """Change current user password"""
        current_pass = self.current_password.text()
        new_pass = self.new_password.text()
        confirm_pass = self.confirm_password.text()
        
        if not current_pass or not new_pass or not confirm_pass:
            QMessageBox.warning(self, self.translations.get('warning', 'Warning'),
                              self.translations.get('field_required', 'Please fill all password fields'))
            return
        
        if new_pass != confirm_pass:
            QMessageBox.warning(self, self.translations.get('error', 'Error'),
                              self.translations.get('password_mismatch', 'Passwords do not match'))
            return
        
        if len(new_pass) < 6:
            QMessageBox.warning(self, self.translations.get('error', 'Error'),
                              self.translations.get('password_weak', 'Password must be at least 6 characters'))
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Verify current password
            cursor.execute("SELECT password_hash FROM users WHERE user_id = ?",
                         (self.current_user.get('user_id'),))
            result = cursor.fetchone()
            
            if not result:
                QMessageBox.critical(self, self.translations.get('error', 'Error'),
                                   "User not found")
                return
            
            current_hash = result['password_hash']
            input_hash = hashlib.sha256(current_pass.encode()).hexdigest()
            
            if current_hash != input_hash:
                QMessageBox.warning(self, self.translations.get('error', 'Error'),
                                  "Current password is incorrect")
                return
            
            # Update password
            new_hash = hashlib.sha256(new_pass.encode()).hexdigest()
            cursor.execute("UPDATE users SET password_hash = ? WHERE user_id = ?",
                         (new_hash, self.current_user.get('user_id')))
            
            conn.commit()
            conn.close()
            
            # Clear fields
            self.current_password.clear()
            self.new_password.clear()
            self.confirm_password.clear()
            
            # Log activity
            self.log_activity('password_change', 'Changed password')
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  self.translations.get('password_changed', 'Password changed successfully'))
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to change password: {str(e)}")
    
    def update_personal_info(self):
        """Update current user personal information"""
        full_name = self.update_full_name.text().strip()
        email = self.update_email.text().strip()
        phone = self.update_phone.text().strip()
        
        if not full_name:
            QMessageBox.warning(self, self.translations.get('warning', 'Warning'),
                              "Full name is required")
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE users 
                SET full_name = ?, email = ?, phone = ?
                WHERE user_id = ?
            """, (full_name, email or None, phone or None, self.current_user.get('user_id')))
            
            conn.commit()
            conn.close()
            
            # Update current user data
            self.current_user['full_name'] = full_name
            self.current_user['email'] = email
            self.current_user['phone'] = phone
            
            # Update display
            self.load_current_user_info()
            
            # Log activity
            self.log_activity('profile_update', 'Updated profile information', 
                           {'full_name': full_name, 'email': email, 'phone': phone})
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  self.translations.get('info_updated', 'Information updated successfully'))
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to update information: {str(e)}")
    
    def create_new_user(self):
        """Create new user (admin only)"""
        if self.current_user.get('role') != 'admin':
            QMessageBox.warning(self, self.translations.get('permission_denied', 'Permission Denied'),
                              "Only administrators can create new users")
            return
        
        username = self.new_username.text().strip()
        password = self.new_user_password.text()
        confirm_password = self.new_user_confirm_password.text()
        full_name = self.new_user_full_name.text().strip()
        email = self.new_user_email.text().strip()
        phone = self.new_user_phone.text().strip()
        role = self.new_user_role.currentText()
        status = self.new_user_status.currentText()
        
        # Validation
        if not username or not password or not full_name:
            QMessageBox.warning(self, self.translations.get('warning', 'Warning'),
                              "Username, password, and full name are required")
            return
        
        if password != confirm_password:
            QMessageBox.warning(self, self.translations.get('error', 'Error'),
                              self.translations.get('password_mismatch', 'Passwords do not match'))
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, self.translations.get('error', 'Error'),
                              self.translations.get('password_weak', 'Password must be at least 6 characters'))
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Check if username exists
            cursor.execute("SELECT COUNT(*) as count FROM users WHERE username = ?", (username,))
            if cursor.fetchone()['count'] > 0:
                QMessageBox.warning(self, self.translations.get('error', 'Error'),
                                  self.translations.get('username_exists', 'Username already exists'))
                return
            
            # Hash password
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            # Create user
            user_data = {
                'username': username,
                'password_hash': password_hash,
                'full_name': full_name,
                'email': email or None,
                'phone': phone or None,
                'role': role,
                'is_active': 1 if status == 'active' else 0,
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            columns = ', '.join(user_data.keys())
            placeholders = ', '.join(['?' for _ in user_data])
            
            cursor.execute(
                f"INSERT INTO users ({columns}) VALUES ({placeholders})",
                tuple(user_data.values())
            )
            
            # Set default permissions
            user_id = cursor.lastrowid
            if role == 'admin':
                permissions = {module: True for module in self.system_modules.keys()}
            else:
                permissions = {module: False for module in self.system_modules.keys()}
                # Basic permissions
                basic_permissions = ['dashboard', 'sales']
                for perm in basic_permissions:
                    if perm in permissions:
                        permissions[perm] = True
            
            cursor.execute("UPDATE users SET permissions = ? WHERE user_id = ?",
                         (json.dumps(permissions), user_id))
            
            conn.commit()
            conn.close()
            
            # Clear form
            self.new_username.clear()
            self.new_user_password.clear()
            self.new_user_confirm_password.clear()
            self.new_user_full_name.clear()
            self.new_user_email.clear()
            self.new_user_phone.clear()
            
            # Reload users
            self.load_users()
            
            # Log activity
            self.log_activity('user_creation', f'Created new user: {username}',
                           {'username': username, 'role': role, 'status': status})
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  self.translations.get('user_created', 'User created successfully'))
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to create user: {str(e)}")
    
    def edit_user(self, user_id):
        """Edit user information"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            user = cursor.fetchone()
            
            if not user:
                QMessageBox.warning(self, self.translations.get('error', 'Error'), "User not found")
                return
            
            # Check permissions
            if self.current_user.get('role') != 'admin' and user_id != self.current_user.get('user_id'):
                QMessageBox.warning(self, self.translations.get('permission_denied', 'Permission Denied'),
                                  "You can only edit your own account")
                return
            
            dialog = QDialog(self)
            dialog.setWindowTitle(self.translations.get('edit', 'Edit User'))
            dialog.setFixedSize(500, 400)
            
            layout = QVBoxLayout(dialog)
            layout.setSpacing(15)
            
            title = QLabel(f"{self.translations.get('edit', 'Edit')}: {user['username']}")
            title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(title)
            
            form_layout = QFormLayout()
            form_layout.setSpacing(12)
            
            username_label = QLabel(user['username'])
            username_label.setStyleSheet("font-weight: bold; color: #2c3e50; padding: 8px;")
            
            full_name_input = QLineEdit(user['full_name'])
            full_name_input.setMinimumHeight(35)
            
            email_input = QLineEdit(user.get('email', ''))
            email_input.setMinimumHeight(35)
            
            phone_input = QLineEdit(user.get('phone', ''))
            phone_input.setMinimumHeight(35)
            
            # Only admin can change role and status
            if self.current_user.get('role') == 'admin' and user_id != self.current_user.get('user_id'):
                role_combo = QComboBox()
                role_combo.addItems(["admin", "manager", "cashier", "staff"])
                role_combo.setCurrentText(user['role'])
                role_combo.setMinimumHeight(35)
                
                status_combo = QComboBox()
                status_combo.addItems(["active", "inactive"])
                status_combo.setCurrentText('active' if user['is_active'] else 'inactive')
                status_combo.setMinimumHeight(35)
                
                form_layout.addRow(f"{self.translations.get('username', 'Username')}:", username_label)
                form_layout.addRow(f"{self.translations.get('full_name', 'Full Name')}:", full_name_input)
                form_layout.addRow(f"{self.translations.get('email', 'Email')}:", email_input)
                form_layout.addRow(f"{self.translations.get('phone', 'Phone')}:", phone_input)
                form_layout.addRow(f"{self.translations.get('role', 'Role')}:", role_combo)
                form_layout.addRow(f"{self.translations.get('status', 'Status')}:", status_combo)
            else:
                # Non-admin or editing own account
                form_layout.addRow(f"{self.translations.get('username', 'Username')}:", username_label)
                form_layout.addRow(f"{self.translations.get('full_name', 'Full Name')}:", full_name_input)
                form_layout.addRow(f"{self.translations.get('email', 'Email')}:", email_input)
                form_layout.addRow(f"{self.translations.get('phone', 'Phone')}:", phone_input)
            
            layout.addLayout(form_layout)
            
            button_layout = QHBoxLayout()
            
            save_btn = QPushButton(self.translations.get('update', 'Update'))
            save_btn.setMinimumHeight(40)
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
            
            if self.current_user.get('role') == 'admin' and user_id != self.current_user.get('user_id'):
                save_btn.clicked.connect(lambda: self.update_user(
                    dialog, user_id, full_name_input.text().strip(),
                    email_input.text().strip(), phone_input.text().strip(),
                    role_combo.currentText(), status_combo.currentText() == 'active'
                ))
            else:
                save_btn.clicked.connect(lambda: self.update_user(
                    dialog, user_id, full_name_input.text().strip(),
                    email_input.text().strip(), phone_input.text().strip()
                ))
            
            cancel_btn = QPushButton(self.translations.get('cancel', 'Cancel'))
            cancel_btn.clicked.connect(dialog.reject)
            
            button_layout.addWidget(cancel_btn)
            button_layout.addWidget(save_btn)
            
            layout.addLayout(button_layout)
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to load user: {str(e)}")
    
    def update_user(self, dialog, user_id, full_name, email, phone, role=None, is_active=None):
        """Update user information"""
        if not full_name:
            QMessageBox.warning(self, self.translations.get('warning', 'Warning'),
                              "Full name is required")
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            if role is not None and is_active is not None:
                # Admin updating other user
                cursor.execute("""
                    UPDATE users 
                    SET full_name = ?, email = ?, phone = ?, role = ?, is_active = ?
                    WHERE user_id = ?
                """, (full_name, email or None, phone or None, role, 1 if is_active else 0, user_id))
            else:
                # User updating own info or non-admin
                cursor.execute("""
                    UPDATE users 
                    SET full_name = ?, email = ?, phone = ?
                    WHERE user_id = ?
                """, (full_name, email or None, phone or None, user_id))
            
            conn.commit()
            conn.close()
            
            # Log activity
            self.log_activity('user_update', f'Updated user information',
                           {'user_id': user_id, 'full_name': full_name, 'role': role})
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  self.translations.get('user_updated', 'User updated successfully'))
            
            # Reload users
            self.load_users()
            dialog.accept()
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to update user: {str(e)}")
    
    def toggle_user_status(self, user_id, current_status):
        """Activate/Deactivate user"""
        if self.current_user.get('role') != 'admin':
            QMessageBox.warning(self, self.translations.get('permission_denied', 'Permission Denied'),
                              "Only administrators can change user status")
            return
        
        if user_id == 1:
            QMessageBox.warning(self, self.translations.get('warning', 'Warning'),
                              "Cannot deactivate the main admin account")
            return
        
        new_status = not current_status
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("UPDATE users SET is_active = ? WHERE user_id = ?",
                         (1 if new_status else 0, user_id))
            
            conn.commit()
            conn.close()
            
            # Get username for logging
            cursor.execute("SELECT username FROM users WHERE user_id = ?", (user_id,))
            username = cursor.fetchone()['username']
            
            action = 'activated' if new_status else 'deactivated'
            
            # Log activity
            self.log_activity('user_status_change', f'{action.capitalize()} user: {username}',
                           {'user_id': user_id, 'username': username, 'new_status': action})
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  f"User {action} successfully")
            
            # Reload users
            self.load_users()
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to change user status: {str(e)}")
    
    def delete_user(self, user_id, username):
        """Delete user (soft delete)"""
        if self.current_user.get('role') != 'admin':
            QMessageBox.warning(self, self.translations.get('permission_denied', 'Permission Denied'),
                              "Only administrators can delete users")
            return
        
        if user_id == 1 or username == 'admin':
            QMessageBox.warning(self, self.translations.get('warning', 'Warning'),
                              "Cannot delete the main admin account")
            return
        
        reply = QMessageBox.question(
            self, self.translations.get('confirm', 'Confirm'),
            f"Are you sure you want to delete user '{username}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = self.db.connect()
                cursor = conn.cursor()
                
                # Soft delete (set is_active to 0)
                cursor.execute("UPDATE users SET is_active = 0 WHERE user_id = ?", (user_id,))
                
                conn.commit()
                conn.close()
                
                # Log activity
                self.log_activity('user_deletion', f'Deleted user: {username}',
                               {'user_id': user_id, 'username': username})
                
                QMessageBox.information(self, self.translations.get('success', 'Success'),
                                      self.translations.get('user_deleted', 'User deleted successfully'))
                
                # Reload users
                self.load_users()
                
            except Exception as e:
                QMessageBox.critical(self, self.translations.get('error', 'Error'),
                                   f"Failed to delete user: {str(e)}")
    
    def reset_user_password(self, user_id):
        """Reset user password (admin only)"""
        if self.current_user.get('role') != 'admin':
            QMessageBox.warning(self, self.translations.get('permission_denied', 'Permission Denied'),
                              "Only administrators can reset passwords")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle(self.translations.get('reset_password', 'Reset Password'))
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        title = QLabel(self.translations.get('reset_password', 'Reset Password'))
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        new_password_input = QLineEdit()
        new_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        new_password_input.setMinimumHeight(35)
        
        confirm_password_input = QLineEdit()
        confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        confirm_password_input.setMinimumHeight(35)
        
        show_pass_check = QCheckBox(self.translations.get('show_password', 'Show Password'))
        
        form_layout.addRow(f"{self.translations.get('new_password', 'New Password')}:", new_password_input)
        form_layout.addRow(f"{self.translations.get('confirm_password', 'Confirm Password')}:", confirm_password_input)
        form_layout.addRow(show_pass_check)
        
        layout.addLayout(form_layout)
        
        # Show password toggle
        show_pass_check.toggled.connect(
            lambda checked: (
                new_password_input.setEchoMode(QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password),
                confirm_password_input.setEchoMode(QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password)
            )
        )
        
        button_layout = QHBoxLayout()
        
        reset_btn = QPushButton(self.translations.get('reset_password', 'Reset Password'))
        reset_btn.setMinimumHeight(40)
        reset_btn.setStyleSheet("""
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
        reset_btn.clicked.connect(lambda: self.perform_password_reset(
            dialog, user_id, new_password_input.text(), confirm_password_input.text()
        ))
        
        cancel_btn = QPushButton(self.translations.get('cancel', 'Cancel'))
        cancel_btn.clicked.connect(dialog.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(reset_btn)
        
        layout.addLayout(button_layout)
        dialog.exec()
    
    def perform_password_reset(self, dialog, user_id, new_password, confirm_password):
        """Perform password reset"""
        if not new_password or not confirm_password:
            QMessageBox.warning(self, self.translations.get('warning', 'Warning'),
                              "Please fill both password fields")
            return
        
        if new_password != confirm_password:
            QMessageBox.warning(self, self.translations.get('error', 'Error'),
                              self.translations.get('password_mismatch', 'Passwords do not match'))
            return
        
        if len(new_password) < 6:
            QMessageBox.warning(self, self.translations.get('error', 'Error'),
                              self.translations.get('password_weak', 'Password must be at least 6 characters'))
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Get username for logging
            cursor.execute("SELECT username FROM users WHERE user_id = ?", (user_id,))
            username = cursor.fetchone()['username']
            
            # Hash and update password
            password_hash = hashlib.sha256(new_password.encode()).hexdigest()
            cursor.execute("UPDATE users SET password_hash = ? WHERE user_id = ?",
                         (password_hash, user_id))
            
            conn.commit()
            conn.close()
            
            # Log activity
            self.log_activity('password_reset', f'Reset password for user: {username}',
                           {'user_id': user_id, 'username': username})
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  "Password reset successfully")
            
            dialog.accept()
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to reset password: {str(e)}")
    
    def filter_users(self):
        """Filter users based on search text"""
        search_text = self.user_search.text().lower()
        
        for row in range(self.users_table.rowCount()):
            match = False
            for col in range(self.users_table.columnCount()):
                item = self.users_table.item(row, col)
                if item and search_text in item.text().lower():
                    match = True
                    break
            
            self.users_table.setRowHidden(row, not match)
    
    def filter_activities(self):
        """Filter activities based on selected criteria"""
        date_from = self.activity_date_from.date().toString("yyyy-MM-dd")
        date_to = self.activity_date_to.date().toString("yyyy-MM-dd")
        user_id = self.activity_user_filter.currentData()
        action_type = self.activity_type_filter.currentText()
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            query = """
                SELECT al.*, u.full_name
                FROM activity_logs al
                LEFT JOIN users u ON al.user_id = u.user_id
                WHERE DATE(al.timestamp) BETWEEN ? AND ?
            """
            params = [date_from, date_to]
            
            if user_id:
                query += " AND al.user_id = ?"
                params.append(user_id)
            
            if action_type and action_type != self.translations.get('all_actions', 'All Actions'):
                query += " AND al.action_type = ?"
                params.append(action_type)
            
            query += " ORDER BY al.timestamp DESC LIMIT 500"
            
            cursor.execute(query, params)
            logs = [dict(row) for row in cursor.fetchall()]
            
            self.activity_table.setRowCount(len(logs))
            
            for row, log in enumerate(logs):
                self.activity_table.setItem(row, 0, QTableWidgetItem(str(log['log_id'])))
                self.activity_table.setItem(row, 1, QTableWidgetItem(log['timestamp']))
                self.activity_table.setItem(row, 2, QTableWidgetItem(log['username']))
                self.activity_table.setItem(row, 3, QTableWidgetItem(log['action_type']))
                self.activity_table.setItem(row, 4, QTableWidgetItem(log['description']))
                self.activity_table.setItem(row, 5, QTableWidgetItem(log.get('ip_address', 'N/A')))
                
                details = log.get('details', '')
                if details:
                    try:
                        details_dict = json.loads(details)
                        details_text = json.dumps(details_dict, indent=2)
                    except:
                        details_text = details
                else:
                    details_text = ''
                
                self.activity_table.setItem(row, 6, QTableWidgetItem(details_text[:100] + '...' if len(details_text) > 100 else details_text))
            
            conn.close()
            
        except Exception as e:
            print(f"Error filtering activities: {e}")
    
    def export_activities(self):
        """Export activity logs to file"""
        try:
            file_filter = "CSV Files (*.csv);;Text Files (*.txt);;Excel Files (*.xlsx)"
            file_path, selected_filter = QFileDialog.getSaveFileName(
                self, 
                self.translations.get('export_logs', 'Export Logs'),
                f"activity_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                file_filter
            )
            
            if not file_path:
                return
            
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT timestamp, username, action_type, description, ip_address, details
                FROM activity_logs
                ORDER BY timestamp DESC
            """)
            
            logs = cursor.fetchall()
            conn.close()
            
            if selected_filter == "CSV Files (*.csv)":
                import csv
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Timestamp', 'Username', 'Action Type', 'Description', 'IP Address', 'Details'])
                    for log in logs:
                        writer.writerow([log['timestamp'], log['username'], log['action_type'], 
                                       log['description'], log.get('ip_address', ''), log.get('details', '')])
            
            elif selected_filter == "Text Files (*.txt)":
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("=" * 80 + "\n")
                    f.write("ACTIVITY LOGS EXPORT\n")
                    f.write("=" * 80 + "\n\n")
                    for log in logs:
                        f.write(f"Timestamp: {log['timestamp']}\n")
                        f.write(f"Username: {log['username']}\n")
                        f.write(f"Action: {log['action_type']}\n")
                        f.write(f"Description: {log['description']}\n")
                        f.write(f"IP Address: {log.get('ip_address', 'N/A')}\n")
                        f.write(f"Details: {log.get('details', 'N/A')}\n")
                        f.write("-" * 40 + "\n")
            
            elif selected_filter == "Excel Files (*.xlsx)":
                import pandas as pd
                data = []
                for log in logs:
                    data.append({
                        'Timestamp': log['timestamp'],
                        'Username': log['username'],
                        'Action Type': log['action_type'],
                        'Description': log['description'],
                        'IP Address': log.get('ip_address', ''),
                        'Details': log.get('details', '')
                    })
                
                df = pd.DataFrame(data)
                df.to_excel(file_path, index=False)
            
            # Log activity
            self.log_activity('export', 'Exported activity logs', {'file_path': file_path})
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  self.translations.get('logs_exported', 'Logs exported successfully'))
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to export logs: {str(e)}")
    
    def cleanup_old_logs(self):
        """Cleanup logs older than 30 days"""
        reply = QMessageBox.question(
            self, self.translations.get('confirm', 'Confirm'),
            "Are you sure you want to delete activity logs older than 30 days?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = self.db.connect()
                cursor = conn.cursor()
                
                cursor.execute("""
                    DELETE FROM activity_logs 
                    WHERE timestamp < DATE('now', '-30 days')
                """)
                
                deleted_count = cursor.rowcount
                conn.commit()
                conn.close()
                
                # Log activity
                self.log_activity('cleanup', f'Cleaned up {deleted_count} old activity logs')
                
                QMessageBox.information(self, self.translations.get('success', 'Success'),
                                      self.translations.get('logs_cleaned', f'Cleaned up {deleted_count} old logs'))
                
                # Reload logs
                self.load_activity_logs()
                
            except Exception as e:
                QMessageBox.critical(self, self.translations.get('error', 'Error'),
                                   f"Failed to cleanup logs: {str(e)}")
    
    # ==================== PERMISSION METHODS ====================
    
    def select_all_permissions(self):
        """Select all permission checkboxes"""
        for checkbox in self.permission_checkboxes.values():
            checkbox.setChecked(True)
    
    def deselect_all_permissions(self):
        """Deselect all permission checkboxes"""
        for checkbox in self.permission_checkboxes.values():
            checkbox.setChecked(False)
    
    def save_permissions(self):
        """Save permissions for selected user"""
        user_id = self.permission_user_combo.currentData()
        
        if not user_id:
            QMessageBox.warning(self, self.translations.get('warning', 'Warning'),
                              "Please select a user first")
            return
        
        try:
            # Get selected permissions
            permissions = {}
            for module_id, checkbox in self.permission_checkboxes.items():
                permissions[module_id] = checkbox.isChecked()
            
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Get username for logging
            cursor.execute("SELECT username FROM users WHERE user_id = ?", (user_id,))
            username = cursor.fetchone()['username']
            
            # Save permissions
            cursor.execute("UPDATE users SET permissions = ? WHERE user_id = ?",
                         (json.dumps(permissions), user_id))
            
            conn.commit()
            conn.close()
            
            # Log activity
            self.log_activity('permissions_update', f'Updated permissions for user: {username}',
                           {'user_id': user_id, 'username': username, 'permissions': permissions})
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  self.translations.get('permissions_saved', 'Permissions saved successfully'))
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"Failed to save permissions: {str(e)}")
    
    def check_user_permission(self, module):
        """Check if current user has permission for module"""
        try:
            if self.current_user.get('role') == 'admin':
                return True
            
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("SELECT permissions FROM users WHERE user_id = ?",
                         (self.current_user.get('user_id'),))
            
            result = cursor.fetchone()
            conn.close()
            
            if result and result['permissions']:
                permissions = json.loads(result['permissions'])
                return permissions.get(module, False)
            
            return False
            
        except Exception as e:
            print(f"Error checking permission: {e}")
            return False
    
    # ==================== UTILITY METHODS ====================
    
    def toggle_password_visibility(self, checked):
        """Toggle password visibility in My Account tab"""
        mode = QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        self.current_password.setEchoMode(mode)
        self.new_password.setEchoMode(mode)
        self.confirm_password.setEchoMode(mode)
    
    def toggle_new_password_visibility(self, checked):
        """Toggle password visibility in Add User tab"""
        mode = QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        self.new_user_password.setEchoMode(mode)
        self.new_user_confirm_password.setEchoMode(mode)
    
    def generate_password(self):
        """Generate a strong random password"""
        import random
        import string
        
        # Generate 12-character password with mix of letters, digits, and symbols
        letters = string.ascii_letters
        digits = string.digits
        symbols = "!@#$%^&*"
        
        password = [
            random.choice(letters),
            random.choice(letters.upper()),
            random.choice(digits),
            random.choice(symbols)
        ]
        
        # Fill remaining characters
        all_chars = letters + digits + symbols
        for _ in range(8):
            password.append(random.choice(all_chars))
        
        random.shuffle(password)
        generated_password = ''.join(password)
        
        self.new_user_password.setText(generated_password)
        self.new_user_confirm_password.setText(generated_password)
        
        # Check strength
        self.check_password_strength(generated_password)
    
    def check_password_strength(self, password):
        """Check password strength and update label"""
        if not password:
            self.password_strength_label.setText("")
            return
        
        strength = 0
        
        # Length check
        if len(password) >= 8:
            strength += 1
        if len(password) >= 12:
            strength += 1
        
        # Character variety checks
        if any(c.islower() for c in password):
            strength += 1
        if any(c.isupper() for c in password):
            strength += 1
        if any(c.isdigit() for c in password):
            strength += 1
        if any(c in "!@#$%^&*" for c in password):
            strength += 1
        
        # Set strength label
        if strength <= 2:
            self.password_strength_label.setText(f"{self.translations.get('password_strength', 'Password Strength')}: {self.translations.get('weak', 'Weak')}")
            self.password_strength_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
        elif strength <= 4:
            self.password_strength_label.setText(f"{self.translations.get('password_strength', 'Password Strength')}: {self.translations.get('medium', 'Medium')}")
            self.password_strength_label.setStyleSheet("color: #f39c12; font-weight: bold;")
        elif strength <= 6:
            self.password_strength_label.setText(f"{self.translations.get('password_strength', 'Password Strength')}: {self.translations.get('strong', 'Strong')}")
            self.password_strength_label.setStyleSheet("color: #3498db; font-weight: bold;")
        else:
            self.password_strength_label.setText(f"{self.translations.get('password_strength', 'Password Strength')}: {self.translations.get('very_strong', 'Very Strong')}")
            self.password_strength_label.setStyleSheet("color: #27ae60; font-weight: bold;")
    
    def on_language_changed(self, language):
        """Handle language change"""
        self.current_language = language
        self.load_translations()
    
    def on_theme_changed(self, theme):
        """Handle theme change"""
        if theme == 'dark':
            self.setStyleSheet("background-color: #1e1e1e; color: #ffffff;")
        else:
            self.setStyleSheet("background-color: #f5f5f5; color: #000000;")