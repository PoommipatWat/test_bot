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
                             QGroupBox, QRadioButton, QCheckBox, QTabWidget,
                             QFrame, QGridLayout)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon, QPalette, QLinearGradient, QColor, QBrush
from trading_bot import IQOptionBot
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')


class TradingThread(QThread):
    """Thread for running trading bot"""
    log_signal = pyqtSignal(str)
    status_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)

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
            error_msg = f"เกิดข้อผิดพลาด: {str(e)}"
            self.log_signal.emit(f"❌ {error_msg}")
            self.error_signal.emit(error_msg)
            logging.exception("Trading error:")

    def stop(self):
        """Stop the trading bot"""
        self.running = False
        if self.bot:
            self.bot.stop_trading()


class StatsCard(QFrame):
    """Custom stats card widget"""
    def __init__(self, title, value, color):
        super().__init__()
        self.setFrameStyle(QFrame.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {color}dd, stop:1 {color}88);
                border-radius: 12px;
                padding: 15px;
                border: 2px solid {color};
            }}
        """)

        layout = QVBoxLayout(self)

        title_label = QLabel(title)
        title_label.setStyleSheet("color: #ffffff; font-size: 11px; font-weight: normal;")
        layout.addWidget(title_label)

        self.value_label = QLabel(value)
        self.value_label.setStyleSheet("color: #ffffff; font-size: 24px; font-weight: bold;")
        layout.addWidget(self.value_label)

    def update_value(self, value):
        """Update the value displayed"""
        self.value_label.setText(value)


class IQOptionGUI(QMainWindow):
    """Main GUI for IQ Option Trading Bot"""

    def __init__(self):
        super().__init__()
        self.bot = None
        self.trading_thread = None
        self.balance_timer = QTimer()
        self.balance_timer.timeout.connect(self.update_balance)
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle('🚀 IQ Option Trading Bot - Professional Edition')
        self.setGeometry(100, 100, 1100, 800)

        # Modern gradient background and styling
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0f0c29, stop:0.5 #302b63, stop:1 #24243e);
            }
            QWidget {
                background-color: transparent;
                color: #ffffff;
                font-family: 'Segoe UI', 'SF Pro Display', Arial, sans-serif;
                font-size: 13px;
            }
            QGroupBox {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255,255,255,0.1), stop:1 rgba(255,255,255,0.05));
                border: 2px solid rgba(124, 179, 255, 0.3);
                border-radius: 15px;
                margin-top: 15px;
                padding-top: 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QGroupBox::title {
                color: #7cb3ff;
                subcontrol-origin: margin;
                left: 15px;
                padding: 5px 10px;
                background: rgba(124, 179, 255, 0.2);
                border-radius: 5px;
            }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
                background: rgba(255, 255, 255, 0.1);
                border: 2px solid rgba(124, 179, 255, 0.3);
                border-radius: 8px;
                padding: 10px;
                color: #ffffff;
                font-size: 13px;
            }
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
                border: 2px solid #7cb3ff;
                background: rgba(124, 179, 255, 0.15);
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                color: #ffffff;
                border: none;
                border-radius: 10px;
                padding: 12px 25px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #764ba2, stop:1 #667eea);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #5a67d8, stop:1 #6b46a0);
            }
            QPushButton:disabled {
                background: rgba(100, 100, 100, 0.3);
                color: rgba(255, 255, 255, 0.4);
            }
            QTextEdit {
                background: rgba(0, 0, 0, 0.4);
                border: 2px solid rgba(124, 179, 255, 0.2);
                border-radius: 10px;
                color: #00ff88;
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
                padding: 10px;
                font-size: 12px;
            }
            QRadioButton, QCheckBox {
                color: #ffffff;
                spacing: 8px;
            }
            QRadioButton::indicator, QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 10px;
                border: 2px solid #7cb3ff;
                background: rgba(255, 255, 255, 0.1);
            }
            QRadioButton::indicator:checked, QCheckBox::indicator:checked {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #667eea, stop:1 #764ba2);
            }
            QTabWidget::pane {
                border: 2px solid rgba(124, 179, 255, 0.2);
                border-radius: 10px;
                background: rgba(0, 0, 0, 0.2);
            }
            QTabBar::tab {
                background: rgba(255, 255, 255, 0.05);
                color: #ffffff;
                padding: 12px 25px;
                border: 2px solid rgba(124, 179, 255, 0.2);
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 5px;
            }
            QTabBar::tab:selected {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(102, 126, 234, 0.6), stop:1 rgba(118, 75, 162, 0.6));
                border-color: #7cb3ff;
            }
            QTabBar::tab:hover:!selected {
                background: rgba(124, 179, 255, 0.2);
            }
        """)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Header with title and stats
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(102, 126, 234, 0.3), stop:1 rgba(118, 75, 162, 0.3));
                border-radius: 15px;
                padding: 20px;
            }
        """)
        header_layout = QVBoxLayout(header_frame)

        # Title
        title = QLabel('🚀 IQ OPTION TRADING BOT')
        title.setFont(QFont('SF Pro Display', 28, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #7cb3ff, stop:1 #a78bfa);
            padding: 10px;
        """)
        header_layout.addWidget(title)

        # Subtitle
        subtitle = QLabel('Professional Automated Trading System')
        subtitle.setFont(QFont('Segoe UI', 12))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.7); padding-bottom: 15px;")
        header_layout.addWidget(subtitle)

        # Stats row
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)

        self.balance_card = StatsCard("💰 ยอดเงิน", "$0.00", "#10b981")
        self.status_card = StatsCard("📡 สถานะ", "ออฟไลน์", "#6366f1")
        self.trades_card = StatsCard("📊 จำนวนเทรด", "0", "#8b5cf6")

        stats_layout.addWidget(self.balance_card)
        stats_layout.addWidget(self.status_card)
        stats_layout.addWidget(self.trades_card)

        header_layout.addLayout(stats_layout)
        main_layout.addWidget(header_frame)

        # Create tabs
        tabs = QTabWidget()
        main_layout.addWidget(tabs)

        # Tab 1: Login & Settings
        settings_tab = QWidget()
        settings_layout = QVBoxLayout(settings_tab)
        settings_layout.setSpacing(15)
        settings_layout.setContentsMargins(15, 15, 15, 15)

        # Login Group
        login_group = QGroupBox('🔐 การเข้าสู่ระบบ (Authentication)')
        login_layout = QVBoxLayout()
        login_layout.setSpacing(12)

        # Email
        email_layout = QHBoxLayout()
        email_label = QLabel('📧 Email:')
        email_label.setMinimumWidth(120)
        email_label.setStyleSheet("font-weight: bold;")
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText('your.email@example.com')
        email_layout.addWidget(email_label)
        email_layout.addWidget(self.email_input)
        login_layout.addLayout(email_layout)

        # Password
        password_layout = QHBoxLayout()
        password_label = QLabel('🔑 Password:')
        password_label.setMinimumWidth(120)
        password_label.setStyleSheet("font-weight: bold;")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('••••••••')
        self.password_input.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        login_layout.addLayout(password_layout)

        # Account Type
        account_layout = QHBoxLayout()
        account_label = QLabel('💳 ประเภทบัญชี:')
        account_label.setMinimumWidth(120)
        account_label.setStyleSheet("font-weight: bold;")
        self.demo_account_radio = QRadioButton('🎮 เงินทดลอง (Demo)')
        self.real_account_radio = QRadioButton('💵 เงินจริง (Real)')
        self.demo_account_radio.setChecked(True)
        account_layout.addWidget(account_label)
        account_layout.addWidget(self.demo_account_radio)
        account_layout.addWidget(self.real_account_radio)
        account_layout.addStretch()
        login_layout.addLayout(account_layout)

        # Connect Button
        self.connect_btn = QPushButton('🔌 เชื่อมต่อ (CONNECT)')
        self.connect_btn.clicked.connect(self.connect_to_iq)
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                padding: 15px;
                font-size: 15px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #1d4ed8);
            }
        """)
        login_layout.addWidget(self.connect_btn)

        login_group.setLayout(login_layout)
        settings_layout.addWidget(login_group)

        # Trading Settings Group
        trading_group = QGroupBox('⚙️ การตั้งค่าการเทรด (Trading Configuration)')
        trading_layout = QVBoxLayout()
        trading_layout.setSpacing(12)

        # Trade Amount
        amount_layout = QHBoxLayout()
        amount_label = QLabel('💵 จำนวนเงินเทรด:')
        amount_label.setMinimumWidth(140)
        amount_label.setStyleSheet("font-weight: bold;")
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(1, 100000)
        self.amount_input.setValue(10)
        self.amount_input.setPrefix('$ ')
        self.amount_input.setStyleSheet("font-size: 14px; font-weight: bold;")
        amount_layout.addWidget(amount_label)
        amount_layout.addWidget(self.amount_input)
        amount_layout.addStretch()
        trading_layout.addLayout(amount_layout)

        # Martingale
        martingale_layout = QHBoxLayout()
        self.martingale_enabled = QCheckBox('📈 เปิดใช้ Martingale Strategy')
        self.martingale_enabled.setStyleSheet("font-weight: bold; font-size: 13px;")
        martingale_layout.addWidget(self.martingale_enabled)
        trading_layout.addLayout(martingale_layout)

        # Martingale Multiplier
        multiplier_layout = QHBoxLayout()
        multiplier_label = QLabel('🔢 ตัวคูณ Martingale:')
        multiplier_label.setMinimumWidth(140)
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
        max_steps_label = QLabel('🔄 จำนวนครั้ง Max:')
        max_steps_label.setMinimumWidth(140)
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
        pairs_label = QLabel('💱 คู่เงิน:')
        pairs_label.setMinimumWidth(140)
        pairs_label.setStyleSheet("font-weight: bold;")
        self.pairs_input = QLineEdit()
        self.pairs_input.setText('EURUSD-OTC,AUDCAD-OTC,GBPUSD-OTC,USDJPY-OTC')
        self.pairs_input.setPlaceholderText('EURUSD-OTC, GBPUSD-OTC, ...')
        pairs_layout.addWidget(pairs_label)
        pairs_layout.addWidget(self.pairs_input)
        trading_layout.addLayout(pairs_layout)

        trading_group.setLayout(trading_layout)
        settings_layout.addWidget(trading_group)

        # Control Buttons
        control_layout = QHBoxLayout()
        control_layout.setSpacing(15)

        self.start_btn = QPushButton('▶️ เริ่มเทรด (START TRADING)')
        self.start_btn.clicked.connect(self.start_trading)
        self.start_btn.setEnabled(False)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:1 #059669);
                font-size: 16px;
                padding: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #059669, stop:1 #047857);
            }
            QPushButton:disabled {
                background: rgba(100, 100, 100, 0.3);
            }
        """)

        self.stop_btn = QPushButton('⏹️ หยุดเทรด (STOP TRADING)')
        self.stop_btn.clicked.connect(self.stop_trading)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ef4444, stop:1 #dc2626);
                font-size: 16px;
                padding: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #dc2626, stop:1 #b91c1c);
            }
            QPushButton:disabled {
                background: rgba(100, 100, 100, 0.3);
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
        log_layout.setContentsMargins(15, 15, 15, 15)

        log_header = QLabel('📊 บันทึกการทำงาน (Trading Logs)')
        log_header.setFont(QFont('Segoe UI', 16, QFont.Bold))
        log_header.setStyleSheet("""
            color: #7cb3ff;
            padding: 10px;
            background: rgba(124, 179, 255, 0.1);
            border-radius: 8px;
        """)
        log_layout.addWidget(log_header)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)

        log_controls = QHBoxLayout()
        clear_log_btn = QPushButton('🗑️ ล้างบันทึก')
        clear_log_btn.clicked.connect(self.log_text.clear)
        clear_log_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ef4444, stop:1 #dc2626);
            }
        """)
        log_controls.addStretch()
        log_controls.addWidget(clear_log_btn)
        log_layout.addLayout(log_controls)

        tabs.addTab(log_tab, '📊 บันทึก')

    def log_message(self, message):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

    def update_balance(self):
        """Update balance display"""
        if self.bot:
            try:
                balance = self.bot.get_balance()
                self.balance_card.update_value(f"${balance:.2f}")
            except Exception as e:
                logging.error(f"Error updating balance: {e}")

    def connect_to_iq(self):
        """Connect to IQ Option"""
        email = self.email_input.text().strip()
        password = self.password_input.text()

        if not email or not password:
            self.log_message('❌ กรุณากรอกอีเมลและรหัสผ่าน')
            return

        self.connect_btn.setEnabled(False)
        self.connect_btn.setText('⏳ กำลังเชื่อมต่อ...')
        self.log_message(f'🔄 กำลังเชื่อมต่อ... Email: {email}')

        try:
            account_type = 'PRACTICE' if self.demo_account_radio.isChecked() else 'REAL'

            # Get trading settings
            settings = {
                'amount': self.amount_input.value(),
                'martingale_enabled': self.martingale_enabled.isChecked(),
                'martingale_multiplier': self.martingale_multiplier.value(),
                'max_martingale_steps': self.max_martingale_steps.value(),
                'pairs': [p.strip() for p in self.pairs_input.text().split(',') if p.strip()]
            }

            # Create bot instance
            self.bot = IQOptionBot(email, password, account_type, settings)

            # Connect
            if self.bot.connect():
                self.log_message('✅ เชื่อมต่อสำเร็จ!')
                self.status_card.update_value("ออนไลน์ ✓")
                self.start_btn.setEnabled(True)

                # Show balance
                balance = self.bot.get_balance()
                self.balance_card.update_value(f"${balance:.2f}")
                self.log_message(f'💰 ยอดเงิน: ${balance:.2f}')

                # Start balance update timer
                self.balance_timer.start(5000)  # Update every 5 seconds

            else:
                self.log_message('❌ การเชื่อมต่อล้มเหลว')
                self.status_card.update_value("ออฟไลน์ ✗")
                self.connect_btn.setEnabled(True)
                self.connect_btn.setText('🔌 เชื่อมต่อ (CONNECT)')

        except Exception as e:
            self.log_message(f'❌ เกิดข้อผิดพลาด: {str(e)}')
            logging.exception("Connection error:")
            self.status_card.update_value("ผิดพลาด ✗")
            self.connect_btn.setEnabled(True)
            self.connect_btn.setText('🔌 เชื่อมต่อ (CONNECT)')

    def start_trading(self):
        """Start trading bot"""
        if not self.bot:
            self.log_message('❌ กรุณาเชื่อมต่อก่อน')
            return

        self.log_message('▶️ เริ่มการเทรด...')
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.connect_btn.setEnabled(False)
        self.status_card.update_value("กำลังเทรด...")

        # Create and start trading thread
        self.trading_thread = TradingThread(self.bot)
        self.trading_thread.log_signal.connect(self.log_message)
        self.trading_thread.error_signal.connect(self.handle_trading_error)

        # Connect bot's log callback
        self.bot.set_log_callback(self.log_message)

        self.trading_thread.start()

    def stop_trading(self):
        """Stop trading bot"""
        if self.trading_thread and self.trading_thread.isRunning():
            self.log_message('⏹️ กำลังหยุดการเทรด...')
            self.trading_thread.stop()
            self.trading_thread.wait(5000)  # Wait max 5 seconds

            if self.trading_thread.isRunning():
                self.log_message('⚠️ การหยุดใช้เวลานานกว่าปกติ...')
                self.trading_thread.terminate()
                self.trading_thread.wait()

        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.connect_btn.setEnabled(True)
        self.connect_btn.setText('🔌 เชื่อมต่อ (CONNECT)')
        self.status_card.update_value("หยุดแล้ว")
        self.log_message('✅ หยุดการเทรดแล้ว')

    def handle_trading_error(self, error_msg):
        """Handle trading errors"""
        self.stop_trading()
        self.status_card.update_value("ผิดพลาด ✗")

    def closeEvent(self, event):
        """Handle window close event"""
        try:
            self.balance_timer.stop()

            if self.trading_thread and self.trading_thread.isRunning():
                self.log_message('⏸️ กำลังหยุดบอทก่อนปิดโปรแกรม...')
                self.trading_thread.stop()
                self.trading_thread.wait(3000)

                if self.trading_thread.isRunning():
                    self.trading_thread.terminate()
                    self.trading_thread.wait()

            event.accept()
        except Exception as e:
            logging.error(f"Error in closeEvent: {e}")
            event.accept()


def main():
    """Main application entry point"""
    try:
        app = QApplication(sys.argv)
        app.setStyle('Fusion')  # Use Fusion style for better appearance

        gui = IQOptionGUI()
        gui.show()

        sys.exit(app.exec_())
    except Exception as e:
        logging.exception("Application error:")
        print(f"เกิดข้อผิดพลาด: {e}")


if __name__ == '__main__':
    main()
