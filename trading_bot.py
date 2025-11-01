#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IQ Option Trading Bot Logic
ตรรกะการเทรดอัตโนมัติตามกลยุทธ์
"""

import time
from datetime import datetime
from iqoptionapi.stable_api import IQ_Option
import logging


class IQOptionBot:
    """IQ Option Trading Bot with trend analysis"""

    def __init__(self, email, password, account_type, settings):
        """
        Initialize the trading bot

        Args:
            email: IQ Option email
            password: IQ Option password
            account_type: 'PRACTICE' or 'REAL'
            settings: Trading settings dictionary
        """
        self.email = email
        self.password = password
        self.account_type = account_type
        self.settings = settings
        self.api = None
        self.is_trading = False
        self.log_callback = None
        self.martingale_step = 0

    def set_log_callback(self, callback):
        """Set callback function for logging"""
        self.log_callback = callback

    def log(self, message):
        """Log message"""
        logging.info(message)
        if self.log_callback:
            self.log_callback(message)

    def connect(self):
        """Connect to IQ Option API"""
        try:
            self.api = IQ_Option(self.email, self.password)
            check, reason = self.api.connect()

            if check:
                self.log(f"✅ เชื่อมต่อสำเร็จ")

                # Change to selected account type
                self.api.change_balance(self.account_type)
                time.sleep(1)

                return True
            else:
                self.log(f"❌ การเชื่อมต่อล้มเหลว: {reason}")
                return False

        except Exception as e:
            self.log(f"❌ ข้อผิดพลาดในการเชื่อมต่อ: {str(e)}")
            return False

    def get_balance(self):
        """Get current balance"""
        try:
            if self.api:
                balance = self.api.get_balance()
                return balance if balance else 0
            return 0
        except Exception as e:
            self.log(f"⚠️ ไม่สามารถดึงยอดเงินได้: {str(e)}")
            return 0

    def get_candles(self, pair, duration=60, count=15):
        """
        Get historical candles

        Args:
            pair: Currency pair (e.g., 'EURUSD-OTC')
            duration: Candle duration in seconds (default 60 = 1 minute)
            count: Number of candles to fetch

        Returns:
            List of candles with OHLCV data
        """
        try:
            self.api.start_candles_stream(pair, duration, count)
            time.sleep(2)
            candles = self.api.get_realtime_candles(pair, duration)

            # Get historical data if realtime not enough
            if not candles or len(candles) < count:
                end_time = time.time()
                candles_data = self.api.get_candles(pair, duration, count, end_time)
                return candles_data

            # Convert realtime candles to list
            candles_list = []
            for timestamp in sorted(candles.keys()):
                candles_list.append(candles[timestamp])

            return candles_list[-count:]

        except Exception as e:
            self.log(f"❌ ข้อผิดพลาดในการดึงข้อมูลแท่งเทียน {pair}: {str(e)}")
            return None

    def analyze_candles(self, candles):
        """
        Analyze candles for trend and pattern

        Args:
            candles: List of candle data

        Returns:
            Dictionary with analysis results
        """
        if not candles or len(candles) < 15:
            return None

        analysis = {
            'trend': None,  # 'up' or 'down'
            'green_candles': 0,
            'red_candles': 0,
            'low_volume': True,
            'low_wicks': True,
            'pattern': None,  # Number of opposite candles before trend candles
            'ratio_ok': False
        }

        green_count = 0
        red_count = 0
        total_volume = 0
        high_wick_count = 0

        # Count green and red candles
        for candle in candles:
            open_price = float(candle['open'])
            close_price = float(candle['close'])
            high_price = float(candle['max'])
            low_price = float(candle['min'])
            volume = float(candle.get('volume', 0))

            total_volume += volume

            # Determine candle color
            if close_price > open_price:
                green_count += 1
            elif close_price < open_price:
                red_count += 1

            # Check for wicks (high wicks indicate indecision)
            body = abs(close_price - open_price)
            upper_wick = high_price - max(open_price, close_price)
            lower_wick = min(open_price, close_price) - low_price

            if body > 0:
                wick_ratio = (upper_wick + lower_wick) / body
                if wick_ratio > 0.5:  # Wicks are more than 50% of body
                    high_wick_count += 1

        analysis['green_candles'] = green_count
        analysis['red_candles'] = red_count

        # Check if wicks are low (less than 30% of candles have high wicks)
        analysis['low_wicks'] = (high_wick_count / len(candles)) < 0.3

        # Determine trend based on 7:3 ratio
        total_candles = green_count + red_count
        if total_candles > 0:
            green_ratio = green_count / total_candles
            red_ratio = red_count / total_candles

            # Downtrend: Red > Green (7:3 = 0.7)
            if red_ratio >= 0.65:
                analysis['trend'] = 'down'
                analysis['ratio_ok'] = True

            # Uptrend: Green > Red (7:3 = 0.7)
            elif green_ratio >= 0.65:
                analysis['trend'] = 'up'
                analysis['ratio_ok'] = True

        # Analyze pattern: count opposite candles before trend continues
        if analysis['trend']:
            pattern_count = self.find_pattern(candles, analysis['trend'])
            analysis['pattern'] = pattern_count

        return analysis

    def find_pattern(self, candles, trend):
        """
        Find pattern: count opposite candles before trend candles appear

        Args:
            candles: List of candles
            trend: 'up' or 'down'

        Returns:
            Pattern count (number of opposite candles before trend candle)
        """
        patterns = []
        current_count = 0

        for i, candle in enumerate(candles):
            open_price = float(candle['open'])
            close_price = float(candle['close'])

            is_green = close_price > open_price
            is_red = close_price < open_price

            if trend == 'down':
                # Count green candles before red candle
                if is_green:
                    current_count += 1
                elif is_red and current_count > 0:
                    patterns.append(current_count)
                    current_count = 0
                else:
                    current_count = 0

            elif trend == 'up':
                # Count red candles before green candle
                if is_red:
                    current_count += 1
                elif is_green and current_count > 0:
                    patterns.append(current_count)
                    current_count = 0
                else:
                    current_count = 0

        # Return average pattern or most common pattern
        if patterns:
            return int(sum(patterns) / len(patterns))
        return 0

    def should_trade(self, pair):
        """
        Determine if we should trade on this pair

        Args:
            pair: Currency pair

        Returns:
            Tuple (should_trade, direction, analysis)
        """
        # Get 15 candles (15 minutes of 1-minute candles)
        candles = self.get_candles(pair, duration=60, count=15)

        if not candles:
            return False, None, None

        # Analyze candles
        analysis = self.analyze_candles(candles)

        if not analysis or not analysis['ratio_ok'] or not analysis['low_wicks']:
            return False, None, analysis

        # Check if pattern is valid
        if not analysis['pattern'] or analysis['pattern'] <= 0:
            return False, None, analysis

        # Get current market data to check pattern
        pattern_count = max(3, analysis['pattern'] + 3)  # At least 3 candles
        current_candles = self.get_candles(pair, duration=60, count=pattern_count)

        if not current_candles or len(current_candles) < max(3, analysis['pattern'] + 1):
            return False, None, analysis

        # Check recent candles for trading signal
        recent_candles = current_candles[-(analysis['pattern'] + 2):]

        if analysis['trend'] == 'down':
            # Count recent green candles
            green_count = sum(1 for c in recent_candles[:-1]
                            if float(c['close']) > float(c['open']))

            # If we have the expected number of green candles, trade RED (put)
            if green_count >= analysis['pattern']:
                # Check if green candles don't exceed pattern by more than 1
                if green_count <= analysis['pattern'] + 1:
                    return True, 'put', analysis

        elif analysis['trend'] == 'up':
            # Count recent red candles
            red_count = sum(1 for c in recent_candles[:-1]
                          if float(c['close']) < float(c['open']))

            # If we have the expected number of red candles, trade GREEN (call)
            if red_count >= analysis['pattern']:
                # Check if red candles don't exceed pattern by more than 1
                if red_count <= analysis['pattern'] + 1:
                    return True, 'call', analysis

        return False, None, analysis

    def place_trade(self, pair, direction, amount):
        """
        Place a trade

        Args:
            pair: Currency pair
            direction: 'call' or 'put'
            amount: Trade amount

        Returns:
            Trade result
        """
        try:
            # Trade for 1 minute
            status, order_id = self.api.buy(amount, pair, direction, 1)

            if status:
                self.log(f"✅ เปิดออเดอร์สำเร็จ: {pair} {direction.upper()} ${amount}")
                return True, order_id
            else:
                self.log(f"❌ เปิดออเดอร์ล้มเหลว: {pair}")
                return False, None

        except Exception as e:
            self.log(f"❌ ข้อผิดพลาดในการเทรด: {str(e)}")
            return False, None

    def wait_for_result(self, order_id):
        """
        Wait for trade result

        Args:
            order_id: Order ID

        Returns:
            'win' or 'loss'
        """
        try:
            # Wait for trade to close (1 minute + buffer)
            time.sleep(65)

            # Check result
            result = self.api.check_win_v3(order_id)

            if result > 0:
                self.log(f"🎉 ชนะ! กำไร: ${result:.2f}")
                return 'win', result
            else:
                self.log(f"😞 แพ้")
                return 'loss', 0

        except Exception as e:
            self.log(f"❌ ข้อผิดพลาดในการตรวจสอบผล: {str(e)}")
            return 'loss', 0

    def start_trading(self):
        """Start the trading bot"""
        self.is_trading = True
        self.log("🚀 เริ่มการเทรดอัตโนมัติ")

        if not self.api:
            self.log("❌ ไม่ได้เชื่อมต่อกับ API")
            self.is_trading = False
            return

        pairs = self.settings['pairs']
        base_amount = self.settings['amount']

        while self.is_trading:
            try:
                # Check if API is still connected
                if not self.api or not self.api.check_connect():
                    self.log("❌ การเชื่อมต่อ API ขาดหาย กำลังหยุดการเทรด...")
                    self.is_trading = False
                    break
                # Check each pair
                for pair in pairs:
                    if not self.is_trading:
                        break

                    self.log(f"\n🔍 กำลังวิเคราะห์ {pair}...")

                    # Check if we should trade
                    should_trade, direction, analysis = self.should_trade(pair)

                    if should_trade:
                        self.log(f"📊 พบสัญญาณเทรด! เทรนด์: {analysis['trend']}, " +
                               f"แท่งเขียว: {analysis['green_candles']}, " +
                               f"แท่งแดง: {analysis['red_candles']}, " +
                               f"รูปแบบ: {analysis['pattern']}")

                        # Calculate trade amount with Martingale
                        if self.settings['martingale_enabled'] and self.martingale_step > 0:
                            trade_amount = base_amount * (
                                self.settings['martingale_multiplier'] ** self.martingale_step
                            )
                        else:
                            trade_amount = base_amount

                        # Place trade
                        success, order_id = self.place_trade(pair, direction, trade_amount)

                        if success:
                            # Wait for result
                            result, profit = self.wait_for_result(order_id)

                            if result == 'win':
                                # Reset Martingale on win
                                self.martingale_step = 0
                                self.log(f"💰 ยอดเงิน: ${self.get_balance():.2f}")

                            elif result == 'loss':
                                # Increase Martingale step on loss
                                if self.settings['martingale_enabled']:
                                    if self.martingale_step < self.settings['max_martingale_steps']:
                                        self.martingale_step += 1
                                        self.log(f"📈 Martingale Step: {self.martingale_step}")
                                    else:
                                        # Reset after max steps
                                        self.martingale_step = 0
                                        self.log(f"🔄 รีเซ็ต Martingale")

                                self.log(f"💰 ยอดเงิน: ${self.get_balance():.2f}")

                            # Continue trading on this pair
                            continue

                    else:
                        if analysis:
                            self.log(f"⏭️ ข้าม {pair} - ไม่พบสัญญาณ (เทรนด์: {analysis.get('trend', 'ไม่ชัด')})")
                        else:
                            self.log(f"⏭️ ข้าม {pair} - ไม่สามารถวิเคราะห์ได้")

                # Wait before next cycle
                if self.is_trading:
                    self.log("⏸️ รอก่อนวงรอบถัดไป...")
                    time.sleep(30)

            except Exception as e:
                self.log(f"❌ เกิดข้อผิดพลาด: {str(e)}")
                time.sleep(10)

        self.log("⏹️ หยุดการเทรด")

    def stop_trading(self):
        """Stop the trading bot"""
        self.is_trading = False
