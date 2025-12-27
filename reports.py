# reports.py - Comprehensive Multilingual Reports System
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PyQt6.QtCharts import *
import sqlite3
import pandas as pd
import json
import os
from datetime import datetime, timedelta, date
from database import get_db
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np
from collections import defaultdict

class ReportsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.db = get_db()
        self.current_language = 'en'
        self.translations = {}
        self.report_data = {}
        self.parent_window = parent
        
        self.setup_ui()
        self.load_translations()
        
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        self.title_label = QLabel("📈 Reports & Analytics")
        self.title_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #2c3e50;")
        main_layout.addWidget(self.title_label)
        
        # Report type selector
        type_group = QWidget()
        type_layout = QHBoxLayout(type_group)
        type_layout.setSpacing(10)
        
        self.report_type_combo = QComboBox()
        self.report_type_combo.setMinimumHeight(40)
        self.report_type_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                font-size: 14px;
                border: 2px solid #3498db;
                border-radius: 5px;
                min-width: 200px;
            }
        """)
        self.report_type_combo.currentTextChanged.connect(self.on_report_type_changed)
        
        # Date selectors (hidden by default)
        self.date_selector_widget = QWidget()
        date_layout = QHBoxLayout(self.date_selector_widget)
        date_layout.setSpacing(10)
        
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addDays(-7))
        self.date_from.setCalendarPopup(True)
        self.date_from.setMaximumHeight(35)
        
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        self.date_to.setMaximumHeight(35)
        
        date_layout.addWidget(QLabel())
        date_layout.addWidget(self.date_from)
        date_layout.addWidget(QLabel())
        date_layout.addWidget(self.date_to)
        date_layout.addStretch()
        
        self.date_selector_widget.setVisible(False)
        
        # Generate button
        self.generate_btn = QPushButton("📊 Generate Report")
        self.generate_btn.setMinimumHeight(45)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 0 25px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        self.generate_btn.clicked.connect(self.generate_report)
        
        # Export button
        self.export_btn = QPushButton("📤 Export Report")
        self.export_btn.setMinimumHeight(45)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 0 25px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.export_btn.clicked.connect(self.export_report)
        
        type_layout.addWidget(QLabel())
        type_layout.addWidget(self.report_type_combo)
        type_layout.addWidget(self.date_selector_widget)
        type_layout.addStretch()
        type_layout.addWidget(self.export_btn)
        type_layout.addWidget(self.generate_btn)
        
        main_layout.addWidget(type_group)
        
        # Quick stats bar
        self.stats_bar = QWidget()
        stats_layout = QHBoxLayout(self.stats_bar)
        stats_layout.setSpacing(20)
        
        self.today_sales_label = self.create_stat_widget("", "$0.00", "#27ae60")
        self.weekly_sales_label = self.create_stat_widget("", "$0.00", "#3498db")
        self.monthly_sales_label = self.create_stat_widget("", "$0.00", "#9b59b6")
        self.active_loans_label = self.create_stat_widget("", "0", "#e74c3c")
        self.pending_payments_label = self.create_stat_widget("", "$0.00", "#f39c12")
        
        stats_layout.addWidget(self.today_sales_label)
        stats_layout.addWidget(self.weekly_sales_label)
        stats_layout.addWidget(self.monthly_sales_label)
        stats_layout.addWidget(self.active_loans_label)
        stats_layout.addWidget(self.pending_payments_label)
        stats_layout.addStretch()
        
        main_layout.addWidget(self.stats_bar)
        
        # Main content area (split into sections)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel: Key metrics and summary
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(15)
        
        # Summary card
        self.summary_card = self.create_summary_card()
        left_layout.addWidget(self.summary_card)
        
        # Top categories card
        self.categories_card = self.create_categories_card()
        left_layout.addWidget(self.categories_card)
        
        # Loans summary card
        self.loans_card = self.create_loans_card()
        left_layout.addWidget(self.loans_card)
        
        # Expenses summary card
        self.expenses_card = self.create_expenses_card()
        left_layout.addWidget(self.expenses_card)
        
        left_layout.addStretch()
        
        # Right panel: Detailed data and charts
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(15)
        
        # Sales details table
        self.sales_table = self.create_sales_table()
        right_layout.addWidget(self.sales_table)
        
        # Charts tab widget
        self.charts_tab = QTabWidget()
        self.charts_tab.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QTabBar::tab {
                padding: 8px 16px;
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
        """)
        
        # Create chart tabs
        self.sales_chart_tab = QWidget()
        self.loans_chart_tab = QWidget()
        self.categories_chart_tab = QWidget()
        self.expenses_chart_tab = QWidget()
        
        self.charts_tab.addTab(self.sales_chart_tab, "")
        self.charts_tab.addTab(self.loans_chart_tab, "")
        self.charts_tab.addTab(self.categories_chart_tab, "")
        self.charts_tab.addTab(self.expenses_chart_tab, "")
        
        right_layout.addWidget(self.charts_tab, 1)
        
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([400, 600])
        
        main_layout.addWidget(splitter, 1)
        
        self.setLayout(main_layout)
        
        # Load initial data
        self.load_quick_stats()
        self.generate_report()
    
    def create_stat_widget(self, title, value, color):
        """Create a statistics widget"""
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
    
    def create_summary_card(self):
        """Create summary card widget"""
        card = QGroupBox("")
        card.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(10)
        
        # Total sales
        self.total_sales_label = QLabel("")
        self.total_sales_label.setStyleSheet("font-size: 14px; color: #34495e;")
        
        # Net income (after deductions)
        self.net_income_label = QLabel("")
        self.net_income_label.setStyleSheet("font-size: 14px; color: #27ae60;")
        
        # Total transactions
        self.total_transactions_label = QLabel("")
        self.total_transactions_label.setStyleSheet("font-size: 14px; color: #3498db;")
        
        # Average transaction value
        self.avg_transaction_label = QLabel("")
        self.avg_transaction_label.setStyleSheet("font-size: 14px; color: #9b59b6;")
        
        # Expenses total
        self.expenses_total_label = QLabel("")
        self.expenses_total_label.setStyleSheet("font-size: 14px; color: #e74c3c;")
        
        # Loans given
        self.loans_given_label = QLabel("")
        self.loans_given_label.setStyleSheet("font-size: 14px; color: #f39c12;")
        
        # Profit margin
        self.profit_margin_label = QLabel("")
        self.profit_margin_label.setStyleSheet("font-size: 14px; color: #8e44ad;")
        
        layout.addWidget(self.total_sales_label)
        layout.addWidget(self.net_income_label)
        layout.addWidget(self.total_transactions_label)
        layout.addWidget(self.avg_transaction_label)
        layout.addWidget(self.expenses_total_label)
        layout.addWidget(self.loans_given_label)
        layout.addWidget(self.profit_margin_label)
        layout.addStretch()
        
        return card
    
    def create_categories_card(self):
        """Create categories performance card"""
        card = QGroupBox("")
        card.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #9b59b6;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(5)
        
        self.categories_list = QListWidget()
        self.categories_list.setStyleSheet("""
            QListWidget {
                border: none;
                background-color: transparent;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #eee;
            }
            QListWidget::item:selected {
                background-color: rgba(52, 152, 219, 0.1);
            }
        """)
        
        layout.addWidget(self.categories_list)
        
        return card
    
    def create_loans_card(self):
        """Create loans summary card"""
        card = QGroupBox("")
        card.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #f39c12;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(10)
        
        # Total loans given
        self.total_loans_given_label = QLabel("")
        self.total_loans_given_label.setStyleSheet("font-size: 13px; color: #f39c12;")
        
        # Total loans repaid
        self.total_loans_repaid_label = QLabel("")
        self.total_loans_repaid_label.setStyleSheet("font-size: 13px; color: #27ae60;")
        
        # Total received (loan payments received from others)
        self.total_received_label = QLabel("")
        self.total_received_label.setStyleSheet("font-size: 13px; color: #3498db;")
        
        # Total repaid to others
        self.total_repaid_others_label = QLabel("")
        self.total_repaid_others_label.setStyleSheet("font-size: 13px; color: #e74c3c;")
        
        # Net loan position
        self.net_loans_label = QLabel("")
        self.net_loans_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50;")
        
        # Loan recovery rate
        self.loan_recovery_label = QLabel("")
        self.loan_recovery_label.setStyleSheet("font-size: 13px; color: #8e44ad;")
        
        layout.addWidget(self.total_loans_given_label)
        layout.addWidget(self.total_loans_repaid_label)
        layout.addWidget(self.total_received_label)
        layout.addWidget(self.total_repaid_others_label)
        layout.addWidget(self.net_loans_label)
        layout.addWidget(self.loan_recovery_label)
        layout.addStretch()
        
        return card
    
    def create_expenses_card(self):
        """Create expenses summary card"""
        card = QGroupBox("")
        card.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid #e74c3c;
                border-radius: 10px;
                padding-top: 15px;
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(10)
        
        # Total expenses
        self.expenses_summary_label = QLabel("")
        self.expenses_summary_label.setStyleSheet("font-size: 14px; color: #e74c3c;")
        
        # Top expense categories
        self.top_expenses_label = QLabel("")
        self.top_expenses_label.setStyleSheet("font-size: 12px; color: #7f8c8d;")
        
        self.expenses_list = QListWidget()
        self.expenses_list.setMaximumHeight(150)
        self.expenses_list.setStyleSheet("""
            QListWidget {
                border: none;
                background-color: transparent;
                font-size: 12px;
            }
            QListWidget::item {
                padding: 5px;
            }
        """)
        
        layout.addWidget(self.expenses_summary_label)
        layout.addWidget(self.top_expenses_label)
        layout.addWidget(self.expenses_list)
        layout.addStretch()
        
        return card
    
    def create_sales_table(self):
        """Create sales details table"""
        table = QTableWidget()
        table.setColumnCount(8)
        
        # Column headers will be set by translations
        
        table.setColumnWidth(0, 100)
        table.setColumnWidth(1, 120)
        table.setColumnWidth(2, 150)
        table.setColumnWidth(3, 100)
        table.setColumnWidth(4, 100)
        table.setColumnWidth(5, 80)
        table.setColumnWidth(6, 100)
        table.setColumnWidth(7, 80)
        
        table.horizontalHeader().setStretchLastSection(True)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setStyleSheet("""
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
        
        return table
    
    def load_translations(self):
        """Load translations for current language"""
        try:
            self.translations = self.db.get_translations(self.current_language)
            self.update_ui_texts()
        except Exception as e:
            print(f"Error loading translations: {e}")
            # Default English translations
            self.translations = {
                'reports': 'Reports & Analytics',
                'daily_report': 'Daily Report',
                'weekly_report': 'Weekly Report',
                'monthly_report': 'Monthly Report',
                'yearly_report': 'Yearly Report',
                'custom_report': 'Custom Report',
                'generate_report': 'Generate Report',
                'export_report': 'Export Report',
                'from': 'From',
                'to': 'To',
                'todays_sales': "Today's Sales",
                'weekly_sales': 'Weekly Sales',
                'monthly_sales': 'Monthly Sales',
                'active_loans': 'Active Loans',
                'pending_payments': 'Pending Payments',
                'summary': 'Summary',
                'total_sales': 'Total Sales',
                'net_income': 'Net Income',
                'transactions': 'Transactions',
                'avg_transaction': 'Avg. Transaction',
                'expenses': 'Expenses',
                'loans_given': 'Loans Given',
                'profit_margin': 'Profit Margin',
                'top_categories': 'Top Categories',
                'loans_summary': 'Loans Summary',
                'total_given': 'Total Given',
                'total_repaid': 'Total Repaid',
                'total_received': 'Total Received',
                'total_repaid_others': 'Total Repaid to Others',
                'net_position': 'Net Position',
                'loan_recovery': 'Loan Recovery Rate',
                'expenses_summary': 'Expenses Summary',
                'top_expenses': 'Top Expenses',
                'sales_trend': 'Sales Trend',
                'loans_analysis': 'Loans Analysis',
                'category_performance': 'Category Performance',
                'expenses_analysis': 'Expenses Analysis',
                'date': 'Date',
                'invoice': 'Invoice #',
                'customer': 'Customer',
                'items': 'Items',
                'total': 'Total',
                'tax': 'Tax',
                'payment': 'Payment',
                'status': 'Status',
                'sales_comparison': 'Sales Comparison',
                'category_distribution': 'Category Distribution',
                'expense_distribution': 'Expense Distribution',
                'no_data': 'No data available'
            }
    
    def update_ui_texts(self):
        """Update UI texts with translations"""
        # Title
        self.title_label.setText(f"📈 {self.translations.get('reports', 'Reports & Analytics')}")
        
        # Report type combo
        self.report_type_combo.clear()
        self.report_type_combo.addItems([
            self.translations.get('daily_report', 'Daily Report'),
            self.translations.get('weekly_report', 'Weekly Report'),
            self.translations.get('monthly_report', 'Monthly Report'),
            self.translations.get('yearly_report', 'Yearly Report'),
            self.translations.get('custom_report', 'Custom Report')
        ])
        
        # Update date selector labels
        date_labels = self.date_selector_widget.findChildren(QLabel)
        if len(date_labels) >= 2:
            date_labels[0].setText(self.translations.get('from', 'From'))
            date_labels[1].setText(self.translations.get('to', 'To'))
        
        # Buttons
        self.generate_btn.setText(f"📊 {self.translations.get('generate_report', 'Generate Report')}")
        self.export_btn.setText(f"📤 {self.translations.get('export_report', 'Export Report')}")
        
        # Quick stats
        stats_widgets = [
            (self.today_sales_label, 'todays_sales'),
            (self.weekly_sales_label, 'weekly_sales'),
            (self.monthly_sales_label, 'monthly_sales'),
            (self.active_loans_label, 'active_loans'),
            (self.pending_payments_label, 'pending_payments')
        ]
        
        for widget, key in stats_widgets:
            title_label = widget.findChild(QLabel, "stat_title")
            if title_label:
                title_label.setText(self.translations.get(key, key.replace('_', ' ').title()))
        
        # Group boxes
        group_boxes = [
            (self.summary_card, 'summary'),
            (self.categories_card, 'top_categories'),
            (self.loans_card, 'loans_summary'),
            (self.expenses_card, 'expenses_summary')
        ]
        
        for group_box, key in group_boxes:
            if isinstance(group_box, QGroupBox):
                group_box.setTitle(self.translations.get(key, key.replace('_', ' ').title()))
        
        # Summary labels
        summary_labels = [
            (self.total_sales_label, 'total_sales'),
            (self.net_income_label, 'net_income'),
            (self.total_transactions_label, 'transactions'),
            (self.avg_transaction_label, 'avg_transaction'),
            (self.expenses_total_label, 'expenses'),
            (self.loans_given_label, 'loans_given'),
            (self.profit_margin_label, 'profit_margin')
        ]
        
        for label, key in summary_labels:
            current_text = label.text()
            if ':' in current_text:
                value_part = current_text.split(': ')[-1]
                label.setText(f"{self.translations.get(key, key.replace('_', ' ').title())}: {value_part}")
        
        # Loans labels
        loan_labels = [
            (self.total_loans_given_label, 'total_given'),
            (self.total_loans_repaid_label, 'total_repaid'),
            (self.total_received_label, 'total_received'),
            (self.total_repaid_others_label, 'total_repaid_others'),
            (self.net_loans_label, 'net_position'),
            (self.loan_recovery_label, 'loan_recovery')
        ]
        
        for label, key in loan_labels:
            current_text = label.text()
            if ':' in current_text:
                value_part = current_text.split(': ')[-1]
                label.setText(f"{self.translations.get(key, key.replace('_', ' ').title())}: {value_part}")
        
        # Expenses labels
        self.expenses_summary_label.setText(f"{self.translations.get('expenses', 'Expenses')}: $0.00")
        self.top_expenses_label.setText(f"{self.translations.get('top_expenses', 'Top Expenses')}:")
        
        # Chart tabs
        self.charts_tab.setTabText(0, f"📈 {self.translations.get('sales_trend', 'Sales Trend')}")
        self.charts_tab.setTabText(1, f"💳 {self.translations.get('loans_analysis', 'Loans Analysis')}")
        self.charts_tab.setTabText(2, f"📊 {self.translations.get('category_performance', 'Category Performance')}")
        self.charts_tab.setTabText(3, f"💸 {self.translations.get('expenses_analysis', 'Expenses Analysis')}")
        
        # Table headers
        headers = [
            self.translations.get('date', 'Date'),
            self.translations.get('invoice', 'Invoice #'),
            self.translations.get('customer', 'Customer'),
            self.translations.get('items', 'Items'),
            self.translations.get('total', 'Total'),
            self.translations.get('tax', 'Tax'),
            self.translations.get('payment', 'Payment'),
            self.translations.get('status', 'Status')
        ]
        
        self.sales_table.setHorizontalHeaderLabels(headers)
        
        # Type selector label
        type_labels = self.findChild(QWidget, "").findChildren(QLabel)
        if type_labels:
            type_labels[0].setText(f"{self.translations.get('report_type', 'Report Type')}:")
    
    def on_report_type_changed(self, report_type):
        """Handle report type change"""
        self.date_selector_widget.setVisible(report_type == self.translations.get('custom_report', 'Custom Report'))
    
    def load_quick_stats(self):
        """Load quick statistics"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Today's sales
            cursor.execute("""
                SELECT COALESCE(SUM(grand_total), 0) as total
                FROM sales 
                WHERE DATE(sale_date) = DATE('now') 
                AND status = 'completed'
            """)
            today_sales = cursor.fetchone()['total']
            
            # Weekly sales (last 7 days)
            cursor.execute("""
                SELECT COALESCE(SUM(grand_total), 0) as total
                FROM sales 
                WHERE DATE(sale_date) >= DATE('now', '-7 days')
                AND status = 'completed'
            """)
            weekly_sales = cursor.fetchone()['total']
            
            # Monthly sales
            cursor.execute("""
                SELECT COALESCE(SUM(grand_total), 0) as total
                FROM sales 
                WHERE strftime('%Y-%m', sale_date) = strftime('%Y-%m', 'now')
                AND status = 'completed'
            """)
            monthly_sales = cursor.fetchone()['total']
            
            # Active loans
            cursor.execute("""
                SELECT COUNT(*) as count, COALESCE(SUM(amount), 0) as total
                FROM loans 
                WHERE status = 'active'
            """)
            loans_result = cursor.fetchone()
            active_loans = loans_result['count']
            pending_amount = loans_result['total']
            
            # Update labels
            today_sales_widget = self.today_sales_label.findChild(QLabel, "stat_value")
            if today_sales_widget:
                today_sales_widget.setText(f"${today_sales:,.2f}")
            
            weekly_sales_widget = self.weekly_sales_label.findChild(QLabel, "stat_value")
            if weekly_sales_widget:
                weekly_sales_widget.setText(f"${weekly_sales:,.2f}")
            
            monthly_sales_widget = self.monthly_sales_label.findChild(QLabel, "stat_value")
            if monthly_sales_widget:
                monthly_sales_widget.setText(f"${monthly_sales:,.2f}")
            
            active_loans_widget = self.active_loans_label.findChild(QLabel, "stat_value")
            if active_loans_widget:
                active_loans_widget.setText(str(active_loans))
            
            pending_payments_widget = self.pending_payments_label.findChild(QLabel, "stat_value")
            if pending_payments_widget:
                pending_payments_widget.setText(f"${pending_amount:,.2f}")
            
            conn.close()
            
        except Exception as e:
            print(f"Error loading quick stats: {e}")
    
    def generate_report(self):
        """Generate report based on selected type"""
        report_type = self.report_type_combo.currentText()
        
        if report_type == self.translations.get('daily_report', 'Daily Report'):
            self.generate_daily_report()
        elif report_type == self.translations.get('weekly_report', 'Weekly Report'):
            self.generate_weekly_report()
        elif report_type == self.translations.get('monthly_report', 'Monthly Report'):
            self.generate_monthly_report()
        elif report_type == self.translations.get('yearly_report', 'Yearly Report'):
            self.generate_yearly_report()
        elif report_type == self.translations.get('custom_report', 'Custom Report'):
            self.generate_custom_report()
        
        # Update charts
        self.update_charts()
    
    def generate_daily_report(self):
        """Generate daily report for today"""
        today = date.today().strftime("%Y-%m-%d")
        self.load_report_data(today, today)
    
    def generate_weekly_report(self):
        """Generate weekly report for last 7 days"""
        end_date = date.today()
        start_date = end_date - timedelta(days=6)
        self.load_report_data(start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
    
    def generate_monthly_report(self):
        """Generate monthly report for current month"""
        today = date.today()
        start_date = date(today.year, today.month, 1)
        end_date = today
        self.load_report_data(start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
    
    def generate_yearly_report(self):
        """Generate yearly report for current year"""
        today = date.today()
        start_date = date(today.year, 1, 1)
        end_date = today
        self.load_report_data(start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
    
    def generate_custom_report(self):
        """Generate custom report for selected date range"""
        start_date = self.date_from.date().toString("yyyy-MM-dd")
        end_date = self.date_to.date().toString("yyyy-MM-dd")
        self.load_report_data(start_date, end_date)
    
    def load_report_data(self, start_date, end_date):
        """Load report data for given date range"""
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Get sales data
            cursor.execute("""
                SELECT 
                    s.sale_id,
                    s.invoice_number,
                    s.sale_date,
                    COALESCE(c.full_name, 'Walk-in') as customer_name,
                    s.total_amount,
                    s.tax_amount,
                    s.discount_amount,
                    s.grand_total,
                    s.payment_method,
                    s.status,
                    COUNT(si.sale_item_id) as item_count
                FROM sales s
                LEFT JOIN customers c ON s.customer_id = c.customer_id
                LEFT JOIN sale_items si ON s.sale_id = si.sale_id
                WHERE DATE(s.sale_date) BETWEEN ? AND ?
                AND s.status = 'completed'
                GROUP BY s.sale_id
                ORDER BY s.sale_date DESC
            """, (start_date, end_date))
            
            sales_data = [dict(row) for row in cursor.fetchall()]
            
            # Get category sales data (with multilingual support)
            cursor.execute("""
                SELECT 
                    COALESCE(cat.name_en, cat.name_ku, cat.name_ar, 'Uncategorized') as category_name,
                    cat.category_id,
                    COUNT(si.sale_item_id) as items_sold,
                    SUM(si.total_price) as total_sales
                FROM sale_items si
                JOIN products p ON si.product_id = p.product_id
                LEFT JOIN categories cat ON p.category_id = cat.category_id
                JOIN sales s ON si.sale_id = s.sale_id
                WHERE DATE(s.sale_date) BETWEEN ? AND ?
                AND s.status = 'completed'
                GROUP BY cat.category_id
                ORDER BY total_sales DESC
            """, (start_date, end_date))
            
            category_data = [dict(row) for row in cursor.fetchall()]
            
            # Get loan data
            cursor.execute("""
                SELECT 
                    loan_type,
                    status,
                    SUM(amount) as total_amount,
                    COUNT(*) as count
                FROM loans
                WHERE DATE(loan_date) BETWEEN ? AND ?
                GROUP BY loan_type, status
            """, (start_date, end_date))
            
            loan_data = [dict(row) for row in cursor.fetchall()]
            
            # Get expenses data
            cursor.execute("""
                SELECT 
                    expense_category,
                    SUM(amount) as total_amount,
                    COUNT(*) as count
                FROM expenses
                WHERE DATE(expense_date) BETWEEN ? AND ?
                GROUP BY expense_category
                ORDER BY total_amount DESC
            """, (start_date, end_date))
            
            expenses_data = [dict(row) for row in cursor.fetchall()]
            
            # Get yesterday's data for comparison
            yesterday = (datetime.strptime(start_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
            cursor.execute("""
                SELECT COALESCE(SUM(grand_total), 0) as total
                FROM sales
                WHERE DATE(sale_date) = ?
                AND status = 'completed'
            """, (yesterday,))
            
            yesterday_sales = cursor.fetchone()['total']
            
            # Get previous period for comparison
            period_days = (datetime.strptime(end_date, "%Y-%m-%d") - datetime.strptime(start_date, "%Y-%m-%d")).days + 1
            prev_start = (datetime.strptime(start_date, "%Y-%m-%d") - timedelta(days=period_days)).strftime("%Y-%m-%d")
            prev_end = (datetime.strptime(start_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
            
            cursor.execute("""
                SELECT COALESCE(SUM(grand_total), 0) as total
                FROM sales
                WHERE DATE(sale_date) BETWEEN ? AND ?
                AND status = 'completed'
            """, (prev_start, prev_end))
            
            previous_period_sales = cursor.fetchone()['total']
            
            conn.close()
            
            # Store data
            self.report_data = {
                'start_date': start_date,
                'end_date': end_date,
                'sales': sales_data,
                'categories': category_data,
                'loans': loan_data,
                'expenses': expenses_data,
                'yesterday_sales': yesterday_sales,
                'previous_period_sales': previous_period_sales,
                'period_days': period_days
            }
            
            # Update UI
            self.update_report_ui()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load report data: {str(e)}")
    
    def update_report_ui(self):
        """Update UI with report data"""
        if not self.report_data:
            return
        
        sales_data = self.report_data.get('sales', [])
        category_data = self.report_data.get('categories', [])
        loan_data = self.report_data.get('loans', [])
        expenses_data = self.report_data.get('expenses', [])
        
        # Calculate totals
        total_sales = sum(sale['grand_total'] for sale in sales_data)
        total_transactions = len(sales_data)
        avg_transaction = total_sales / total_transactions if total_transactions > 0 else 0
        
        # Calculate loan totals
        loans_given = sum(loan['total_amount'] for loan in loan_data if loan['loan_type'] == 'given')
        loans_repaid = sum(loan['total_amount'] for loan in loan_data if loan['loan_type'] == 'repayment' and loan['status'] == 'completed')
        loans_received = sum(loan['total_amount'] for loan in loan_data if loan['loan_type'] == 'received')
        loans_paid_to_others = sum(loan['total_amount'] for loan in loan_data if loan['loan_type'] == 'repayment' and loan['status'] == 'paid')
        
        # Calculate expenses total
        total_expenses = sum(expense['total_amount'] for expense in expenses_data)
        
        # Calculate net income (sales - expenses - loans given + loans repaid)
        net_income = total_sales - total_expenses - loans_given + loans_repaid
        
        # Calculate profit margin
        profit_margin = (net_income / total_sales * 100) if total_sales > 0 else 0
        
        # Calculate loan recovery rate
        loan_recovery_rate = (loans_repaid / loans_given * 100) if loans_given > 0 else 0
        
        # Update summary card with translations
        self.total_sales_label.setText(f"{self.translations.get('total_sales', 'Total Sales')}: ${total_sales:,.2f}")
        self.net_income_label.setText(f"{self.translations.get('net_income', 'Net Income')}: ${net_income:,.2f}")
        self.total_transactions_label.setText(f"{self.translations.get('transactions', 'Transactions')}: {total_transactions}")
        self.avg_transaction_label.setText(f"{self.translations.get('avg_transaction', 'Avg. Transaction')}: ${avg_transaction:,.2f}")
        self.expenses_total_label.setText(f"{self.translations.get('expenses', 'Expenses')}: ${total_expenses:,.2f}")
        self.loans_given_label.setText(f"{self.translations.get('loans_given', 'Loans Given')}: ${loans_given:,.2f}")
        self.profit_margin_label.setText(f"{self.translations.get('profit_margin', 'Profit Margin')}: {profit_margin:.1f}%")
        
        # Update categories card
        self.categories_list.clear()
        for category in category_data[:10]:  # Top 10 categories
            item_text = f"{category['category_name']}: ${category['total_sales']:,.2f} ({category['items_sold']} {self.translations.get('items', 'items')})"
            item = QListWidgetItem(item_text)
            self.categories_list.addItem(item)
        
        if not category_data:
            no_data_item = QListWidgetItem(self.translations.get('no_data', 'No data available'))
            self.categories_list.addItem(no_data_item)
        
        # Update loans card with translations
        self.total_loans_given_label.setText(f"{self.translations.get('total_given', 'Total Given')}: ${loans_given:,.2f}")
        self.total_loans_repaid_label.setText(f"{self.translations.get('total_repaid', 'Total Repaid')}: ${loans_repaid:,.2f}")
        self.total_received_label.setText(f"{self.translations.get('total_received', 'Total Received')}: ${loans_received:,.2f}")
        self.total_repaid_others_label.setText(f"{self.translations.get('total_repaid_others', 'Total Repaid to Others')}: ${loans_paid_to_others:,.2f}")
        
        net_loan_position = loans_received - loans_paid_to_others - loans_given + loans_repaid
        self.net_loans_label.setText(f"{self.translations.get('net_position', 'Net Position')}: ${net_loan_position:,.2f}")
        self.loan_recovery_label.setText(f"{self.translations.get('loan_recovery', 'Loan Recovery Rate')}: {loan_recovery_rate:.1f}%")
        
        # Update expenses card
        self.expenses_summary_label.setText(f"{self.translations.get('expenses', 'Expenses')}: ${total_expenses:,.2f}")
        self.expenses_list.clear()
        
        for expense in expenses_data[:5]:  # Top 5 expense categories
            item_text = f"{expense['expense_category']}: ${expense['total_amount']:,.2f}"
            item = QListWidgetItem(item_text)
            self.expenses_list.addItem(item)
        
        if not expenses_data:
            no_data_item = QListWidgetItem(self.translations.get('no_data', 'No data available'))
            self.expenses_list.addItem(no_data_item)
        
        # Update sales table
        self.sales_table.setRowCount(len(sales_data))
        
        for row, sale in enumerate(sales_data):
            self.sales_table.setItem(row, 0, QTableWidgetItem(sale['sale_date'][:10]))
            self.sales_table.setItem(row, 1, QTableWidgetItem(sale['invoice_number']))
            self.sales_table.setItem(row, 2, QTableWidgetItem(sale['customer_name']))
            self.sales_table.setItem(row, 3, QTableWidgetItem(str(sale['item_count'])))
            self.sales_table.setItem(row, 4, QTableWidgetItem(f"${sale['grand_total']:,.2f}"))
            self.sales_table.setItem(row, 5, QTableWidgetItem(f"${sale['tax_amount']:,.2f}"))
            
            payment_method = sale['payment_method'].title()
            if self.current_language == 'ar':
                payment_method = 'نقدي' if sale['payment_method'] == 'cash' else 'قسط'
            elif self.current_language == 'ku':
                payment_method = 'نەقد' if sale['payment_method'] == 'cash' else 'قسط'
            
            self.sales_table.setItem(row, 6, QTableWidgetItem(payment_method))
            
            status = sale['status'].title()
            if self.current_language == 'ar':
                status = 'مكتمل' if sale['status'] == 'completed' else 'قيد الانتظار'
            elif self.current_language == 'ku':
                status = 'تەواو' if sale['status'] == 'completed' else 'چاوەڕوانی'
            
            status_item = QTableWidgetItem(status)
            if sale['status'] == 'completed':
                status_item.setForeground(QColor("#27ae60"))
            elif sale['status'] == 'pending':
                status_item.setForeground(QColor("#f39c12"))
            else:
                status_item.setForeground(QColor("#e74c3c"))
            
            self.sales_table.setItem(row, 7, status_item)
    
    def update_charts(self):
        """Update all charts"""
        self.update_sales_chart()
        self.update_loans_chart()
        self.update_categories_chart()
        self.update_expenses_chart()
    
    def update_sales_chart(self):
        """Update sales trend chart with comparison"""
        try:
            # Clear existing layout
            while self.sales_chart_tab.layout():
                item = self.sales_chart_tab.layout().takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            layout = QVBoxLayout(self.sales_chart_tab)
            
            # Get data
            start_date = self.report_data.get('start_date')
            end_date = self.report_data.get('end_date')
            period_days = self.report_data.get('period_days', 1)
            
            if not start_date or not end_date:
                no_data_label = QLabel(self.translations.get('no_data', 'No data available'))
                no_data_label.setStyleSheet("font-size: 14px; color: #7f8c8d; text-align: center; padding: 50px;")
                layout.addWidget(no_data_label)
                return
            
            conn = self.db.connect()
            cursor = conn.cursor()
            
            # Get daily sales for current period
            cursor.execute("""
                SELECT 
                    DATE(sale_date) as date,
                    COALESCE(SUM(grand_total), 0) as total_sales
                FROM sales
                WHERE DATE(sale_date) BETWEEN ? AND ?
                AND status = 'completed'
                GROUP BY DATE(sale_date)
                ORDER BY date
            """, (start_date, end_date))
            
            current_data = {row['date']: row['total_sales'] for row in cursor.fetchall()}
            
            # Get daily sales for previous period
            prev_start = (datetime.strptime(start_date, "%Y-%m-%d") - timedelta(days=period_days)).strftime("%Y-%m-%d")
            prev_end = (datetime.strptime(start_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
            
            cursor.execute("""
                SELECT 
                    DATE(sale_date) as date,
                    COALESCE(SUM(grand_total), 0) as total_sales
                FROM sales
                WHERE DATE(sale_date) BETWEEN ? AND ?
                AND status = 'completed'
                GROUP BY DATE(sale_date)
                ORDER BY date
            """, (prev_start, prev_end))
            
            previous_data = {row['date']: row['total_sales'] for row in cursor.fetchall()}
            
            conn.close()
            
            if not current_data and not previous_data:
                no_data_label = QLabel(self.translations.get('no_data', 'No data available'))
                no_data_label.setStyleSheet("font-size: 14px; color: #7f8c8d; text-align: center; padding: 50px;")
                layout.addWidget(no_data_label)
                return
            
            # Create matplotlib figure
            fig = Figure(figsize=(10, 8), dpi=100)
            canvas = FigureCanvas(fig)
            layout.addWidget(canvas)
            
            # Create subplots
            ax1 = fig.add_subplot(211)
            ax2 = fig.add_subplot(212)
            
            # Prepare data for plotting
            dates = sorted(current_data.keys())
            current_sales = [current_data.get(date, 0) for date in dates]
            
            prev_dates = sorted(previous_data.keys())
            previous_sales = [previous_data.get(date, 0) for date in prev_dates[-len(dates):]] if previous_data else [0] * len(dates)
            
            # Plot current vs previous period
            x = np.arange(len(dates))
            width = 0.35
            
            ax1.bar(x - width/2, current_sales, width, label=self.translations.get('current_period', 'Current Period'), color='#3498db', alpha=0.7)
            ax1.bar(x + width/2, previous_sales, width, label=self.translations.get('previous_period', 'Previous Period'), color='#95a5a6', alpha=0.7)
            
            ax1.set_ylabel(self.translations.get('sales_amount', 'Sales Amount ($)'), color='#34495e')
            ax1.set_title(f"{self.translations.get('sales_comparison', 'Sales Comparison')} ({start_date} to {end_date})")
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # Calculate and plot percentage change
            if len(dates) > 0:
                percentage_changes = []
                for i in range(min(len(current_sales), len(previous_sales))):
                    if previous_sales[i] > 0:
                        change = ((current_sales[i] - previous_sales[i]) / previous_sales[i]) * 100
                    else:
                        change = 100 if current_sales[i] > 0 else 0
                    percentage_changes.append(change)
                
                ax2.bar(x[:len(percentage_changes)], percentage_changes, color=['#27ae60' if x >= 0 else '#e74c3c' for x in percentage_changes])
                ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
                ax2.set_ylabel(self.translations.get('percentage_change', 'Percentage Change (%)'))
                ax2.set_xlabel(self.translations.get('date', 'Date'))
                ax2.set_title(self.translations.get('growth_rate', 'Growth Rate Compared to Previous Period'))
                ax2.grid(True, alpha=0.3)
            
            # Format x-axis labels
            if len(dates) > 0:
                ax1.set_xticks(x)
                ax1.set_xticklabels([d[5:] for d in dates], rotation=45)
                
                if len(percentage_changes) > 0:
                    ax2.set_xticks(x[:len(percentage_changes)])
                    ax2.set_xticklabels([d[5:] for d in dates[:len(percentage_changes)]], rotation=45)
            
            fig.tight_layout()
            canvas.draw()
            
        except Exception as e:
            print(f"Error updating sales chart: {e}")
    
    def update_loans_chart(self):
        """Update loans analysis chart"""
        try:
            # Clear existing layout
            while self.loans_chart_tab.layout():
                item = self.loans_chart_tab.layout().takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            layout = QVBoxLayout(self.loans_chart_tab)
            
            # Get loan data
            loan_data = self.report_data.get('loans', [])
            
            if not loan_data:
                no_data_label = QLabel(self.translations.get('no_data', 'No data available'))
                no_data_label.setStyleSheet("font-size: 14px; color: #7f8c8d; text-align: center; padding: 50px;")
                layout.addWidget(no_data_label)
                return
            
            # Create matplotlib figure
            fig = Figure(figsize=(10, 6), dpi=100)
            canvas = FigureCanvas(fig)
            layout.addWidget(canvas)
            
            # Prepare data
            loan_categories = [
                self.translations.get('loans_given', 'Loans Given'),
                self.translations.get('loans_repaid', 'Loans Repaid'),
                self.translations.get('loans_received', 'Loans Received'),
                self.translations.get('loans_paid_others', 'Loans Paid to Others')
            ]
            
            amounts = [0, 0, 0, 0]
            
            for loan in loan_data:
                if loan['loan_type'] == 'given':
                    amounts[0] = loan['total_amount']
                elif loan['loan_type'] == 'repayment' and loan['status'] == 'completed':
                    amounts[1] = loan['total_amount']
                elif loan['loan_type'] == 'received':
                    amounts[2] = loan['total_amount']
                elif loan['loan_type'] == 'repayment' and loan['status'] == 'paid':
                    amounts[3] = loan['total_amount']
            
            colors = ['#f39c12', '#27ae60', '#3498db', '#e74c3c']
            
            # Create bar chart
            ax = fig.add_subplot(111)
            bars = ax.bar(loan_categories, amounts, color=colors, alpha=0.7)
            
            ax.set_ylabel(self.translations.get('amount', 'Amount ($)'))
            ax.set_title(self.translations.get('loans_analysis', 'Loans Analysis'))
            ax.grid(True, alpha=0.3)
            
            # Add value labels on bars
            for bar, amount in zip(bars, amounts):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + (max(amounts) * 0.01),
                        f'${amount:,.2f}', ha='center', va='bottom', fontsize=10)
            
            # Add net position as text
            net_position = amounts[2] - amounts[3] - amounts[0] + amounts[1]
            ax.text(0.02, 0.98, f"{self.translations.get('net_position', 'Net Position')}: ${net_position:,.2f}",
                   transform=ax.transAxes, fontsize=12, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            fig.tight_layout()
            canvas.draw()
            
        except Exception as e:
            print(f"Error updating loans chart: {e}")
    
    def update_categories_chart(self):
        """Update category performance chart"""
        try:
            # Clear existing layout
            while self.categories_chart_tab.layout():
                item = self.categories_chart_tab.layout().takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            layout = QVBoxLayout(self.categories_chart_tab)
            
            # Get category data
            category_data = self.report_data.get('categories', [])
            
            if not category_data:
                no_data_label = QLabel(self.translations.get('no_data', 'No data available'))
                no_data_label.setStyleSheet("font-size: 14px; color: #7f8c8d; text-align: center; padding: 50px;")
                layout.addWidget(no_data_label)
                return
            
            # Create matplotlib figure
            fig = Figure(figsize=(10, 8), dpi=100)
            canvas = FigureCanvas(fig)
            layout.addWidget(canvas)
            
            # Prepare data for top 8 categories
            top_categories = category_data[:8]
            category_names = [cat['category_name'] for cat in top_categories]
            sales_amounts = [cat['total_sales'] for cat in top_categories]
            items_sold = [cat['items_sold'] for cat in top_categories]
            
            # Create subplots
            ax1 = fig.add_subplot(211)
            ax2 = fig.add_subplot(212)
            
            # Plot sales by category (pie chart)
            colors = plt.cm.Set3(np.linspace(0, 1, len(category_names)))
            wedges, texts, autotexts = ax1.pie(sales_amounts, labels=category_names, colors=colors,
                                             autopct='%1.1f%%', startangle=90)
            
            ax1.set_title(self.translations.get('category_distribution', 'Category Distribution by Sales'))
            ax1.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
            
            # Make autotexts more readable
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            # Plot items sold by category (bar chart)
            y_pos = np.arange(len(category_names))
            bars = ax2.barh(y_pos, items_sold, color='#9b59b6', alpha=0.7)
            ax2.set_yticks(y_pos)
            ax2.set_yticklabels(category_names)
            ax2.invert_yaxis()  # labels read top-to-bottom
            ax2.set_xlabel(self.translations.get('items_sold', 'Items Sold'))
            ax2.set_title(self.translations.get('items_by_category', 'Items Sold by Category'))
            
            # Add value labels on bars
            for bar, value in zip(bars, items_sold):
                width = bar.get_width()
                ax2.text(width + (max(items_sold) * 0.01), bar.get_y() + bar.get_height()/2.,
                        f'{value}', ha='left', va='center', fontsize=10)
            
            fig.tight_layout()
            canvas.draw()
            
        except Exception as e:
            print(f"Error updating categories chart: {e}")
    
    def update_expenses_chart(self):
        """Update expenses analysis chart"""
        try:
            # Clear existing layout
            while self.expenses_chart_tab.layout():
                item = self.expenses_chart_tab.layout().takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            layout = QVBoxLayout(self.expenses_chart_tab)
            
            # Get expenses data
            expenses_data = self.report_data.get('expenses', [])
            
            if not expenses_data:
                no_data_label = QLabel(self.translations.get('no_data', 'No data available'))
                no_data_label.setStyleSheet("font-size: 14px; color: #7f8c8d; text-align: center; padding: 50px;")
                layout.addWidget(no_data_label)
                return
            
            # Create matplotlib figure
            fig = Figure(figsize=(10, 6), dpi=100)
            canvas = FigureCanvas(fig)
            layout.addWidget(canvas)
            
            # Prepare data
            expense_categories = [exp['expense_category'] for exp in expenses_data[:10]]  # Top 10
            expense_amounts = [exp['total_amount'] for exp in expenses_data[:10]]
            expense_counts = [exp['count'] for exp in expenses_data[:10]]
            
            # Create bar chart
            ax = fig.add_subplot(111)
            y_pos = np.arange(len(expense_categories))
            bars = ax.barh(y_pos, expense_amounts, color='#e74c3c', alpha=0.7)
            
            ax.set_yticks(y_pos)
            ax.set_yticklabels(expense_categories)
            ax.invert_yaxis()  # labels read top-to-bottom
            ax.set_xlabel(self.translations.get('amount', 'Amount ($)'))
            ax.set_title(self.translations.get('expense_distribution', 'Expense Distribution by Category'))
            ax.grid(True, alpha=0.3, axis='x')
            
            # Add value labels on bars
            for bar, amount, count in zip(bars, expense_amounts, expense_counts):
                width = bar.get_width()
                label = f'${amount:,.2f} ({count} {self.translations.get("transactions", "txns")})'
                ax.text(width + (max(expense_amounts) * 0.01), bar.get_y() + bar.get_height()/2.,
                       label, ha='left', va='center', fontsize=10)
            
            # Add total expenses as text
            total_expenses = sum(expense_amounts)
            ax.text(0.02, 0.98, f"{self.translations.get('total_expenses', 'Total Expenses')}: ${total_expenses:,.2f}",
                   transform=ax.transAxes, fontsize=12, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            fig.tight_layout()
            canvas.draw()
            
        except Exception as e:
            print(f"Error updating expenses chart: {e}")
    
    def export_report(self):
        """Export report to Excel/PDF"""
        try:
            if not self.report_data:
                QMessageBox.warning(self, self.translations.get('export', 'Export'),
                                  self.translations.get('no_data_export', 'No report data to export. Generate a report first.'))
                return
            
            # Get file path
            file_filter = "Excel Files (*.xlsx);;CSV Files (*.csv);;PDF Files (*.pdf)"
            file_path, selected_filter = QFileDialog.getSaveFileName(
                self, 
                self.translations.get('export_report', 'Export Report'),
                f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                file_filter
            )
            
            if not file_path:
                return
            
            if selected_filter == "Excel Files (*.xlsx)":
                self.export_to_excel(file_path)
            elif selected_filter == "CSV Files (*.csv)":
                self.export_to_csv(file_path)
            elif selected_filter == "PDF Files (*.pdf)":
                self.export_to_pdf(file_path)
            
        except Exception as e:
            QMessageBox.critical(self, self.translations.get('error', 'Error'),
                               f"{self.translations.get('export_failed', 'Failed to export report')}: {str(e)}")
    
    def export_to_excel(self, file_path):
        """Export report to Excel"""
        try:
            import pandas as pd
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            
            # Create a Pandas Excel writer using openpyxl as the engine
            writer = pd.ExcelWriter(file_path, engine='openpyxl')
            writer.book = Workbook()
            
            # Prepare data for export
            sales_data = self.report_data.get('sales', [])
            category_data = self.report_data.get('categories', [])
            loan_data = self.report_data.get('loans', [])
            expenses_data = self.report_data.get('expenses', [])
            
            # Convert to DataFrames
            sales_df = pd.DataFrame(sales_data)
            if not sales_df.empty:
                sales_df = sales_df[['sale_date', 'invoice_number', 'customer_name', 'item_count', 
                                    'grand_total', 'tax_amount', 'payment_method', 'status']]
                sales_df.columns = [
                    self.translations.get('date', 'Date'),
                    self.translations.get('invoice', 'Invoice #'),
                    self.translations.get('customer', 'Customer'),
                    self.translations.get('items', 'Items'),
                    self.translations.get('total', 'Total'),
                    self.translations.get('tax', 'Tax'),
                    self.translations.get('payment', 'Payment'),
                    self.translations.get('status', 'Status')
                ]
                sales_df.to_excel(writer, sheet_name='Sales', index=False)
            
            # Export categories
            if category_data:
                categories_df = pd.DataFrame(category_data)
                categories_df = categories_df[['category_name', 'items_sold', 'total_sales']]
                categories_df.columns = [
                    self.translations.get('category', 'Category'),
                    self.translations.get('items_sold', 'Items Sold'),
                    self.translations.get('total_sales', 'Total Sales')
                ]
                categories_df.to_excel(writer, sheet_name='Categories', index=False)
            
            # Export loans
            if loan_data:
                loans_df = pd.DataFrame(loan_data)
                loans_df.to_excel(writer, sheet_name='Loans', index=False)
            
            # Export expenses
            if expenses_data:
                expenses_df = pd.DataFrame(expenses_data)
                expenses_df = expenses_df[['expense_category', 'count', 'total_amount']]
                expenses_df.columns = [
                    self.translations.get('category', 'Category'),
                    self.translations.get('count', 'Count'),
                    self.translations.get('amount', 'Amount')
                ]
                expenses_df.to_excel(writer, sheet_name='Expenses', index=False)
            
            # Create summary sheet
            summary_data = {
                self.translations.get('metric', 'Metric'): [
                    self.translations.get('total_sales', 'Total Sales'),
                    self.translations.get('total_transactions', 'Total Transactions'),
                    self.translations.get('avg_transaction', 'Average Transaction'),
                    self.translations.get('total_expenses', 'Total Expenses'),
                    self.translations.get('loans_given', 'Loans Given'),
                    self.translations.get('loans_repaid', 'Loans Repaid'),
                    self.translations.get('net_income', 'Net Income'),
                    self.translations.get('profit_margin', 'Profit Margin')
                ],
                self.translations.get('value', 'Value'): [
                    f"${sum(sale['grand_total'] for sale in sales_data):,.2f}",
                    len(sales_data),
                    f"${(sum(sale['grand_total'] for sale in sales_data) / len(sales_data)):,.2f}" if sales_data else "$0.00",
                    f"${sum(expense['total_amount'] for expense in expenses_data):,.2f}",
                    f"${sum(loan['total_amount'] for loan in loan_data if loan['loan_type'] == 'given'):,.2f}",
                    f"${sum(loan['total_amount'] for loan in loan_data if loan['loan_type'] == 'repayment' and loan['status'] == 'completed'):,.2f}",
                    f"${self.calculate_net_income():,.2f}",
                    f"{self.calculate_profit_margin():.1f}%"
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Save the workbook
            writer.save()
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  f"{self.translations.get('export_success', 'Report exported successfully to')}: {file_path}")
            
        except Exception as e:
            raise Exception(f"Excel export failed: {str(e)}")
    
    def export_to_csv(self, file_path):
        """Export report to CSV"""
        try:
            # Prepare data for export
            sales_data = self.report_data.get('sales', [])
            
            if not sales_data:
                raise Exception("No sales data to export")
            
            # Convert to DataFrame
            sales_df = pd.DataFrame(sales_data)
            sales_df = sales_df[['sale_date', 'invoice_number', 'customer_name', 'item_count', 
                                'grand_total', 'tax_amount', 'payment_method', 'status']]
            
            # Export to CSV
            sales_df.to_csv(file_path, index=False)
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  f"{self.translations.get('export_success', 'Report exported successfully to')}: {file_path}")
            
        except Exception as e:
            raise Exception(f"CSV export failed: {str(e)}")
    
    def export_to_pdf(self, file_path):
        """Export report to PDF (simplified)"""
        try:
            # For PDF export, we'll create a simple text-based PDF
            from datetime import datetime
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write(f"{self.translations.get('report', 'REPORT')}\n")
                f.write("=" * 60 + "\n")
                f.write(f"{self.translations.get('period', 'Period')}: {self.report_data.get('start_date')} to {self.report_data.get('end_date')}\n")
                f.write(f"{self.translations.get('generated', 'Generated')}: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("-" * 60 + "\n")
                
                # Summary
                f.write(f"\n{self.translations.get('summary', 'SUMMARY')}\n")
                f.write("-" * 40 + "\n")
                f.write(f"{self.translations.get('total_sales', 'Total Sales')}: ${self.calculate_total_sales():,.2f}\n")
                f.write(f"{self.translations.get('total_transactions', 'Total Transactions')}: {len(self.report_data.get('sales', []))}\n")
                f.write(f"{self.translations.get('net_income', 'Net Income')}: ${self.calculate_net_income():,.2f}\n")
                f.write(f"{self.translations.get('profit_margin', 'Profit Margin')}: {self.calculate_profit_margin():.1f}%\n")
                
                # Top Categories
                f.write(f"\n{self.translations.get('top_categories', 'TOP CATEGORIES')}\n")
                f.write("-" * 40 + "\n")
                for category in self.report_data.get('categories', [])[:5]:
                    f.write(f"{category['category_name']}: ${category['total_sales']:,.2f} ({category['items_sold']} {self.translations.get('items', 'items')})\n")
            
            QMessageBox.information(self, self.translations.get('success', 'Success'),
                                  f"{self.translations.get('export_success', 'Report exported successfully to')}: {file_path}")
            
        except Exception as e:
            raise Exception(f"PDF export failed: {str(e)}")
    
    def calculate_total_sales(self):
        """Calculate total sales from report data"""
        return sum(sale['grand_total'] for sale in self.report_data.get('sales', []))
    
    def calculate_net_income(self):
        """Calculate net income"""
        total_sales = self.calculate_total_sales()
        total_expenses = sum(expense['total_amount'] for expense in self.report_data.get('expenses', []))
        loans_given = sum(loan['total_amount'] for loan in self.report_data.get('loans', []) if loan['loan_type'] == 'given')
        loans_repaid = sum(loan['total_amount'] for loan in self.report_data.get('loans', []) if loan['loan_type'] == 'repayment' and loan['status'] == 'completed')
        
        return total_sales - total_expenses - loans_given + loans_repaid
    
    def calculate_profit_margin(self):
        """Calculate profit margin percentage"""
        total_sales = self.calculate_total_sales()
        net_income = self.calculate_net_income()
        
        return (net_income / total_sales * 100) if total_sales > 0 else 0
    
    def on_language_changed(self, language):
        """Handle language change"""
        self.current_language = language
        self.load_translations()
        self.update_report_ui()  # Update existing report with new language
        self.update_charts()  # Update chart titles
    
    def on_theme_changed(self, theme):
        """Handle theme change"""
        if theme == 'dark':
            self.setStyleSheet("background-color: #1e1e1e; color: #ffffff;")
        else:
            self.setStyleSheet("background-color: #f5f5f5; color: #000000;")