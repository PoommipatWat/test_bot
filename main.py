#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IQ Option Trading Bot with GUI
ระบบเทรด IQ Option อัตโนมัติพร้อม GUI
"""

import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QLineEdit, QPushButton,
                             QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit,
                             QGroupBox, QRadioButton, QCheckBox, QTabWidget)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QIcon
from trading_bot import IQOptionBot
import logging

# Setup logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')


class TradingThread(QThread):
    """Thread for running trading bot"""
    log_signal = pyqtSignal(str)
    status_signal = pyqtSignal(str)

    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.running = False

    def run(self):
        """Run the trading bot"""
        self.running = True
        try:
            self.bot.start_trading()
        except Exception as e:
            self.log_signal.emit(f"เกิดข้อผิดพลาด: {str(e)}")

    def stop(self):
        """Stop the trading bot"""
        self.running = False
        self.bot.stop_trading()


class IQOptionGUI(QMainWindow):
    """Main GUI for IQ Option Trading Bot"""

    def __init__(self):
        super().__init__()
        self.bot = None
        self.trading_thread = None
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle('IQ Option Trading Bot - บอทเทรดอัตโนมัติ')
        self.setGeometry(100, 100, 900, 700)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 12px;
            }
            QGroupBox {
                border: 2px solid #3daee9;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                color: #3daee9;
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
                background-color: #2d2d2d;
                border: 1px solid #3daee9;
                border-radius: 3px;
                padding: 5px;
                color: #ffffff;
            }
            QPushButton {
                background-color: #3daee9;
                color: #ffffff;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4dbef9;
            }
            QPushButton:pressed {
                background-color: #2d9ed9;
            }
            QPushButton:disabled {
                background-color: #555555;
                color: #888888;
            }
            QTextEdit {
                background-color: #2d2d2d;
                border: 1px solid #3daee9;
                border-radius: 3px;
                color: #00ff00;
                font-family: 'Consolas', 'Courier New', monospace;
            }
            QRadioButton, QCheckBox {
                color: #ffffff;
            }
            QRadioButton::indicator, QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
            QTabWidget::pane {
                border: 1px solid #3daee9;
                border-radius: 3px;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                color: #ffffff;
                padding: 8px 20px;
                border: 1px solid #3daee9;
            }
            QTabBar::tab:selected {
                background-color: #3daee9;
            }
        """)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Title
        title = QLabel('🤖 IQ Option Trading Bot')
        title.setFont(QFont('Arial', 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #3daee9; margin: 10px;")
        main_layout.addWidget(title)

        # Create tabs
        tabs = QTabWidget()
        main_layout.addWidget(tabs)

        # Tab 1: Login & Settings
        settings_tab = QWidget()
        settings_layout = QVBoxLayout(settings_tab)

        # Login Group
        login_group = QGroupBox('🔐 การเข้าสู่ระบบ (Login)')
        login_layout = QVBoxLayout()

        # Email
        email_layout = QHBoxLayout()
        email_label = QLabel('Email:')
        email_label.setMinimumWidth(100)
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText('กรอกอีเมล IQ Option ของคุณ')
        email_layout.addWidget(email_label)
        email_layout.addWidget(self.email_input)
        login_layout.addLayout(email_layout)

        # Password
        password_layout = QHBoxLayout()
        password_label = QLabel('Password:')
        password_label.setMinimumWidth(100)
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('กรอกรหัสผ่าน')
        self.password_input.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        login_layout.addLayout(password_layout)

        # Account Type
        account_layout = QHBoxLayout()
        account_label = QLabel('ประเภทบัญชี:')
        account_label.setMinimumWidth(100)
        self.real_account_radio = QRadioButton('เงินจริง (Real)')
        self.demo_account_radio = QRadioButton('เงินทดลอง (Demo)')
        self.demo_account_radio.setChecked(True)
        account_layout.addWidget(account_label)
        account_layout.addWidget(self.demo_account_radio)
        account_layout.addWidget(self.real_account_radio)
        account_layout.addStretch()
        login_layout.addLayout(account_layout)

        # Connect Button
        self.connect_btn = QPushButton('🔌 เชื่อมต่อ (Connect)')
        self.connect_btn.clicked.connect(self.connect_to_iq)
        login_layout.addWidget(self.connect_btn)

        # Connection Status
        self.status_label = QLabel('สถานะ: ยังไม่ได้เชื่อมต่อ')
        self.status_label.setStyleSheet('color: #ff9900; font-weight: bold;')
        login_layout.addWidget(self.status_label)

        login_group.setLayout(login_layout)
        settings_layout.addWidget(login_group)

        # Trading Settings Group
        trading_group = QGroupBox('⚙️ การตั้งค่าการเทรด (Trading Settings)')
        trading_layout = QVBoxLayout()

        # Trade Amount
        amount_layout = QHBoxLayout()
        amount_label = QLabel('จำนวนเงินเทรด:')
        amount_label.setMinimumWidth(120)
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(1, 100000)
        self.amount_input.setValue(10)
        self.amount_input.setPrefix('$')
        amount_layout.addWidget(amount_label)
        amount_layout.addWidget(self.amount_input)
        amount_layout.addStretch()
        trading_layout.addLayout(amount_layout)

        # Martingale
        martingale_layout = QHBoxLayout()
        self.martingale_enabled = QCheckBox('เปิดใช้ Martingale')
        martingale_layout.addWidget(self.martingale_enabled)
        trading_layout.addLayout(martingale_layout)

        # Martingale Multiplier
        multiplier_layout = QHBoxLayout()
        multiplier_label = QLabel('ตัวคูณ Martingale:')
        multiplier_label.setMinimumWidth(120)
        self.martingale_multiplier = QDoubleSpinBox()
        self.martingale_multiplier.setRange(1.1, 5.0)
        self.martingale_multiplier.setValue(2.0)
        self.martingale_multiplier.setSingleStep(0.1)
        self.martingale_multiplier.setEnabled(False)
        self.martingale_enabled.toggled.connect(self.martingale_multiplier.setEnabled)
        multiplier_layout.addWidget(multiplier_label)
        multiplier_layout.addWidget(self.martingale_multiplier)
        multiplier_layout.addStretch()
        trading_layout.addLayout(multiplier_layout)

        # Max Martingale Steps
        max_steps_layout = QHBoxLayout()
        max_steps_label = QLabel('จำนวนครั้ง Martingale:')
        max_steps_label.setMinimumWidth(120)
        self.max_martingale_steps = QSpinBox()
        self.max_martingale_steps.setRange(1, 10)
        self.max_martingale_steps.setValue(3)
        self.max_martingale_steps.setEnabled(False)
        self.martingale_enabled.toggled.connect(self.max_martingale_steps.setEnabled)
        max_steps_layout.addWidget(max_steps_label)
        max_steps_layout.addWidget(self.max_martingale_steps)
        max_steps_layout.addStretch()
        trading_layout.addLayout(max_steps_layout)

        # Currency Pairs
        pairs_layout = QHBoxLayout()
        pairs_label = QLabel('คู่เงิน:')
        pairs_label.setMinimumWidth(120)
        self.pairs_input = QLineEdit()
        self.pairs_input.setText('EURUSD-OTC,AUDCAD-OTC,GBPUSD-OTC,USDJPY-OTC')
        self.pairs_input.setPlaceholderText('คู่เงินที่ต้องการเทรด (คั่นด้วย ,)')
        pairs_layout.addWidget(pairs_label)
        pairs_layout.addWidget(self.pairs_input)
        trading_layout.addLayout(pairs_layout)

        trading_group.setLayout(trading_layout)
        settings_layout.addWidget(trading_group)

        # Control Buttons
        control_layout = QHBoxLayout()
        self.start_btn = QPushButton('▶️ เริ่มเทรด (Start Trading)')
        self.start_btn.clicked.connect(self.start_trading)
        self.start_btn.setEnabled(False)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                font-size: 14px;
                padding: 15px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)

        self.stop_btn = QPushButton('⏹️ หยุดเทรด (Stop Trading)')
        self.stop_btn.clicked.connect(self.stop_trading)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                font-size: 14px;
                padding: 15px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)

        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.stop_btn)
        settings_layout.addLayout(control_layout)

        settings_layout.addStretch()
        tabs.addTab(settings_tab, '⚙️ ตั้งค่า')

        # Tab 2: Logs
        log_tab = QWidget()
        log_layout = QVBoxLayout(log_tab)

        log_label = QLabel('📊 บันทึกการทำงาน (Trading Logs):')
        log_label.setStyleSheet('color: #3daee9; font-weight: bold; font-size: 14px;')
        log_layout.addWidget(log_label)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)

        clear_log_btn = QPushButton('🗑️ ล้างบันทึก')
        clear_log_btn.clicked.connect(self.log_text.clear)
        log_layout.addWidget(clear_log_btn)

        tabs.addTab(log_tab, '📊 บันทึก')

    def log_message(self, message):
        """Add message to log"""
        self.log_text.append(message)

    def update_status(self, status):
        """Update connection status"""
        self.status_label.setText(f'สถานะ: {status}')

    def connect_to_iq(self):
        """Connect to IQ Option"""
        email = self.email_input.text()
        password = self.password_input.text()

        if not email or not password:
            self.log_message('❌ กรุณากรอกอีเมลและรหัสผ่าน')
            return

        self.connect_btn.setEnabled(False)
        self.log_message(f'🔄 กำลังเชื่อมต่อ... Email: {email}')

        try:
            account_type = 'PRACTICE' if self.demo_account_radio.isChecked() else 'REAL'

            # Get trading settings
            settings = {
                'amount': self.amount_input.value(),
                'martingale_enabled': self.martingale_enabled.isChecked(),
                'martingale_multiplier': self.martingale_multiplier.value(),
                'max_martingale_steps': self.max_martingale_steps.value(),
                'pairs': [p.strip() for p in self.pairs_input.text().split(',')]
            }

            # Create bot instance
            self.bot = IQOptionBot(email, password, account_type, settings)

            # Connect
            if self.bot.connect():
                self.log_message('✅ เชื่อมต่อสำเร็จ!')
                self.status_label.setText('สถานะ: เชื่อมต่อแล้ว ✅')
                self.status_label.setStyleSheet('color: #27ae60; font-weight: bold;')
                self.start_btn.setEnabled(True)

                # Show balance
                balance = self.bot.get_balance()
                self.log_message(f'💰 ยอดเงิน: ${balance:.2f}')
            else:
                self.log_message('❌ การเชื่อมต่อล้มเหลว')
                self.status_label.setText('สถานะ: เชื่อมต่อล้มเหลว ❌')
                self.status_label.setStyleSheet('color: #e74c3c; font-weight: bold;')
                self.connect_btn.setEnabled(True)

        except Exception as e:
            self.log_message(f'❌ เกิดข้อผิดพลาด: {str(e)}')
            self.connect_btn.setEnabled(True)

    def start_trading(self):
        """Start trading bot"""
        if not self.bot:
            self.log_message('❌ กรุณาเชื่อมต่อก่อน')
            return

        self.log_message('▶️ เริ่มการเทรด...')
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.connect_btn.setEnabled(False)

        # Create and start trading thread
        self.trading_thread = TradingThread(self.bot)
        self.trading_thread.log_signal.connect(self.log_message)
        self.trading_thread.status_signal.connect(self.update_status)

        # Connect bot's log callback
        self.bot.set_log_callback(self.log_message)

        self.trading_thread.start()

    def stop_trading(self):
        """Stop trading bot"""
        if self.trading_thread:
            self.log_message('⏹️ กำลังหยุดการเทรด...')
            self.trading_thread.stop()
            self.trading_thread.wait()

        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.connect_btn.setEnabled(True)
        self.log_message('✅ หยุดการเทรดแล้ว')

    def closeEvent(self, event):
        """Handle window close event"""
        if self.trading_thread and self.trading_thread.isRunning():
            self.stop_trading()
        event.accept()


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    gui = IQOptionGUI()
    gui.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
