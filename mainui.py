# mainui.py - Supermarket Management System - FIXED VERSION
import sys
import os
from datetime import datetime

# Install PyQt6 first: pip install PyQt6
try:
    from PyQt6.QtWidgets import *
    from PyQt6.QtCore import *
    from PyQt6.QtGui import *
    print("✓ PyQt6 imported successfully!")
except ImportError:
    print("✗ PyQt6 not installed. Please run: pip install PyQt6")
    sys.exit(1)

# Database connection
try:
    from database import get_db
    print("✓ Database imported successfully!")
except ImportError:
    print("✗ database.py not found. Using mock database.")
    class MockDB:
        def authenticate_user(self, username, password):
            if username == "admin" and password == "admin123":
                return {
                    'user_id': 1,
                    'username': 'admin',
                    'full_name': 'System Administrator',
                    'role': 'admin',
                    'language_preference': 'en',
                    'theme_preference': 'dark'
                }
            return None
        
        def get_translations(self, language='en'):
            translations = {
                'en': {
                    'dashboard': 'Dashboard',
                    'inventory': 'Inventory',
                    'sales': 'Sales',
                    'loans': 'Loans',
                    'expenses': 'Expenses',
                    'reports': 'Reports',
                    'suppliers': 'Suppliers',
                    'safe': 'Safe',
                    'settings': 'Settings',
                    'accounts': 'Accounts'
                },
                'ku': {
                    'dashboard': 'داشبۆرد',
                    'inventory': 'کەل و پەل',
                    'sales': 'فرۆشتن',
                    'loans': 'وەبەرهێنان',
                    'expenses': 'خەرجی',
                    'reports': 'ڕاپۆرتەکان',
                    'suppliers': 'دابینکەران',
                    'safe': 'گەزنە',
                    'settings': 'ڕێکخستنەکان',
                    'accounts': 'هەژمارەکان'
                },
                'ar': {
                    'dashboard': 'لوحة القيادة',
                    'inventory': 'المخزون',
                    'sales': 'المبيعات',
                    'loans': 'قروض',
                    'expenses': 'مصاريف',
                    'reports': 'تقارير',
                    'suppliers': 'الموردين',
                    'safe': 'خزنة',
                    'settings': 'إعدادات',
                    'accounts': 'حسابات'
                }
            }
            return translations.get(language, translations['en'])
    
    def get_db():
        return MockDB()

# Import the real pages from your files
from dashboard import DashboardPage
from inventory import InventoryPage
from settings import SettingsPage

# Create simple placeholder pages for other sections (temporary)
class SalesPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("💰 Sales Management")
        label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        info = QLabel("This section is under development.\nComing soon!")
        info.setStyleSheet("font-size: 16px; color: #666; text-align: center;")
        
        layout.addWidget(label)
        layout.addWidget(info)
        layout.addStretch()
        self.setLayout(layout)

class LoansPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("📊 Loans Management")
        label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        info = QLabel("This section is under development.\nComing soon!")
        info.setStyleSheet("font-size: 16px; color: #666; text-align: center;")
        
        layout.addWidget(label)
        layout.addWidget(info)
        layout.addStretch()
        self.setLayout(layout)

class ExpensesPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("💸 Expenses Management")
        label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        info = QLabel("This section is under development.\nComing soon!")
        info.setStyleSheet("font-size: 16px; color: #666; text-align: center;")
        
        layout.addWidget(label)
        layout.addWidget(info)
        layout.addStretch()
        self.setLayout(layout)

class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("📈 Reports")
        label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        info = QLabel("This section is under development.\nComing soon!")
        info.setStyleSheet("font-size: 16px; color: #666; text-align: center;")
        
        layout.addWidget(label)
        layout.addWidget(info)
        layout.addStretch()
        self.setLayout(layout)

class SuppliersPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("🏢 Suppliers Management")
        label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        info = QLabel("This section is under development.\nComing soon!")
        info.setStyleSheet("font-size: 16px; color: #666; text-align: center;")
        
        layout.addWidget(label)
        layout.addWidget(info)
        layout.addStretch()
        self.setLayout(layout)

class SafePage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("💰 Safe Management")
        label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        info = QLabel("This section is under development.\nComing soon!")
        info.setStyleSheet("font-size: 16px; color: #666; text-align: center;")
        
        layout.addWidget(label)
        layout.addWidget(info)
        layout.addStretch()
        self.setLayout(layout)

class AccountsPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("👥 Accounts Management")
        label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        info = QLabel("This section is under development.\nComing soon!")
        info.setStyleSheet("font-size: 16px; color: #666; text-align: center;")
        
        layout.addWidget(label)
        layout.addWidget(info)
        layout.addStretch()
        self.setLayout(layout)

