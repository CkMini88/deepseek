# sales.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from datetime import datetime, date
import json
import time
from database import get_db

class SalesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = get_db()
        self.current_language = 'en'
        self.translations = {}
        self.current_cart = []
        self.sale_tabs = QTabWidget()
        self.barcode_timer = QTimer()
        self.barcode_input = None
        self.barcode_buffer = ""
        
        self.setup_ui()
        self.load_translations()
        self.setup_barcode_timer()
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        self.title_label = QLabel("💰 Sales Management")
        self.title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        main_layout.addWidget(self.title_label)
        
        # Stats bar
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)
        
        self.today_sales_label = QLabel("Today's Sales: $0.00")
        self.today_sales_label.setStyleSheet("font-size: 14px; color: #27ae60; font-weight: 500;")
        
        self.today_transactions_label = QLabel("Today's Transactions: 0")
        self.today_transactions_label.setStyleSheet("font-size: 14px; color: #3498db; font-weight: 500;")
        
        self.monthly_sales_label = QLabel("Monthly Sales: $0.00")
        self.monthly_sales_label.setStyleSheet("font-size: 14px; color: #9b59b6; font-weight: 500;")
        
        self.active_carts_label = QLabel("Active Carts: 0")
        self.active_carts_label.setStyleSheet("font-size: 14px; color: #e74c3c; font-weight: 500;")
        
        stats_layout.addWidget(self.today_sales_label)
        stats_layout.addWidget(self.today_transactions_label)
        stats_layout.addWidget(self.monthly_sales_label)
        stats_layout.addWidget(self.active_carts_label)
        stats_layout.addStretch()
        main_layout.addLayout(stats_layout)
        
        # Sales tab widget
        self.sale_tabs.setTabsClosable(True)
        self.sale_tabs.tabCloseRequested.connect(self.close_sale_tab)
        self.sale_tabs.setStyleSheet("""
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
                color: #27ae60;
            }
            QTabBar::tab:hover {
                background-color: #e9ecef;
            }
            QTabBar::close-button {
                image: url(close.png);
                subcontrol-position: right;
            }
        """)
        
        # Add empty tab with "New Sale" button
        self.create_welcome_tab()
        
        main_layout.addWidget(self.sale_tabs)
        
        # Quick action buttons (always visible)
        quick_actions = QWidget()
        quick_layout = QHBoxLayout(quick_actions)
        quick_layout.setSpacing(10)
        
        self.new_sale_btn = QPushButton("🛒 New Sale")
        self.new_sale_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_sale_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 25px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        self.new_sale_btn.clicked.connect(self.create_new_sale_tab)
        
        self.sell_loan_btn = QPushButton("💳 Sell by Loan")
        self.sell_loan_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sell_loan_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 25px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.sell_loan_btn.clicked.connect(self.open_sell_loan_form)
        
        self.sell_without_barcode_btn = QPushButton("📝 Sell Without Barcode")
        self.sell_without_barcode_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sell_without_barcode_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 25px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        self.sell_without_barcode_btn.clicked.connect(self.open_sell_without_barcode_form)
        
        quick_layout.addWidget(self.new_sale_btn)
        quick_layout.addWidget(self.sell_loan_btn)
        quick_layout.addWidget(self.sell_without_barcode_btn)
        quick_layout.addStretch()
        
        main_layout.addWidget(quick_actions)
        self.setLayout(main_layout)
        
        # Load stats
        self.load_sales_stats()
    
    def create_welcome_tab(self):
        """Create welcome tab with New Sale button"""
        welcome_tab = QWidget()
        layout = QVBoxLayout(welcome_tab)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        welcome_label = QLabel("Welcome to Sales Management")
        welcome_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50; margin-bottom: 30px;")
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        instruction_label = QLabel("Click 'New Sale' button to start a new transaction\nor use one of the quick sale options below")
        instruction_label.setStyleSheet("font-size: 16px; color: #7f8c8d; margin-bottom: 50px;")
        instruction_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        big_new_sale_btn = QPushButton("🛒 START NEW SALE")
        big_new_sale_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        big_new_sale_btn.setFixedSize(300, 80)
        big_new_sale_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 15px;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219653;
                transform: scale(1.05);
            }
        """)
        big_new_sale_btn.clicked.connect(self.create_new_sale_tab)
        
        layout.addWidget(welcome_label)
        layout.addWidget(instruction_label)
        layout.addWidget(big_new_sale_btn, 0, Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()
        
        self.sale_tabs.addTab(welcome_tab, "Welcome")
        self.sale_tabs.setTabEnabled(0, False)
    
    def create_new_sale_tab(self, customer_name="", is_loan=False):
        """Create a new sale tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        
        # Tab header
        header_layout = QHBoxLayout()
        
        if is_loan:
            tab_title = f"Loan Sale - {customer_name}" if customer_name else "Loan Sale"
            title_color = "#3498db"
        else:
            tab_title = f"Sale - {customer_name}" if customer_name else "New Sale"
            title_color = "#27ae60"
        
        title_label = QLabel(tab_title)
        title_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {title_color};")
        
        # Customer selection
        customer_layout = QHBoxLayout()
        customer_layout.addWidget(QLabel("Customer:"))
        
        self.customer_combo = QComboBox()
        self.customer_combo.setMinimumHeight(35)
        self.customer_combo.setMaximumWidth(200)
        self.customer_combo.addItem("Walk-in Customer", None)
        self.load_customers_into_combo()
        
        customer_layout.addWidget(self.customer_combo)
        customer_layout.addStretch()
        
        header_layout.addWidget(title_label)
        header_layout.addLayout(customer_layout)
        layout.addLayout(header_layout)
        
        # Barcode input section
        barcode_layout = QHBoxLayout()
        barcode_layout.addWidget(QLabel("Scan Barcode:"))
        
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Scan barcode or enter manually")
        self.barcode_input.setMinimumHeight(40)
        self.barcode_input.setStyleSheet("""
            QLineEdit {
                font-size: 16px;
                padding: 8px;
                border: 2px solid #3498db;
                border-radius: 5px;
            }
            QLineEdit:focus {
                border-color: #2980b9;
            }
        """)
        self.barcode_input.returnPressed.connect(self.process_barcode)
        
        # Connect barcode input to timer
        self.barcode_input.textChanged.connect(self.on_barcode_changed)
        
        barcode_layout.addWidget(self.barcode_input, 1)
        
        # Manual add button
        manual_add_btn = QPushButton("➕ Add Manually")
        manual_add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        manual_add_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 0 15px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        manual_add_btn.clicked.connect(self.open_manual_add_dialog)
        
        barcode_layout.addWidget(manual_add_btn)
        layout.addLayout(barcode_layout)
        
        # Cart table
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(7)
        self.cart_table.setHorizontalHeaderLabels([
            "Product", "Barcode", "Price", "Quantity", "Total", "Discount", "Actions"
        ])
        
        self.cart_table.setColumnWidth(0, 200)  # Product
        self.cart_table.setColumnWidth(1, 120)  # Barcode
        self.cart_table.setColumnWidth(2, 80)   # Price
        self.cart_table.setColumnWidth(3, 80)   # Quantity
        self.cart_table.setColumnWidth(4, 100)  # Total
        self.cart_table.setColumnWidth(5, 80)   # Discount
        self.cart_table.setColumnWidth(6, 100)  # Actions
        
        self.cart_table.horizontalHeader().setStretchLastSection(True)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setStyleSheet("""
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
        
        layout.addWidget(self.cart_table)
        
        # Summary section
        summary_widget = QWidget()
        summary_widget.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 15px;
            }
        """)
        
        summary_layout = QGridLayout(summary_widget)
        
        self.subtotal_label = QLabel("Subtotal: $0.00")
        self.subtotal_label.setStyleSheet("font-size: 14px; color: #34495e;")
        
        self.discount_label = QLabel("Discount: $0.00")
        self.discount_label.setStyleSheet("font-size: 14px; color: #e74c3c;")
        
        self.tax_label = QLabel("Tax: $0.00")
        self.tax_label.setStyleSheet("font-size: 14px; color: #3498db;")
        
        self.total_label = QLabel("TOTAL: $0.00")
        self.total_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #27ae60;")
        
        summary_layout.addWidget(self.subtotal_label, 0, 0)
        summary_layout.addWidget(self.discount_label, 0, 1)
        summary_layout.addWidget(self.tax_label, 1, 0)
        summary_layout.addWidget(self.total_label, 1, 1)
        
        layout.addWidget(summary_widget)
        
        # Action buttons
        action_layout = QHBoxLayout()
        
        # Clear cart button
        clear_btn = QPushButton("🗑️ Clear Cart")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        clear_btn.clicked.connect(self.clear_cart)
        
        # Checkout button
        if is_loan:
            checkout_btn = QPushButton("💳 Complete Loan Sale")
            btn_color = "#3498db"
            btn_hover = "#2980b9"
        else:
            checkout_btn = QPushButton("💰 Complete Sale")
            btn_color = "#27ae60"
            btn_hover = "#219653"
        
        checkout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        checkout_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {btn_color};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 12px 30px;
                font-size: 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {btn_hover};
            }}
        """)
        checkout_btn.clicked.connect(lambda: self.complete_sale(is_loan))
        
        action_layout.addWidget(clear_btn)
        action_layout.addStretch()
        action_layout.addWidget(checkout_btn)
        
        layout.addLayout(action_layout)
        
        # Store cart data for this tab
        tab.cart_items = []
        tab.barcode_input = self.barcode_input
        tab.cart_table = self.cart_table
        tab.is_loan_sale = is_loan
        tab.customer_name = customer_name
        
        # Add tab
        tab_index = self.sale_tabs.addTab(tab, tab_title)
        self.sale_tabs.setCurrentIndex(tab_index)
        
        # Set focus to barcode input
        QTimer.singleShot(100, self.barcode_input.setFocus)
        
        # Update active carts count
        self.update_active_carts()
        
        return tab
    
    def setup_barcode_timer(self):
        """Setup barcode scanning timer"""
        self.barcode_timer.setSingleShot(True)
        self.barcode_timer.timeout.connect(self.process_barcode_from_timer)
    
    def on_barcode_changed(self, text):
        """Handle barcode input changes for auto-scan"""
        if not hasattr(self, 'current_barcode_buffer'):
            self.current_barcode_buffer = ""
        
        if text:
            self.current_barcode_buffer = text
            self.barcode_timer.start(250)  # 0.25 second delay
    
    def process_barcode_from_timer(self):
        """Process barcode after timer delay"""
        if hasattr(self, 'current_barcode_buffer') and self.current_barcode_buffer:
            current_tab = self.sale_tabs.currentWidget()
            if current_tab and hasattr(current_tab, 'barcode_input'):
                current_tab.barcode_input.setText(self.current_barcode_buffer)
                self.process_barcode()
                # Clear the barcode field after processing
                QTimer.singleShot(100, lambda: current_tab.barcode_input.clear())
    
    def process_barcode(self):
        """Process scanned barcode"""
        current_tab = self.sale_tabs.currentWidget()
        if not current_tab or not hasattr(current_tab, 'barcode_input'):
            return
        
        barcode = current_tab.barcode_input.text().strip()
        if not barcode:
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Search for product by barcode
            cursor.execute("""
                SELECT * FROM products 
                WHERE (barcode = ? OR product_code = ?) 
                AND is_active = 1
            """, (barcode, barcode))
            
            product = cursor.fetchone()
            
            if not product:
                QMessageBox.warning(self, "Product Not Found", 
                                  f"Product with barcode '{barcode}' not found in inventory.")
                current_tab.barcode_input.clear()
                current_tab.barcode_input.setFocus()
                return
            
            # Check stock
            if product['current_stock'] <= 0:
                QMessageBox.warning(self, "Out of Stock", 
                                  f"Product '{product['name_en']}' is out of stock!")
                current_tab.barcode_input.clear()
                current_tab.barcode_input.setFocus()
                return
            
            # Check if product already in cart
            existing_item = None
            for item in current_tab.cart_items:
                if item['product_id'] == product['product_id']:
                    existing_item = item
                    break
            
            if existing_item:
                # Increase quantity if already in cart
                if existing_item['quantity'] < product['current_stock']:
                    existing_item['quantity'] += 1
                else:
                    QMessageBox.warning(self, "Insufficient Stock", 
                                      f"Only {product['current_stock']} units available in stock!")
            else:
                # Add new item to cart
                cart_item = {
                    'product_id': product['product_id'],
                    'name': product['name_en'],
                    'barcode': product['barcode'] or product['product_code'],
                    'price': float(product['selling_price']),
                    'quantity': 1,
                    'max_quantity': product['current_stock'],
                    'discount': 0
                }
                current_tab.cart_items.append(cart_item)
            
            # Update cart display
            self.update_cart_display(current_tab)
            
            # Clear barcode input and set focus
            current_tab.barcode_input.clear()
            current_tab.barcode_input.setFocus()
            
            conn.close()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to process barcode: {str(e)}")
    
    def update_cart_display(self, tab):
        """Update cart table display"""
        if not hasattr(tab, 'cart_table') or not hasattr(tab, 'cart_items'):
            return
        
        table = tab.cart_table
        table.setRowCount(len(tab.cart_items))
        
        subtotal = 0
        
        for row, item in enumerate(tab.cart_items):
            # Product name
            table.setItem(row, 0, QTableWidgetItem(item['name']))
            
            # Barcode
            table.setItem(row, 1, QTableWidgetItem(item['barcode']))
            
            # Price
            price_item = QTableWidgetItem(f"${item['price']:.2f}")
            table.setItem(row, 2, price_item)
            
            # Quantity with spinbox
            qty_widget = QWidget()
            qty_layout = QHBoxLayout(qty_widget)
            qty_layout.setContentsMargins(0, 0, 0, 0)
            
            qty_spin = QSpinBox()
            qty_spin.setMinimum(1)
            qty_spin.setMaximum(item['max_quantity'])
            qty_spin.setValue(item['quantity'])
            qty_spin.valueChanged.connect(lambda value, r=row: self.update_quantity(tab, r, value))
            
            qty_layout.addWidget(qty_spin)
            table.setCellWidget(row, 3, qty_widget)
            
            # Total
            item_total = item['price'] * item['quantity']
            total_item = QTableWidgetItem(f"${item_total:.2f}")
            table.setItem(row, 4, total_item)
            
            # Discount
            discount_widget = QWidget()
            discount_layout = QHBoxLayout(discount_widget)
            discount_layout.setContentsMargins(0, 0, 0, 0)
            
            discount_spin = QDoubleSpinBox()
            discount_spin.setPrefix("$ ")
            discount_spin.setMinimum(0)
            discount_spin.setMaximum(item_total)
            discount_spin.setValue(item['discount'])
            discount_spin.setDecimals(2)
            discount_spin.valueChanged.connect(lambda value, r=row: self.update_discount(tab, r, value))
            
            discount_layout.addWidget(discount_spin)
            table.setCellWidget(row, 5, discount_widget)
            
            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(5, 5, 5, 5)
            actions_layout.setSpacing(5)
            
            remove_btn = QPushButton("🗑️")
            remove_btn.setFixedSize(30, 30)
            remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            remove_btn.setToolTip("Remove from cart")
            remove_btn.setStyleSheet("""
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
            remove_btn.clicked.connect(lambda checked, r=row: self.remove_from_cart(tab, r))
            
            actions_layout.addWidget(remove_btn)
            table.setCellWidget(row, 6, actions_widget)
            
            # Update subtotal
            subtotal += item_total - item['discount']
        
        # Update summary
        tax = subtotal * 0.1  # 10% tax example
        total = subtotal + tax
        
        if hasattr(tab, 'subtotal_label'):
            tab.subtotal_label.setText(f"Subtotal: ${subtotal:.2f}")
            tab.discount_label.setText(f"Discount: ${sum(item['discount'] for item in tab.cart_items):.2f}")
            tab.tax_label.setText(f"Tax: ${tax:.2f}")
            tab.total_label.setText(f"TOTAL: ${total:.2f}")
    
    def update_quantity(self, tab, row, quantity):
        """Update item quantity in cart"""
        if 0 <= row < len(tab.cart_items):
            tab.cart_items[row]['quantity'] = quantity
            self.update_cart_display(tab)
    
    def update_discount(self, tab, row, discount):
        """Update item discount in cart"""
        if 0 <= row < len(tab.cart_items):
            tab.cart_items[row]['discount'] = discount
            self.update_cart_display(tab)
    
    def remove_from_cart(self, tab, row):
        """Remove item from cart"""
        if 0 <= row < len(tab.cart_items):
            tab.cart_items.pop(row)
            self.update_cart_display(tab)
    
    def clear_cart(self):
        """Clear current cart"""
        current_tab = self.sale_tabs.currentWidget()
        if current_tab and hasattr(current_tab, 'cart_items'):
            current_tab.cart_items.clear()
            self.update_cart_display(current_tab)
            current_tab.barcode_input.clear()
            current_tab.barcode_input.setFocus()
    
    def open_manual_add_dialog(self):
        """Open dialog to manually add product"""
        current_tab = self.sale_tabs.currentWidget()
        if not current_tab:
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("➕ Add Product Manually")
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        title = QLabel("Add Product Manually")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        # Product search
        self.product_search = QLineEdit()
        self.product_search.setPlaceholderText("Search product by name or code...")
        self.product_search.setMinimumHeight(35)
        self.product_search.textChanged.connect(self.search_products)
        
        # Product list
        self.product_list = QListWidget()
        self.product_list.setMinimumHeight(150)
        self.product_list.itemDoubleClicked.connect(lambda item: self.select_product_for_cart(item, dialog, current_tab))
        
        # Quantity
        self.manual_qty = QSpinBox()
        self.manual_qty.setMinimum(1)
        self.manual_qty.setMaximum(999)
        self.manual_qty.setValue(1)
        self.manual_qty.setMinimumHeight(35)
        
        form_layout.addRow("Search:", self.product_search)
        form_layout.addRow("Products:", self.product_list)
        form_layout.addRow("Quantity:", self.manual_qty)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Add to Cart")
        add_btn.clicked.connect(lambda: self.add_selected_to_cart(dialog, current_tab))
        
        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(add_btn)
        
        layout.addLayout(button_layout)
        
        # Load initial products
        self.search_products()
        
        dialog.exec()
    
    def search_products(self):
        """Search products for manual add"""
        search_term = self.product_search.text().strip()
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            if search_term:
                cursor.execute("""
                    SELECT product_id, name_en, barcode, product_code, selling_price, current_stock
                    FROM products 
                    WHERE (name_en LIKE ? OR product_code LIKE ? OR barcode LIKE ?)
                    AND is_active = 1 AND current_stock > 0
                    LIMIT 20
                """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
            else:
                cursor.execute("""
                    SELECT product_id, name_en, barcode, product_code, selling_price, current_stock
                    FROM products 
                    WHERE is_active = 1 AND current_stock > 0
                    ORDER BY name_en
                    LIMIT 20
                """)
            
            self.product_list.clear()
            
            for row in cursor.fetchall():
                item_text = f"{row['name_en']} - ${row['selling_price']:.2f} (Stock: {row['current_stock']})"
                item = QListWidgetItem(item_text)
                item.setData(Qt.ItemDataRole.UserRole, dict(row))
                self.product_list.addItem(item)
            
            conn.close()
            
        except Exception as e:
            print(f"Error searching products: {e}")
    
    def select_product_for_cart(self, item, dialog, tab):
        """Select product from list and add to cart"""
        product_data = item.data(Qt.ItemDataRole.UserRole)
        if product_data:
            cart_item = {
                'product_id': product_data['product_id'],
                'name': product_data['name_en'],
                'barcode': product_data['barcode'] or product_data['product_code'],
                'price': float(product_data['selling_price']),
                'quantity': self.manual_qty.value(),
                'max_quantity': product_data['current_stock'],
                'discount': 0
            }
            
            # Check if already in cart
            existing_item = None
            for item in tab.cart_items:
                if item['product_id'] == product_data['product_id']:
                    existing_item = item
                    break
            
            if existing_item:
                if existing_item['quantity'] + self.manual_qty.value() <= product_data['current_stock']:
                    existing_item['quantity'] += self.manual_qty.value()
                else:
                    QMessageBox.warning(self, "Insufficient Stock", 
                                      f"Only {product_data['current_stock']} units available!")
                    return
            else:
                tab.cart_items.append(cart_item)
            
            self.update_cart_display(tab)
            dialog.accept()
            tab.barcode_input.setFocus()
    
    def add_selected_to_cart(self, dialog, tab):
        """Add selected product to cart"""
        selected_items = self.product_list.selectedItems()
        if selected_items:
            self.select_product_for_cart(selected_items[0], dialog, tab)
        else:
            QMessageBox.warning(self, "No Selection", "Please select a product first")
    
    def open_sell_loan_form(self):
        """Open form for selling by loan"""
        dialog = QDialog(self)
        dialog.setWindowTitle("💳 Sell by Loan")
        dialog.setFixedSize(600, 500)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        title = QLabel("Sell Products by Loan")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #3498db;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Customer name
        customer_layout = QHBoxLayout()
        customer_layout.addWidget(QLabel("Customer Name:"))
        
        self.loan_customer_input = QLineEdit()
        self.loan_customer_input.setPlaceholderText("Enter customer name")
        self.loan_customer_input.setMinimumHeight(35)
        
        customer_layout.addWidget(self.loan_customer_input, 1)
        layout.addLayout(customer_layout)
        
        # Barcode input for loan sale
        barcode_layout = QHBoxLayout()
        barcode_layout.addWidget(QLabel("Scan Barcode:"))
        
        self.loan_barcode_input = QLineEdit()
        self.loan_barcode_input.setPlaceholderText("Scan barcode for loan sale")
        self.loan_barcode_input.setMinimumHeight(40)
        self.loan_barcode_input.setStyleSheet("""
            QLineEdit {
                font-size: 16px;
                padding: 8px;
                border: 2px solid #3498db;
                border-radius: 5px;
            }
        """)
        self.loan_barcode_input.returnPressed.connect(self.process_loan_barcode)
        
        # Connect for auto-scan
        self.loan_barcode_input.textChanged.connect(self.on_loan_barcode_changed)
        
        barcode_layout.addWidget(self.loan_barcode_input, 1)
        layout.addLayout(barcode_layout)
        
        # Loan cart table
        self.loan_cart_table = QTableWidget()
        self.loan_cart_table.setColumnCount(5)
        self.loan_cart_table.setHorizontalHeaderLabels([
            "Product", "Barcode", "Price", "Quantity", "Total"
        ])
        
        self.loan_cart_table.setColumnWidth(0, 200)
        self.loan_cart_table.setColumnWidth(1, 120)
        self.loan_cart_table.setColumnWidth(2, 80)
        self.loan_cart_table.setColumnWidth(3, 80)
        self.loan_cart_table.setColumnWidth(4, 100)
        
        self.loan_cart_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.loan_cart_table)
        
        # Loan cart items storage
        dialog.loan_cart_items = []
        
        # Loan summary
        loan_summary = QWidget()
        loan_summary.setStyleSheet("background-color: #f8f9fa; padding: 15px; border-radius: 5px;")
        
        loan_summary_layout = QHBoxLayout(loan_summary)
        
        self.loan_total_label = QLabel("Loan Amount: $0.00")
        self.loan_total_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #3498db;")
        
        loan_summary_layout.addWidget(self.loan_total_label)
        loan_summary_layout.addStretch()
        
        layout.addWidget(loan_summary)
        
        # Sell without barcode in loan form
        without_barcode_btn = QPushButton("📝 Add Item Without Barcode")
        without_barcode_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        without_barcode_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        without_barcode_btn.clicked.connect(lambda: self.add_without_barcode_to_loan(dialog))
        layout.addWidget(without_barcode_btn)
        
        # Date and time (auto-filled)
        datetime_layout = QHBoxLayout()
        datetime_layout.addWidget(QLabel("Loan Date:"))
        
        self.loan_date_input = QDateEdit()
        self.loan_date_input.setDate(QDate.currentDate())
        self.loan_date_input.setCalendarPopup(True)
        self.loan_date_input.setMinimumHeight(35)
        
        self.loan_time_input = QTimeEdit()
        self.loan_time_input.setTime(QTime.currentTime())
        self.loan_time_input.setMinimumHeight(35)
        
        datetime_layout.addWidget(self.loan_date_input)
        datetime_layout.addWidget(QLabel("Time:"))
        datetime_layout.addWidget(self.loan_time_input)
        datetime_layout.addStretch()
        
        layout.addLayout(datetime_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        create_loan_btn = QPushButton("💳 Create Loan Sale")
        create_loan_btn.setMinimumHeight(45)
        create_loan_btn.setStyleSheet("""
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
        create_loan_btn.clicked.connect(lambda: self.create_loan_sale(dialog))
        
        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(create_loan_btn)
        
        layout.addLayout(button_layout)
        
        # Set focus to barcode input
        QTimer.singleShot(100, self.loan_barcode_input.setFocus)
        
        dialog.exec()
    
    def on_loan_barcode_changed(self, text):
        """Handle loan barcode auto-scan"""
        if text:
            self.barcode_timer.start(250)
    
    def process_loan_barcode(self):
        """Process barcode in loan form"""
        barcode = self.loan_barcode_input.text().strip()
        if not barcode:
            return
        
        dialog = self.sender().parent().parent()  # Get the dialog
        if not hasattr(dialog, 'loan_cart_items'):
            return
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM products 
                WHERE (barcode = ? OR product_code = ?) 
                AND is_active = 1 AND current_stock > 0
            """, (barcode, barcode))
            
            product = cursor.fetchone()
            
            if not product:
                QMessageBox.warning(self, "Product Not Found", 
                                  f"Product with barcode '{barcode}' not found or out of stock.")
                self.loan_barcode_input.clear()
                return
            
            # Add to loan cart
            loan_item = {
                'product_id': product['product_id'],
                'name': product['name_en'],
                'barcode': product['barcode'] or product['product_code'],
                'price': float(product['selling_price']),
                'quantity': 1
            }
            
            # Check if already in cart
            existing_item = None
            for item in dialog.loan_cart_items:
                if item['product_id'] == product['product_id']:
                    existing_item = item
                    break
            
            if existing_item:
                existing_item['quantity'] += 1
            else:
                dialog.loan_cart_items.append(loan_item)
            
            # Update loan cart display
            self.update_loan_cart_display(dialog)
            
            # Clear barcode input
            self.loan_barcode_input.clear()
            self.loan_barcode_input.setFocus()
            
            conn.close()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to process barcode: {str(e)}")
    
    def update_loan_cart_display(self, dialog):
        """Update loan cart display"""
        if not hasattr(dialog, 'loan_cart_items') or not hasattr(dialog, 'loan_cart_table'):
            return
        
        table = dialog.loan_cart_table
        table.setRowCount(len(dialog.loan_cart_items))
        
        total = 0
        
        for row, item in enumerate(dialog.loan_cart_items):
            table.setItem(row, 0, QTableWidgetItem(item['name']))
            table.setItem(row, 1, QTableWidgetItem(item['barcode']))
            table.setItem(row, 2, QTableWidgetItem(f"${item['price']:.2f}"))
            table.setItem(row, 3, QTableWidgetItem(str(item['quantity'])))
            
            item_total = item['price'] * item['quantity']
            table.setItem(row, 4, QTableWidgetItem(f"${item_total:.2f}"))
            
            total += item_total
        
        # Update total label
        if hasattr(dialog, 'loan_total_label'):
            dialog.loan_total_label.setText(f"Loan Amount: ${total:.2f}")
    
    def add_without_barcode_to_loan(self, dialog):
        """Add item without barcode to loan cart"""
        sub_dialog = QDialog(self)
        sub_dialog.setWindowTitle("📝 Add Item Without Barcode")
        sub_dialog.setFixedSize(400, 250)
        
        layout = QVBoxLayout(sub_dialog)
        layout.setSpacing(15)
        
        title = QLabel("Add Item Details")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        # Item name (optional)
        self.manual_item_name = QLineEdit()
        self.manual_item_name.setPlaceholderText("Item name (optional)")
        self.manual_item_name.setMinimumHeight(35)
        
        # Amount (required)
        self.manual_item_amount = QDoubleSpinBox()
        self.manual_item_amount.setPrefix("$ ")
        self.manual_item_amount.setMinimum(0.01)
        self.manual_item_amount.setMaximum(99999)
        self.manual_item_amount.setValue(0)
        self.manual_item_amount.setDecimals(2)
        self.manual_item_amount.setMinimumHeight(35)
        
        # Quantity
        self.manual_item_qty = QSpinBox()
        self.manual_item_qty.setMinimum(1)
        self.manual_item_qty.setMaximum(999)
        self.manual_item_qty.setValue(1)
        self.manual_item_qty.setMinimumHeight(35)
        
        form_layout.addRow("Item Name:", self.manual_item_name)
        form_layout.addRow("Price:", self.manual_item_amount)
        form_layout.addRow("Quantity:", self.manual_item_qty)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Add to Loan")
        add_btn.clicked.connect(lambda: self.add_manual_item_to_loan(dialog, sub_dialog))
        
        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.clicked.connect(sub_dialog.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(add_btn)
        
        layout.addLayout(button_layout)
        
        sub_dialog.exec()
    
    def add_manual_item_to_loan(self, dialog, sub_dialog):
        """Add manual item to loan cart"""
        item_name = self.manual_item_name.text().strip() or "Unnamed Item"
        amount = self.manual_item_amount.value()
        quantity = self.manual_item_qty.value()
        
        if amount <= 0:
            QMessageBox.warning(self, "Error", "Please enter a valid amount")
            return
        
        manual_item = {
            'product_id': None,
            'name': item_name,
            'barcode': 'MANUAL',
            'price': amount,
            'quantity': quantity
        }
        
        dialog.loan_cart_items.append(manual_item)
        self.update_loan_cart_display(dialog)
        
        sub_dialog.accept()
        self.loan_barcode_input.setFocus()
    
    def create_loan_sale(self, dialog):
        """Create loan sale and send to loans section"""
        customer_name = self.loan_customer_input.text().strip()
        
        if not customer_name:
            QMessageBox.warning(self, "Error", "Please enter customer name")
            self.loan_customer_input.setFocus()
            return
        
        if not dialog.loan_cart_items:
            QMessageBox.warning(self, "Error", "Please add items to the loan")
            self.loan_barcode_input.setFocus()
            return
        
        # Calculate total
        total = sum(item['price'] * item['quantity'] for item in dialog.loan_cart_items)
        
        try:
            # Generate invoice number
            conn = self.db.connect()
            cursor = conn.cursor()
            
            cursor.execute("SELECT next_invoice_number FROM shop_settings LIMIT 1")
            next_num = cursor.fetchone()[0]
            invoice_number = f"INV{next_num:06d}"
            
            # Create sale record (if needed)
            # For now, just create loan record
            
            # Create loan in database
            loan_data = {
                'loan_number': f"SL{next_num:06d}",
                'loan_type': 'sales',
                'borrower_name': customer_name,
                'invoice_number': invoice_number,
                'amount': total,
                'loan_date': self.loan_date_input.date().toString("yyyy-MM-dd"),
                'status': 'active'
            }
            
            columns = ', '.join(loan_data.keys())
            placeholders = ', '.join(['?' for _ in loan_data])
            
            cursor.execute(
                f"INSERT INTO loans ({columns}) VALUES ({placeholders})",
                tuple(loan_data.values())
            )
            
            # Update inventory for barcode items
            for item in dialog.loan_cart_items:
                if item['product_id']:
                    cursor.execute("""
                        UPDATE products 
                        SET current_stock = current_stock - ? 
                        WHERE product_id = ?
                    """, (item['quantity'], item['product_id']))
            
            # Update invoice number
            cursor.execute("UPDATE shop_settings SET next_invoice_number = next_invoice_number + 1")
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", 
                                  f"Loan sale created successfully!\n\n"
                                  f"Customer: {customer_name}\n"
                                  f"Amount: ${total:.2f}\n"
                                  f"Sent to Loans section")
            
            # Create a sale tab for record
            self.create_new_sale_tab(customer_name, is_loan=True)
            
            # Send to loans section (if accessible)
            self.send_to_loans_section(invoice_number, customer_name, total)
            
            dialog.accept()
            
            # Refresh stats
            self.load_sales_stats()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create loan sale: {str(e)}")
    
    def send_to_loans_section(self, invoice_number, customer_name, amount):
        """Send loan sale to loans section"""
        try:
            # Try to access loans page through main window
            main_window = self.parent().parent().parent()  # Adjust based on your hierarchy
            if hasattr(main_window, 'pages') and 'loans' in main_window.pages:
                loans_page = main_window.pages['loans']
                if hasattr(loans_page, 'add_sales_loan'):
                    loans_page.add_sales_loan(invoice_number, None, customer_name, amount)
        except:
            pass  # Silently fail if loans section not accessible
    
    def open_sell_without_barcode_form(self):
        """Open form for selling without barcode"""
        dialog = QDialog(self)
        dialog.setWindowTitle("📝 Sell Without Barcode")
        dialog.setFixedSize(500, 400)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        title = QLabel("Sell Item Without Barcode")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #f39c12;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        # Item name (optional)
        self.nobarcode_name = QLineEdit()
        self.nobarcode_name.setPlaceholderText("Item name or description (optional)")
        self.nobarcode_name.setMinimumHeight(35)
        
        # Amount (required)
        self.nobarcode_amount = QDoubleSpinBox()
        self.nobarcode_amount.setPrefix("$ ")
        self.nobarcode_amount.setMinimum(0.01)
        self.nobarcode_amount.setMaximum(99999)
        self.nobarcode_amount.setValue(0)
        self.nobarcode_amount.setDecimals(2)
        self.nobarcode_amount.setMinimumHeight(35)
        
        # Quantity
        self.nobarcode_qty = QSpinBox()
        self.nobarcode_qty.setMinimum(1)
        self.nobarcode_qty.setMaximum(999)
        self.nobarcode_qty.setValue(1)
        self.nobarcode_qty.setMinimumHeight(35)
        
        # Customer
        self.nobarcode_customer = QLineEdit()
        self.nobarcode_customer.setPlaceholderText("Customer name (optional)")
        self.nobarcode_customer.setMinimumHeight(35)
        
        form_layout.addRow("Item Name:", self.nobarcode_name)
        form_layout.addRow("Price:", self.nobarcode_amount)
        form_layout.addRow("Quantity:", self.nobarcode_qty)
        form_layout.addRow("Customer:", self.nobarcode_customer)
        
        layout.addLayout(form_layout)
        
        # Summary
        summary_widget = QWidget()
        summary_widget.setStyleSheet("background-color: #f8f9fa; padding: 15px; border-radius: 5px;")
        
        summary_layout = QVBoxLayout(summary_widget)
        
        self.nobarcode_total_label = QLabel("Total: $0.00")
        self.nobarcode_total_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #27ae60;")
        
        summary_layout.addWidget(self.nobarcode_total_label)
        layout.addWidget(summary_widget)
        
        # Connect amount/quantity changes to update total
        self.nobarcode_amount.valueChanged.connect(self.update_nobarcode_total)
        self.nobarcode_qty.valueChanged.connect(self.update_nobarcode_total)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        create_sale_btn = QPushButton("💰 Create Sale")
        create_sale_btn.setMinimumHeight(45)
        create_sale_btn.setStyleSheet("""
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
        create_sale_btn.clicked.connect(lambda: self.create_nobarcode_sale(dialog))
        
        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(create_sale_btn)
        
        layout.addLayout(button_layout)
        
        # Set focus to amount field
        QTimer.singleShot(100, self.nobarcode_amount.setFocus)
        
        dialog.exec()
    
    def update_nobarcode_total(self):
        """Update total for no-barcode sale"""
        total = self.nobarcode_amount.value() * self.nobarcode_qty.value()
        self.nobarcode_total_label.setText(f"Total: ${total:.2f}")
    
    def create_nobarcode_sale(self, dialog):
        """Create sale without barcode"""
        amount = self.nobarcode_amount.value()
        
        if amount <= 0:
            QMessageBox.warning(self, "Error", "Please enter a valid amount")
            self.nobarcode_amount.setFocus()
            return
        
        item_name = self.nobarcode_name.text().strip() or "Unnamed Item"
        customer_name = self.nobarcode_customer.text().strip() or "Walk-in Customer"
        quantity = self.nobarcode_qty.value()
        total = amount * quantity
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Generate invoice number
            cursor.execute("SELECT next_invoice_number FROM shop_settings LIMIT 1")
            next_num = cursor.fetchone()[0]
            invoice_number = f"INV{next_num:06d}"
            
            # Create sale record
            sale_data = {
                'invoice_number': invoice_number,
                'sale_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'total_amount': total,
                'grand_total': total,
                'payment_method': 'cash',
                'status': 'completed',
                'seller_id': 1,  # Current user
                'notes': f"Manual sale: {item_name} x{quantity}"
            }
            
            columns = ', '.join(sale_data.keys())
            placeholders = ', '.join(['?' for _ in sale_data])
            
            cursor.execute(
                f"INSERT INTO sales ({columns}) VALUES ({placeholders})",
                tuple(sale_data.values())
            )
            
            # Update invoice number
            cursor.execute("UPDATE shop_settings SET next_invoice_number = next_invoice_number + 1")
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", 
                                  f"Sale created successfully!\n\n"
                                  f"Invoice: {invoice_number}\n"
                                  f"Item: {item_name}\n"
                                  f"Total: ${total:.2f}")
            
            dialog.accept()
            
            # Refresh stats
            self.load_sales_stats()
            
            # Create a sale tab for this transaction
            self.create_new_sale_tab(customer_name)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create sale: {str(e)}")
    
    def complete_sale(self, is_loan=False):
        """Complete the sale transaction"""
        current_tab = self.sale_tabs.currentWidget()
        if not current_tab or not hasattr(current_tab, 'cart_items'):
            return
        
        if not current_tab.cart_items:
            QMessageBox.warning(self, "Empty Cart", "Cart is empty. Add items before completing sale.")
            return
        
        # Get customer
        customer_id = None
        customer_name = "Walk-in Customer"
        
        if hasattr(current_tab, 'customer_combo'):
            customer_id = current_tab.customer_combo.currentData()
            customer_name = current_tab.customer_combo.currentText()
        
        # Calculate totals
        subtotal = sum(item['price'] * item['quantity'] - item['discount'] for item in current_tab.cart_items)
        tax = subtotal * 0.1  # Example 10% tax
        total = subtotal + tax
        
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Generate invoice number
            cursor.execute("SELECT next_invoice_number FROM shop_settings LIMIT 1")
            next_num = cursor.fetchone()[0]
            invoice_number = f"INV{next_num:06d}"
            
            # Create sale record
            sale_data = {
                'invoice_number': invoice_number,
                'customer_id': customer_id,
                'sale_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'total_amount': subtotal,
                'discount_amount': sum(item['discount'] for item in current_tab.cart_items),
                'tax_amount': tax,
                'grand_total': total,
                'payment_method': 'cash' if not is_loan else 'credit',
                'status': 'completed',
                'seller_id': 1  # Current user
            }
            
            columns = ', '.join(sale_data.keys())
            placeholders = ', '.join(['?' for _ in sale_data])
            
            cursor.execute(
                f"INSERT INTO sales ({columns}) VALUES ({placeholders})",
                tuple(sale_data.values())
            )
            
            sale_id = cursor.lastrowid
            
            # Create sale items and update inventory
            for item in current_tab.cart_items:
                # Sale item
                item_data = {
                    'sale_id': sale_id,
                    'product_id': item['product_id'],
                    'quantity': item['quantity'],
                    'unit_price': item['price'],
                    'discount_amount': item['discount'],
                    'total_price': (item['price'] * item['quantity']) - item['discount']
                }
                
                item_columns = ', '.join(item_data.keys())
                item_placeholders = ', '.join(['?' for _ in item_data])
                
                cursor.execute(
                    f"INSERT INTO sale_items ({item_columns}) VALUES ({item_placeholders})",
                    tuple(item_data.values())
                )
                
                # Update inventory
                if item['product_id']:
                    cursor.execute("""
                        UPDATE products 
                        SET current_stock = current_stock - ? 
                        WHERE product_id = ?
                    """, (item['quantity'], item['product_id']))
            
            # If it's a loan sale, also create loan record
            if is_loan:
                loan_data = {
                    'loan_number': f"SL{next_num:06d}",
                    'loan_type': 'sales',
                    'borrower_name': customer_name,
                    'customer_id': customer_id,
                    'invoice_number': invoice_number,
                    'amount': total,
                    'loan_date': datetime.now().strftime("%Y-%m-%d"),
                    'status': 'active'
                }
                
                loan_columns = ', '.join(loan_data.keys())
                loan_placeholders = ', '.join(['?' for _ in loan_data])
                
                cursor.execute(
                    f"INSERT INTO loans ({loan_columns}) VALUES ({loan_placeholders})",
                    tuple(loan_data.values())
                )
            
            # Update invoice number
            cursor.execute("UPDATE shop_settings SET next_invoice_number = next_invoice_number + 1")
            
            conn.commit()
            conn.close()
            
            # Show receipt
            receipt_msg = f"✅ Sale Completed Successfully!\n\n"
            receipt_msg += f"Invoice: {invoice_number}\n"
            receipt_msg += f"Customer: {customer_name}\n"
            receipt_msg += f"Items: {len(current_tab.cart_items)}\n"
            receipt_msg += f"Subtotal: ${subtotal:.2f}\n"
            receipt_msg += f"Tax: ${tax:.2f}\n"
            receipt_msg += f"TOTAL: ${total:.2f}\n\n"
            
            if is_loan:
                receipt_msg += f"⚠️ This is a LOAN sale. Sent to Loans section."
            
            QMessageBox.information(self, "Sale Completed", receipt_msg)
            
            # Clear cart and close tab
            current_tab_index = self.sale_tabs.indexOf(current_tab)
            if current_tab_index > 0:  # Don't close welcome tab
                self.sale_tabs.removeTab(current_tab_index)
            
            # Refresh stats
            self.load_sales_stats()
            
            # Send loan to loans section if applicable
            if is_loan:
                self.send_to_loans_section(invoice_number, customer_name, total)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to complete sale: {str(e)}")
    
    def close_sale_tab(self, index):
        """Close sale tab with confirmation"""
        if index == 0:  # Don't close welcome tab
            return
        
        current_tab = self.sale_tabs.widget(index)
        if current_tab and hasattr(current_tab, 'cart_items') and current_tab.cart_items:
            reply = QMessageBox.question(
                self, "Close Sale",
                "This sale has items in the cart. Are you sure you want to close it?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.No:
                return
        
        self.sale_tabs.removeTab(index)
        self.update_active_carts()
    
    def load_customers_into_combo(self):
        """Load customers into combo box"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Create customers table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_code VARCHAR(20) UNIQUE NOT NULL,
                    full_name VARCHAR(200) NOT NULL,
                    phone VARCHAR(20),
                    email VARCHAR(100),
                    address TEXT,
                    customer_type VARCHAR(20) DEFAULT 'regular',
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("SELECT customer_id, full_name FROM customers WHERE is_active = 1 ORDER BY full_name")
            
            for row in cursor.fetchall():
                self.customer_combo.addItem(row['full_name'], row['customer_id'])
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading customers: {e}")
    
    def load_sales_stats(self):
        """Load sales statistics"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Today's sales
            cursor.execute("""
                SELECT COUNT(*) as transactions, COALESCE(SUM(grand_total), 0) as total
                FROM sales 
                WHERE DATE(sale_date) = DATE('now') AND status = 'completed'
            """)
            today = cursor.fetchone()
            
            # Monthly sales
            cursor.execute("""
                SELECT COALESCE(SUM(grand_total), 0) as total
                FROM sales 
                WHERE strftime('%Y-%m', sale_date) = strftime('%Y-%m', 'now')
                AND status = 'completed'
            """)
            monthly = cursor.fetchone()
            
            self.today_sales_label.setText(f"Today's Sales: ${today['total']:,.2f}")
            self.today_transactions_label.setText(f"Today's Transactions: {today['transactions']}")
            self.monthly_sales_label.setText(f"Monthly Sales: ${monthly['total']:,.2f}")
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading sales stats: {e}")
    
    def update_active_carts(self):
        """Update active carts count"""
        active_carts = max(0, self.sale_tabs.count() - 1)  # Exclude welcome tab
        self.active_carts_label.setText(f"Active Carts: {active_carts}")
    
    def load_translations(self):
        """Load translations"""
        try:
            self.translations = self.db.get_translations(self.current_language)
            self.update_ui_texts()
        except:
            pass
    
    def update_ui_texts(self):
        """Update UI texts with translations"""
        self.title_label.setText(f"💰 {self.translations.get('sales', 'Sales Management')}")
        self.new_sale_btn.setText(f"🛒 {self.translations.get('new_sale', 'New Sale')}")
        self.sell_loan_btn.setText(f"💳 {self.translations.get('sell_loan', 'Sell by Loan')}")
        self.sell_without_barcode_btn.setText(f"📝 {self.translations.get('sell_without_barcode', 'Sell Without Barcode')}")
    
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