class SidebarButton(QPushButton):
    """Custom button for sidebar navigation"""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(45)
        self.setCheckable(True)
        self.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #e0e0e0;
                text-align: left;
                padding-left: 25px;
                font-size: 14px;
                font-weight: 500;
                border-radius: 5px;
                margin: 2px 10px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.1);
                color: #ffffff;
            }
            QPushButton:checked {
                background-color: #2196F3;
                color: #ffffff;
                font-weight: 600;
            }
        """)

class MainWindow(QMainWindow):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.db = get_db()
        self.current_language = user_data.get('language_preference', 'en')
        self.current_theme = user_data.get('theme_preference', 'dark')
        
        self.setup_ui()
        self.load_translations()
        
    def setup_ui(self):
        # Window setup
        self.setWindowTitle("Supermarket Management System")
        self.setGeometry(100, 50, 1400, 850)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Main content area
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background-color: #f5f5f5;")
        main_layout.addWidget(self.content_stack, 1)
        
        # Initialize pages
        self.init_pages()
        
        # Show dashboard first
        self.show_page('dashboard')
        
    def create_sidebar(self):
        """Create the sidebar with user info and navigation"""
        sidebar = QWidget()
        sidebar.setFixedWidth(280)
        sidebar.setStyleSheet("background-color: #1a1a2e;")
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # User section
        user_widget = QWidget()
        user_widget.setStyleSheet("background-color: #16213e; padding: 20px;")
        user_layout = QVBoxLayout(user_widget)
        user_layout.setSpacing(15)
        
        # Avatar circle
        avatar_label = QLabel()
        avatar_label.setFixedSize(80, 80)
        avatar_label.setStyleSheet("""
            QLabel {
                background-color: #0f3460;
                border-radius: 40px;
                color: white;
                font-size: 32px;
                font-weight: bold;
            }
        """)
        avatar_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Get user initial
        initial = self.user_data.get('full_name', 'U')[0].upper()
        avatar_label.setText(initial)
        
        # User info
        username_label = QLabel(self.user_data.get('username', 'User'))
        username_label.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 18px;
                font-weight: bold;
                text-align: center;
            }
        """)
        
        role_label = QLabel(self.user_data.get('role', 'User').title())
        role_label.setStyleSheet("""
            QLabel {
                color: #4cc9f0;
                font-size: 14px;
                text-align: center;
            }
        """)
        
        # Add to user layout
        user_layout.addWidget(avatar_label, 0, Qt.AlignmentFlag.AlignHCenter)
        user_layout.addWidget(username_label)
        user_layout.addWidget(role_label)
        user_layout.addSpacing(10)
        
        # Date time
        self.datetime_label = QLabel()
        self.datetime_label.setStyleSheet("""
            QLabel {
                color: #888;
                font-size: 12px;
                text-align: center;
            }
        """)
        user_layout.addWidget(self.datetime_label)
        
        layout.addWidget(user_widget)
        
        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: rgba(255, 255, 255, 0.1);")
        layout.addWidget(line)
        
        # Navigation section
        nav_widget = QWidget()
        nav_layout = QVBoxLayout(nav_widget)
        nav_layout.setContentsMargins(10, 20, 10, 20)
        nav_layout.setSpacing(5)
        
        # Navigation buttons
        self.nav_buttons = {}
        sections = [
            ('dashboard', '📊'),
            ('inventory', '📦'),
            ('sales', '💰'),
            ('loans', '📊'),
            ('expenses', '💸'),
            ('reports', '📈'),
            ('suppliers', '🏢'),
            ('safe', '💰'),
            ('settings', '⚙️'),
            ('accounts', '👥')
        ]
        
        for page_id, icon in sections:
            btn = SidebarButton(f"{icon} {page_id.title()}")
            btn.setObjectName(f"btn_{page_id}")
            btn.clicked.connect(lambda checked, pid=page_id: self.show_page(pid))
            self.nav_buttons[page_id] = btn
            nav_layout.addWidget(btn)
        
        nav_layout.addStretch()
        
        # Logout button
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setFixedHeight(45)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #d32f2f;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 500;
                margin: 10px;
            }
            QPushButton:hover {
                background-color: #b71c1c;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        nav_layout.addWidget(logout_btn)
        
        layout.addWidget(nav_widget)
        
        # Update datetime
        self.update_datetime()
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_datetime)
        self.timer.start(1000)
        
        return sidebar
    
    def update_datetime(self):
        """Update the date and time display"""
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        self.datetime_label.setText(f"{date_str}\n{time_str}")
    
    def init_pages(self):
        """Initialize all section pages"""
        self.pages = {
            'dashboard': DashboardPage(),
            'inventory': InventoryPage(),
            'sales': SalesPage(),
            'loans': LoansPage(),
            'expenses': ExpensesPage(),
            'reports': ReportsPage(),
            'suppliers': SuppliersPage(),
            'safe': SafePage(),
            'settings': SettingsPage(),
            'accounts': AccountsPage()
        }
        
        for page in self.pages.values():
            self.content_stack.addWidget(page)
    
    def show_page(self, page_id):
        """Show the selected page"""
        # Uncheck all buttons
        for btn in self.nav_buttons.values():
            btn.setChecked(False)
        
        # Check selected button
        if page_id in self.nav_buttons:
            self.nav_buttons[page_id].setChecked(True)
        
        # Show page
        if page_id in self.pages:
            self.content_stack.setCurrentWidget(self.pages[page_id])
            
            # Update window title
            page_name = page_id.title()
            self.setWindowTitle(f"Supermarket System - {page_name}")
    
    def load_translations(self):
        """Load translations for current language"""
        try:
            translations = self.db.get_translations(self.current_language)
            self.update_button_texts(translations)
        except:
            pass
    
    def update_button_texts(self, translations):
        """Update button texts with translations"""
        for page_id, btn in self.nav_buttons.items():
            if page_id in translations:
                # Keep the emoji, replace text
                current_text = btn.text()
                emoji = current_text.split()[0]  # Get emoji
                btn.setText(f"{emoji} {translations[page_id]}")
    
    def logout(self):
        """Handle logout"""
        reply = QMessageBox.question(
            self, 'Logout',
            'Are you sure you want to logout?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.close()

class LoginWindow(QMainWindow):
    """Login window"""
    def __init__(self):
        super().__init__()
        self.db = get_db()
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Login - Supermarket System")
        self.setGeometry(500, 200, 400, 500)
        self.setStyleSheet("background-color: #f0f0f5;")
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # Logo/Title
        title_label = QLabel("Supermarket\nManagement System")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: bold;
                color: #2196F3;
                margin-bottom: 30px;
            }
        """)
        layout.addWidget(title_label)
        
        # Login form
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(15)
        
        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setStyleSheet("""
            QLineEdit {
                padding: 12px;
                font-size: 14px;
                border: 2px solid #ddd;
                border-radius: 8px;
            }
            QLineEdit:focus {
                border-color: #2196F3;
            }
        """)
        
        # Password
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 12px;
                font-size: 14px;
                border: 2px solid #ddd;
                border-radius: 8px;
            }
            QLineEdit:focus {
                border-color: #2196F3;
            }
        """)
        
        # Show password
        show_pass = QCheckBox("Show password")
        show_pass.toggled.connect(
            lambda checked: self.password_input.setEchoMode(
                QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
            )
        )
        
        # Login button
        login_btn = QPushButton("Login")
        login_btn.setFixedHeight(45)
        login_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #1565C0;
            }
        """)
        login_btn.clicked.connect(self.login)
        
        # Status label
        self.status_label = QLabel("Use: admin / admin123")
        self.status_label.setStyleSheet("color: #666; font-size: 12px; text-align: center;")
        
        # Add to form
        form_layout.addWidget(QLabel("Username:"))
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(QLabel("Password:"))
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(show_pass)
        form_layout.addWidget(login_btn)
        form_layout.addWidget(self.status_label)
        
        layout.addWidget(form_widget)
        layout.addStretch()
        
        # Footer
        footer = QLabel("© 2024 Supermarket Management System")
        footer.setStyleSheet("color: #999; font-size: 11px; text-align: center;")
        layout.addWidget(footer)
        
        # Set focus and enter key
        self.username_input.setFocus()
        self.username_input.returnPressed.connect(self.login)
        self.password_input.returnPressed.connect(self.login)
    
    def login(self):
        """Handle login"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            self.status_label.setText("Please enter username and password")
            self.status_label.setStyleSheet("color: #f44336; font-size: 12px;")
            return
        
        # Authenticate
        user = self.db.authenticate_user(username, password)
        
        if user:
            self.status_label.setText("Login successful! ✓")
            self.status_label.setStyleSheet("color: #4CAF50; font-size: 12px;")
            
            # Show main window
            self.main_window = MainWindow(user)
            self.main_window.show()
            self.close()
        else:
            self.status_label.setText("Invalid username or password")
            self.status_label.setStyleSheet("color: #f44336; font-size: 12px;")

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern style
    
    # Create icons directory if it doesn't exist
    if not os.path.exists('icons'):
        os.makedirs('icons')
    
    # Show login window
    login_window = LoginWindow()
    login_window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()