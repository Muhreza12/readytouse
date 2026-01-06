# user_dashboard.py - WITH SMART LOCAL AI! 🤖💚
from PyQt5 import QtWidgets, QtCore, QtGui
from app_db_fixed import get_connection, release_connection, end_session
import datetime
import requests
import random


class SmartLocalAI:
    """Smart local AI - no API key needed!"""
    
    @staticmethod
    def analyze_portfolio(portfolio_data, crypto_data):
        """Analyze portfolio and give insights"""
        if not portfolio_data:
            return "You don't have any coins in your portfolio yet! Click the Portfolio tab and add some coins to start tracking your investments. I recommend starting with Bitcoin (BTC) and Ethereum (ETH) for a solid foundation! 💼"
        
        total_invested = sum(p['amount'] * p['buy_price'] for p in portfolio_data)
        total_current = sum(p['amount'] * p['current_price'] for p in portfolio_data)
        total_pl = total_current - total_invested
        total_pl_percent = (total_pl / total_invested * 100) if total_invested > 0 else 0
        
        # Find best and worst performers
        best = max(portfolio_data, key=lambda x: x['pl_percent'])
        worst = min(portfolio_data, key=lambda x: x['pl_percent'])
        
        response = f"📊 PORTFOLIO ANALYSIS:\n\n"
        response += f"💰 Total Invested: ${total_invested:,.2f}\n"
        response += f"📈 Current Value: ${total_current:,.2f}\n"
        
        if total_pl >= 0:
            response += f"🚀 Profit: +${total_pl:,.2f} (+{total_pl_percent:.2f}%)\n\n"
            response += "Great job! Your portfolio is in profit! 🎉\n\n"
        else:
            response += f"📉 Loss: ${total_pl:,.2f} ({total_pl_percent:.2f}%)\n\n"
            response += "Don't worry, markets go up and down. Stay patient! 💪\n\n"
        
        response += f"🏆 Best Performer: {best['symbol']} ({best['pl_percent']:+.2f}%)\n"
        response += f"📊 Worst Performer: {worst['symbol']} ({worst['pl_percent']:+.2f}%)\n\n"
        
        # Recommendations
        response += "💡 RECOMMENDATIONS:\n"
        
        if len(portfolio_data) < 3:
            response += "- Consider diversifying into more coins (aim for 3-5)\n"
        
        if total_pl_percent > 50:
            response += "- Your gains are strong! Consider taking some profits\n"
        
        if total_pl_percent < -20:
            response += "- Consider dollar-cost averaging to lower your average buy price\n"
        
        # Check concentration
        btc_pct = sum(p['amount'] * p['current_price'] for p in portfolio_data if p['symbol'] == 'BTC') / total_current * 100 if total_current > 0 else 0
        if btc_pct > 70:
            response += "- Your portfolio is heavily concentrated in BTC. Consider diversifying.\n"
        
        return response
        
    @staticmethod
    def market_overview(crypto_data):
        """Give market overview"""
        if not crypto_data:
            return "Unable to fetch market data right now. Please check your internet connection! 🔄"
        
        gainers = [c for c in crypto_data if c['change_24h'] > 0]
        losers = [c for c in crypto_data if c['change_24h'] < 0]
        
        avg_change = sum(c['change_24h'] for c in crypto_data) / len(crypto_data)
        
        response = "📈 MARKET OVERVIEW (24H):\n\n"
        
        if avg_change > 5:
            response += "🔥 VERY BULLISH! Market is pumping hard!\n\n"
        elif avg_change > 2:
            response += "📈 BULLISH! Market showing positive momentum\n\n"
        elif avg_change > -2:
            response += "⚖️ NEUTRAL - Market is consolidating\n\n"
        elif avg_change > -5:
            response += "📉 BEARISH - Market correction in progress\n\n"
        else:
            response += "🐻 VERY BEARISH - Significant sell-off\n\n"
        
        response += f"Average Market Change: {avg_change:+.2f}%\n\n"
        
        if gainers:
            top_gainer = max(gainers, key=lambda x: x['change_24h'])
            response += f"🚀 Top Gainer: {top_gainer['symbol']} ({top_gainer['change_24h']:+.2f}%)\n"
        
        if losers:
            top_loser = min(losers, key=lambda x: x['change_24h'])
            response += f"📉 Top Loser: {top_loser['symbol']} ({top_loser['change_24h']:+.2f}%)\n"
        
        response += f"\n🟢 Winners: {len(gainers)}/{len(crypto_data)}\n"
        response += f"🔴 Losers: {len(losers)}/{len(crypto_data)}\n\n"
        
        # Market advice
        response += "💡 MARKET INSIGHT:\n"
        if avg_change > 3:
            response += "Strong buying momentum. Consider taking profits or waiting for pullback.\n"
        elif avg_change < -3:
            response += "Market is dipping. Good opportunity to buy quality coins at discount!\n"
        else:
            response += "Market is stable. Good time to accumulate slowly.\n"
        
        return response
        
    @staticmethod
    def trading_advice(crypto_data, portfolio_data):
        """Give trading advice"""
        response = "💡 TRADING ADVICE:\n\n"
        
        if not crypto_data:
            return "Unable to provide advice without market data. Please refresh! 🔄"
        
        # General advice based on market
        avg_change = sum(c['change_24h'] for c in crypto_data) / len(crypto_data)
        
        response += "GENERAL STRATEGY:\n"
        
        if avg_change > 5:
            response += "⚠️ Market is very hot! Be cautious of FOMO.\n"
            response += "- Consider taking partial profits\n"
            response += "- Don't chase pumps\n"
            response += "- Wait for pullbacks to add positions\n\n"
        elif avg_change > 2:
            response += "📈 Positive momentum, but stay disciplined.\n"
            response += "- Good time to hold positions\n"
            response += "- Add to winners gradually\n"
            response += "- Set stop losses\n\n"
        elif avg_change < -5:
            response += "🛒 BUYING OPPORTUNITY!\n"
            response += "- Market fear = opportunity\n"
            response += "- Buy quality coins at discount\n"
            response += "- Dollar-cost average your entries\n\n"
        else:
            response += "⚖️ Sideways market - be patient.\n"
            response += "- Good time to accumulate slowly\n"
            response += "- Don't overtrade\n"
            response += "- Focus on long-term holdings\n\n"
        
        # Specific coin recommendations
        response += "COIN-SPECIFIC:\n"
        
        btc = next((c for c in crypto_data if c['symbol'] == 'BTC'), None)
        if btc:
            if btc['change_24h'] > 3:
                response += f"BTC: Strong momentum ({btc['change_24h']:+.2f}%). Consider taking profits.\n"
            elif btc['change_24h'] < -3:
                response += f"BTC: Dipping ({btc['change_24h']:+.2f}%). Good accumulation opportunity!\n"
            else:
                response += f"BTC: Stable ({btc['change_24h']:+.2f}%). Continue holding.\n"
        
        eth = next((c for c in crypto_data if c['symbol'] == 'ETH'), None)
        if eth:
            if eth['change_24h'] > 5:
                response += f"ETH: Explosive move ({eth['change_24h']:+.2f}%)! Consider partial profit taking.\n"
            elif eth['change_24h'] < -5:
                response += f"ETH: Heavy dip ({eth['change_24h']:+.2f}%). Strong buy opportunity!\n"
        
        response += "\n⚠️ RISK MANAGEMENT:\n"
        response += "- Never invest more than you can afford to lose\n"
        response += "- Always use stop losses\n"
        response += "- Diversify across multiple coins\n"
        response += "- Take profits on the way up\n"
        
        return response
        
    @staticmethod
    def answer_question(question, crypto_data, portfolio_data):
        """Answer general crypto questions"""
        question_lower = question.lower()
        
        # Keyword detection
        if any(word in question_lower for word in ['buy', 'purchase', 'invest']):
            if 'btc' in question_lower or 'bitcoin' in question_lower:
                btc = next((c for c in crypto_data if c['symbol'] == 'BTC'), None)
                if btc:
                    if btc['change_24h'] > 3:
                        return f"BTC is currently pumping ({btc['change_24h']:+.2f}%)! If you're looking to buy, consider waiting for a small pullback around ${btc['price'] * 0.97:,.0f} for a better entry. Or dollar-cost average your entry over time. Always invest what you can afford to lose! 💰"
                    else:
                        return f"BTC is at ${btc['price']:,.0f} with {btc['change_24h']:+.2f}% 24h change. This could be a decent entry point. Consider starting with a small position and averaging in if it dips further. BTC is the king of crypto - solid long-term hold! 👑"
            
            elif 'eth' in question_lower or 'ethereum' in question_lower:
                eth = next((c for c in crypto_data if c['symbol'] == 'ETH'), None)
                if eth:
                    return f"ETH is at ${eth['price']:,.2f} ({eth['change_24h']:+.2f}% 24h). Ethereum is the #2 crypto and powers most DeFi/NFTs. Great for diversification alongside BTC. Consider accumulating on dips! 💎"
            
            else:
                return "When buying crypto:\n1. Start with BTC & ETH (safest)\n2. Only invest disposable income\n3. Use dollar-cost averaging\n4. Research before buying altcoins\n5. Store securely in wallet\n\nBuy the dips, sell the rips! 📈"
        
        elif any(word in question_lower for word in ['sell', 'take profit']):
            if portfolio_data:
                in_profit = [p for p in portfolio_data if p['pl_percent'] > 0]
                if in_profit:
                    best = max(in_profit, key=lambda x: x['pl_percent'])
                    return f"You have {len(in_profit)} coins in profit! Your best performer is {best['symbol']} ({best['pl_percent']:+.2f}%). Consider taking 25-50% profits on your winners and letting the rest ride. Never sell everything - always keep some position! 💰"
                else:
                    return "Your portfolio is currently in the red. Don't sell at a loss unless you need the money! Crypto is volatile - stay patient and wait for recovery. Consider averaging down on quality coins during dips. 💪"
            else:
                return "You don't have any positions yet! No need to worry about selling. Focus on building your portfolio first! 🚀"
        
        elif 'defi' in question_lower:
            return "DeFi (Decentralized Finance) = Banking without banks! 🏦\n\nKey concepts:\n- Lending/Borrowing (earn interest)\n- Decentralized Exchanges (trade without KYC)\n- Liquidity Pools (provide liquidity, earn fees)\n- Staking (lock tokens, earn rewards)\n- Smart Contracts (code is law)\n\nPopular DeFi coins: ETH, UNI, AAVE, COMP\n\nBe careful: High rewards = High risk! Start small! ⚠️"
        
        elif any(word in question_lower for word in ['nft', 'nfts']):
            return "NFTs (Non-Fungible Tokens) = Unique digital assets! 🎨\n\nWhat they are:\n- Digital art, collectibles, gaming items\n- Proof of ownership on blockchain\n- Can't be duplicated (non-fungible)\n\nUse cases:\n- Digital art collections\n- Gaming assets\n- Music/Video ownership\n- Virtual real estate\n\nPopular platforms: OpenSea, Rarible\n\nMost NFTs are on Ethereum! 🖼️"
        
        elif 'stake' in question_lower or 'staking' in question_lower:
            return "Staking = Locking your crypto to earn rewards! 💰\n\nHow it works:\n- Lock tokens in smart contract\n- Help secure the network\n- Earn passive income (APY)\n- Can usually unstake anytime\n\nBest for staking: ETH, SOL, ADA, DOT\n\nRewards: 4-12% APY typically\n\nRisks: Price volatility, smart contract bugs\n\nIt's like earning interest on crypto! 🏦"
        
        elif 'wallet' in question_lower:
            return "Crypto Wallets = Your digital bank! 👛\n\nTypes:\n1. Hot Wallets (online)\n   - MetaMask, Trust Wallet\n   - Convenient for trading\n   - Less secure\n\n2. Cold Wallets (offline)\n   - Ledger, Trezor (hardware)\n   - Most secure\n   - Best for large amounts\n\nGolden Rule: 'Not your keys, not your crypto'\n\nNever share your seed phrase! 🔐"
        
        elif 'dip' in question_lower or 'crash' in question_lower:
            return "Crypto dips are NORMAL and HEALTHY! 📉\n\nWhat to do:\n1. Don't panic sell! ❌\n2. View dips as buying opportunities ✅\n3. Check if it's market-wide or coin-specific\n4. Dollar-cost average on the way down\n5. Have cash ready for big dips\n\nRemember: 'Buy the dip, sell the rip!'\n\nBiggest gains come after biggest dips! 💪"
        
        elif '100k' in question_lower or 'moon' in question_lower:
            btc = next((c for c in crypto_data if c['symbol'] == 'BTC'), None)
            if btc:
                to_100k = ((100000 - btc['price']) / btc['price']) * 100
                return f"BTC to $100k? 🚀\n\nCurrent price: ${btc['price']:,.0f}\nNeeds: {to_100k:+.1f}% gain\n\nMy take:\n- Long-term: Very possible! ✅\n- Short-term: Depends on macro conditions\n- Historically BTC hits ATH every cycle\n\nJust HODL and be patient! Time in market > timing market! ⏰"
        
        elif any(word in question_lower for word in ['afraid', 'scared', 'worry']):
            return "Feeling nervous about crypto? That's normal! 😰\n\nTips to stay calm:\n1. Only invest what you can afford to lose\n2. Don't check prices every minute!\n3. Think long-term (years, not days)\n4. Zoom out - see the bigger picture\n5. Remember: Volatility = Opportunity\n\nCrypto is a wild ride, but historically it trends UP! Just HODL strong and trust the process! 💪🚀"
        
        elif 'diversif' in question_lower:
            return "Diversification = Don't put all eggs in one basket! 🥚\n\nIdeal portfolio:\n- 40-50% BTC (king of crypto)\n- 30-40% ETH (smart contract leader)\n- 20-30% Altcoins (higher risk/reward)\n\nAltcoin ideas:\n- Layer 1: SOL, ADA, DOT\n- DeFi: UNI, AAVE\n- Infrastructure: LINK, MATIC\n\nNever go all-in on one coin! Spread the risk! 📊"
        
        # Default response
        responses = [
            "Great question! Based on current market conditions, I'd say stay informed, manage risk, and think long-term. Crypto is volatile but has huge potential! 🚀",
            "Interesting! My advice: Do your own research (DYOR), never invest more than you can lose, and remember - patience is key in crypto! 💎",
            "Good thinking! The crypto market is unpredictable, but historically it rewards patience and discipline. Stay focused on your strategy! 💪",
            "That's a common question! Remember: Buy low, sell high, HODL through volatility, and always have a plan. You got this! 🎯"
        ]
        
        return random.choice(responses) + f"\n\nCurrent market is {sum(c['change_24h'] for c in crypto_data) / len(crypto_data):+.2f}% (24h avg). Stay sharp! 📊"


class CompactCryptoCard(QtWidgets.QFrame):
    """Compact crypto card"""
    
    COIN_EMOJIS = {
        'BTC': '₿', 'ETH': 'Ξ', 'BNB': '◆', 'SOL': '◎',
        'ADA': '₳', 'XRP': '✕', 'DOGE': 'Ð', 'DOT': '●'
    }
    
    COIN_COLORS = {
        'BTC': '#f7931a', 'ETH': '#627eea', 'BNB': '#f3ba2f', 'SOL': '#14f195',
        'ADA': '#0033ad', 'XRP': '#23292f', 'DOGE': '#c2a633', 'DOT': '#e6007a'
    }
    
    def __init__(self, name, symbol, price, change_24h, parent=None):
        super().__init__(parent)
        self.setFixedHeight(85)
        
        coin_color = self.COIN_COLORS.get(symbol, '#6366f1')
        
        if change_24h > 0:
            border_color = "#10b981"
            arrow = "▲"
        elif change_24h < 0:
            border_color = "#ef4444"
            arrow = "▼"
        else:
            border_color = "#6366f1"
            arrow = "●"
        
        self.setStyleSheet(f"""
            CompactCryptoCard {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1e1b4b, stop:1 #0f172a);
                border: 2px solid {border_color};
                border-radius: 12px;
            }}
        """)
        
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)
        
        logo = QtWidgets.QLabel(self.COIN_EMOJIS.get(symbol, '💰'))
        logo.setFixedSize(40, 40)
        logo.setAlignment(QtCore.Qt.AlignCenter)
        logo.setStyleSheet(f"""
            background: {coin_color};
            border-radius: 20px;
            font-size: 22px;
            color: white;
        """)
        layout.addWidget(logo)
        
        info_layout = QtWidgets.QVBoxLayout()
        info_layout.setSpacing(2)
        
        symbol_lbl = QtWidgets.QLabel(symbol)
        symbol_lbl.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {border_color};")
        info_layout.addWidget(symbol_lbl)
        
        if price >= 1000:
            price_str = f"${price:,.0f}"
        elif price >= 1:
            price_str = f"${price:,.2f}"
        else:
            price_str = f"${price:.4f}"
            
        price_lbl = QtWidgets.QLabel(price_str)
        price_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")
        info_layout.addWidget(price_lbl)
        
        sign = "+" if change_24h > 0 else ""
        change_lbl = QtWidgets.QLabel(f"{arrow} {sign}{change_24h:.2f}%")
        change_lbl.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {border_color};")
        info_layout.addWidget(change_lbl)
        
        layout.addLayout(info_layout)
        layout.addStretch()


class CompactCryptoGrid(QtWidgets.QWidget):
    """Compact crypto grid"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cards = []
        
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        header = QtWidgets.QHBoxLayout()
        
        title = QtWidgets.QLabel("💰 Live Crypto Prices")
        title.setStyleSheet("font-size: 16px; font-weight: 700; color: #f59e0b;")
        
        self.status = QtWidgets.QLabel("● Loading...")
        self.status.setStyleSheet("font-size: 10px; color: #10b981; font-weight: 600;")
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.status)
        layout.addLayout(header)
        
        self.grid_widget = QtWidgets.QWidget()
        self.grid_layout = QtWidgets.QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(8)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        
        layout.addWidget(self.grid_widget)
        
    def update_prices(self, crypto_data):
        for card in self.cards:
            card.deleteLater()
        self.cards.clear()
        
        for i, coin in enumerate(crypto_data):
            card = CompactCryptoCard(
                coin['name'],
                coin['symbol'],
                coin['price'],
                coin['change_24h']
            )
            self.cards.append(card)
            
            row = i // 4
            col = i % 4
            self.grid_layout.addWidget(card, row, col)
        
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.status.setText(f"● Updated: {now}")


class AddPortfolioDialog(QtWidgets.QDialog):
    """Dialog to add coin to portfolio"""
    def __init__(self, available_coins, parent=None):
        super().__init__(parent)
        self.setWindowTitle("💼 Add to Portfolio")
        self.setFixedSize(450, 350)
        
        self.setStyleSheet("""
            QDialog { background: #0a0f1e; }
            QLabel { color: #e0e7ff; font-size: 14px; }
            QComboBox {
                background: #1e1b4b;
                border: 2px solid #312e81;
                border-radius: 8px;
                padding: 10px;
                color: #e0e7ff;
                font-size: 14px;
            }
            QLineEdit {
                background: #1e1b4b;
                border: 2px solid #312e81;
                border-radius: 8px;
                padding: 10px;
                color: #e0e7ff;
                font-size: 14px;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #a855f7);
                color: white;
                border: none;
                padding: 12px;
                border-radius: 8px;
                font-weight: 600;
                font-size: 14px;
            }
            QPushButton:hover { background: #4f46e5; }
        """)
        
        layout = QtWidgets.QVBoxLayout(self)
        layout.setSpacing(16)
        
        title = QtWidgets.QLabel("📊 Add Coin to Portfolio")
        title.setStyleSheet("font-size: 20px; font-weight: 700; color: #a855f7; margin-bottom: 10px;")
        layout.addWidget(title)
        
        coin_label = QtWidgets.QLabel("Select Coin:")
        layout.addWidget(coin_label)
        
        self.coin_combo = QtWidgets.QComboBox()
        for coin in available_coins:
            self.coin_combo.addItem(f"{coin['symbol']} - {coin['name']}", coin)
        layout.addWidget(self.coin_combo)
        
        amount_label = QtWidgets.QLabel("Amount you own:")
        layout.addWidget(amount_label)
        
        self.amount_input = QtWidgets.QLineEdit()
        self.amount_input.setPlaceholderText("e.g., 0.5")
        layout.addWidget(self.amount_input)
        
        price_label = QtWidgets.QLabel("Buy Price (USD per coin):")
        layout.addWidget(price_label)
        
        self.price_input = QtWidgets.QLineEdit()
        self.price_input.setPlaceholderText("e.g., 50000")
        layout.addWidget(self.price_input)
        
        layout.addStretch()
        
        btn_layout = QtWidgets.QHBoxLayout()
        
        add_btn = QtWidgets.QPushButton("✅ Add")
        add_btn.clicked.connect(self.accept)
        add_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:1 #059669); }")
        
        cancel_btn = QtWidgets.QPushButton("❌ Cancel")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet("QPushButton { background: #64748b; }")
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def get_data(self):
        coin = self.coin_combo.currentData()
        amount = self.amount_input.text()
        buy_price = self.price_input.text()
        
        try:
            amount = float(amount)
            buy_price = float(buy_price)
            return {
                'coin_id': coin['id'],
                'coin_symbol': coin['symbol'],
                'coin_name': coin['name'],
                'amount': amount,
                'buy_price': buy_price
            }
        except ValueError:
            return None


class CyberUserDashboard(QtWidgets.QMainWindow):
    def __init__(self, username, session_id):
        super().__init__()
        self.username = username
        self.session_id = session_id
        self.user_id = None
        self.role = "user"
        self.crypto_prices = {}
        self.crypto_data = []
        self.portfolio_data = []
        self.ai = SmartLocalAI()  # LOCAL AI!
        
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, role FROM users WHERE username = %s", (username,))
            result = cur.fetchone()
            if result:
                self.user_id = result[0]
                self.role = result[1]
            cur.close()
            release_connection(conn)
        except Exception as e:
            print(f"Error: {e}")
        
        self.setWindowTitle(f"🔮 Crypto Insight - {username}")
        self.setGeometry(100, 50, 1400, 850)
        self.setMinimumSize(1200, 700)
        
        self.apply_style()
        self.setup_ui()
        self.load_articles()
        self.load_crypto()
        self.load_portfolio()
        self.load_chat_messages()
        
        # Auto-refresh
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.auto_refresh)
        self.timer.start(5000)
        
    def apply_style(self):
        self.setStyleSheet("""
            QMainWindow { background: #0a0f1e; }
            QWidget { background: transparent; color: #e0e7ff; font-family: 'Segoe UI'; }
            QTabWidget::pane { background: #1e1b4b; border-radius: 12px; border: 2px solid #312e81; }
            QTabBar::tab {
                background: #1e1b4b;
                color: #94a3b8;
                padding: 12px 24px;
                margin-right: 4px;
                border-radius: 8px 8px 0 0;
                font-weight: 600;
                font-size: 14px;
            }
            QTabBar::tab:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #a855f7);
                color: white;
            }
            QTabBar::tab:hover:!selected { background: #312e81; }
            QListWidget {
                background: #1e1b4b;
                border: 2px solid #312e81;
                border-radius: 12px;
                color: #e0e7ff;
                padding: 12px;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 20px;
                margin: 8px 0;
                border-radius: 10px;
            }
            QListWidget::item:hover { background: #312e81; }
            QListWidget::item:selected { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #a855f7); }
            QPushButton { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #a855f7); 
                color: white;
                border: none;
                padding: 14px 28px;
                border-radius: 10px;
                font-weight: 700;
                font-size: 14px;
            }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4f46e5, stop:1 #9333ea); }
            QTextEdit { 
                background: #1e1b4b;
                border: 2px solid #312e81;
                border-radius: 8px;
                padding: 12px;
                color: #e0e7ff;
                font-size: 14px;
            }
            QLineEdit {
                background: #1e1b4b;
                border: 2px solid #312e81;
                border-radius: 8px;
                padding: 12px;
                color: #e0e7ff;
                font-size: 14px;
            }
        """)
        
    def setup_ui(self):
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QVBoxLayout(central)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QtWidgets.QFrame()
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:0.5 #a855f7, stop:1 #ec4899);
                border-radius: 16px;
                padding: 16px;
            }
        """)
        h_layout = QtWidgets.QHBoxLayout(header)
        
        title = QtWidgets.QLabel("🔮 CRYPTO INSIGHT")
        title.setStyleSheet("font-size: 28px; font-weight: 900; color: white;")
        
        subtitle = QtWidgets.QLabel(f"{self.username} | {self.role.upper()}")
        subtitle.setStyleSheet("font-size: 12px; color: rgba(255,255,255,0.9); font-weight: 600;")
        
        h_layout.addWidget(title)
        h_layout.addStretch()
        h_layout.addWidget(subtitle)
        layout.addWidget(header)
        
        # Crypto Grid
        self.crypto_grid = CompactCryptoGrid()
        layout.addWidget(self.crypto_grid)
        
        # Divider
        divider = QtWidgets.QFrame()
        divider.setFrameShape(QtWidgets.QFrame.HLine)
        divider.setStyleSheet("background: #312e81; max-height: 2px;")
        layout.addWidget(divider)
        
        # Tabs
        self.tabs = QtWidgets.QTabWidget()
        
        self.setup_articles_tab()
        self.setup_portfolio_tab()
        self.setup_chat_tab()
        self.setup_ai_assistant_tab()
        
        layout.addWidget(self.tabs)
        
        # Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        
        logout = QtWidgets.QPushButton("🚪 Logout")
        logout.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:1 #dc2626); }")
        logout.clicked.connect(self.logout)
        
        btn_layout.addStretch()
        btn_layout.addWidget(logout)
        
        layout.addLayout(btn_layout)
        
    def setup_articles_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(12)
        
        article_header = QtWidgets.QHBoxLayout()
        
        article_label = QtWidgets.QLabel("📰 Latest Articles")
        article_label.setStyleSheet("font-size: 24px; font-weight: 900; color: #a855f7;")
        
        article_header.addWidget(article_label)
        article_header.addStretch()
        layout.addLayout(article_header)
        
        self.article_list = QtWidgets.QListWidget()
        self.article_list.itemDoubleClicked.connect(self.view_article)
        layout.addWidget(self.article_list)
        
        btn_layout = QtWidgets.QHBoxLayout()
        
        refresh = QtWidgets.QPushButton("🔄 Refresh")
        refresh.clicked.connect(self.load_articles)
        refresh.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:1 #059669); }")
        
        view = QtWidgets.QPushButton("👁️ View")
        view.clicked.connect(self.view_selected)
        
        btn_layout.addWidget(refresh)
        btn_layout.addWidget(view)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.tabs.addTab(tab, "📰 Articles")
        
    def setup_portfolio_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(12)
        
        stats_frame = QtWidgets.QFrame()
        stats_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e1b4b, stop:1 #0f172a);
                border: 2px solid #312e81;
                border-radius: 12px;
                padding: 20px;
            }
        """)
        stats_layout = QtWidgets.QHBoxLayout(stats_frame)
        
        self.total_invested_lbl = QtWidgets.QLabel("Total Invested:\n$0.00")
        self.total_invested_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #94a3b8;")
        
        self.current_value_lbl = QtWidgets.QLabel("Current Value:\n$0.00")
        self.current_value_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #e0e7ff;")
        
        self.total_pl_lbl = QtWidgets.QLabel("Profit/Loss:\n$0.00 (0%)")
        self.total_pl_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #10b981;")
        
        stats_layout.addWidget(self.total_invested_lbl)
        stats_layout.addWidget(self.current_value_lbl)
        stats_layout.addWidget(self.total_pl_lbl)
        stats_layout.addStretch()
        
        layout.addWidget(stats_frame)
        
        portfolio_header = QtWidgets.QHBoxLayout()
        
        portfolio_label = QtWidgets.QLabel("💼 My Holdings")
        portfolio_label.setStyleSheet("font-size: 20px; font-weight: 700; color: #f59e0b;")
        
        portfolio_header.addWidget(portfolio_label)
        portfolio_header.addStretch()
        layout.addLayout(portfolio_header)
        
        self.portfolio_list = QtWidgets.QListWidget()
        layout.addWidget(self.portfolio_list)
        
        btn_layout = QtWidgets.QHBoxLayout()
        
        add_btn = QtWidgets.QPushButton("➕ Add Coin")
        add_btn.clicked.connect(self.add_to_portfolio)
        add_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:1 #059669); }")
        
        refresh_btn = QtWidgets.QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_portfolio)
        
        remove_btn = QtWidgets.QPushButton("🗑️ Remove")
        remove_btn.clicked.connect(self.remove_from_portfolio)
        remove_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:1 #dc2626); }")
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addWidget(remove_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.tabs.addTab(tab, "💼 Portfolio")
        
    def setup_chat_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(12)
        
        chat_header = QtWidgets.QHBoxLayout()
        
        chat_label = QtWidgets.QLabel("💬 Community Chat")
        chat_label.setStyleSheet("font-size: 24px; font-weight: 900; color: #10b981;")
        
        self.online_count = QtWidgets.QLabel("🟢 Active")
        self.online_count.setStyleSheet("font-size: 12px; color: #10b981; font-weight: 600;")
        
        chat_header.addWidget(chat_label)
        chat_header.addStretch()
        chat_header.addWidget(self.online_count)
        layout.addLayout(chat_header)
        
        self.chat_list = QtWidgets.QListWidget()
        self.chat_list.setStyleSheet("""
            QListWidget::item { 
                padding: 12px; 
                margin: 4px 0; 
                border-left: 4px solid #6366f1;
            }
        """)
        layout.addWidget(self.chat_list)
        
        input_layout = QtWidgets.QHBoxLayout()
        
        self.chat_input = QtWidgets.QLineEdit()
        self.chat_input.setPlaceholderText("Type message... (Press Enter)")
        self.chat_input.returnPressed.connect(self.send_chat_message)
        
        send_btn = QtWidgets.QPushButton("📤 Send")
        send_btn.clicked.connect(self.send_chat_message)
        send_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:1 #059669); }")
        
        input_layout.addWidget(self.chat_input)
        input_layout.addWidget(send_btn)
        
        layout.addLayout(input_layout)
        
        btn_layout = QtWidgets.QHBoxLayout()
        
        refresh_chat = QtWidgets.QPushButton("🔄 Refresh")
        refresh_chat.clicked.connect(self.load_chat_messages)
        
        delete_msg = QtWidgets.QPushButton("🗑️ Delete")
        delete_msg.clicked.connect(self.delete_chat_message)
        delete_msg.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:1 #dc2626); }")
        
        btn_layout.addWidget(refresh_chat)
        btn_layout.addWidget(delete_msg)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.tabs.addTab(tab, "💬 Chat")
        
    def setup_ai_assistant_tab(self):
        """AI Assistant tab"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(12)
        
        # AI Header
        ai_header = QtWidgets.QFrame()
        ai_header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #a855f7, stop:1 #ec4899);
                border-radius: 12px;
                padding: 16px;
            }
        """)
        h_layout = QtWidgets.QVBoxLayout(ai_header)
        
        title = QtWidgets.QLabel("🤖 AI CRYPTO ASSISTANT")
        title.setStyleSheet("font-size: 22px; font-weight: 900; color: white;")
        title.setAlignment(QtCore.Qt.AlignCenter)
        
        subtitle = QtWidgets.QLabel("Your Smart Crypto Advisor - Ask me anything!")
        subtitle.setStyleSheet("font-size: 12px; color: rgba(255,255,255,0.9); font-weight: 600;")
        subtitle.setAlignment(QtCore.Qt.AlignCenter)
        
        h_layout.addWidget(title)
        h_layout.addWidget(subtitle)
        
        layout.addWidget(ai_header)
        
        # Quick Actions
        quick_layout = QtWidgets.QHBoxLayout()
        
        analyze_btn = QtWidgets.QPushButton("📊 Analyze Portfolio")
        analyze_btn.clicked.connect(self.ai_analyze_portfolio)
        analyze_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #a855f7, stop:1 #ec4899); font-size: 12px; padding: 10px; }")
        
        market_btn = QtWidgets.QPushButton("📈 Market Overview")
        market_btn.clicked.connect(self.ai_market_overview)
        market_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:1 #059669); font-size: 12px; padding: 10px; }")
        
        advice_btn = QtWidgets.QPushButton("💡 Trading Advice")
        advice_btn.clicked.connect(self.ai_trading_advice)
        advice_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f59e0b, stop:1 #d97706); font-size: 12px; padding: 10px; }")
        
        quick_layout.addWidget(analyze_btn)
        quick_layout.addWidget(market_btn)
        quick_layout.addWidget(advice_btn)
        
        layout.addLayout(quick_layout)
        
        # Chat history
        self.ai_chat_list = QtWidgets.QListWidget()
        self.ai_chat_list.setStyleSheet("""
            QListWidget::item { 
                padding: 14px; 
                margin: 6px 0; 
                border-radius: 8px;
            }
        """)
        layout.addWidget(self.ai_chat_list)
        
        # Input
        input_layout = QtWidgets.QHBoxLayout()
        
        self.ai_input = QtWidgets.QLineEdit()
        self.ai_input.setPlaceholderText("Ask me about crypto... (Press Enter)")
        self.ai_input.returnPressed.connect(self.ask_ai)
        
        ask_btn = QtWidgets.QPushButton("🤖 Ask AI")
        ask_btn.clicked.connect(self.ask_ai)
        ask_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #a855f7, stop:1 #ec4899); }")
        
        input_layout.addWidget(self.ai_input)
        input_layout.addWidget(ask_btn)
        
        layout.addLayout(input_layout)
        
        # Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        
        clear_btn = QtWidgets.QPushButton("🗑️ Clear Chat")
        clear_btn.clicked.connect(self.ai_chat_list.clear)
        clear_btn.setStyleSheet("QPushButton { background: #64748b; }")
        
        btn_layout.addWidget(clear_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.tabs.addTab(tab, "🤖 AI")
        
    def ask_ai(self):
        """Ask LOCAL AI"""
        question = self.ai_input.text().strip()
        
        if not question:
            return
        
        # Add user message
        user_msg = f"👤 YOU: {question}"
        user_item = QtWidgets.QListWidgetItem(user_msg)
        user_item.setBackground(QtGui.QBrush(QtGui.QColor("#312e81")))
        self.ai_chat_list.addItem(user_item)
        
        self.ai_input.clear()
        
        # Get AI response (LOCAL!)
        response = self.ai.answer_question(question, self.crypto_data, self.portfolio_data)
        
        # Add AI response
        ai_msg = f"🤖 AI: {response}"
        ai_item = QtWidgets.QListWidgetItem(ai_msg)
        ai_item.setForeground(QtGui.QBrush(QtGui.QColor("#10b981")))
        ai_item.setBackground(QtGui.QBrush(QtGui.QColor("#1e1b4b")))
        self.ai_chat_list.addItem(ai_item)
        self.ai_chat_list.scrollToBottom()
        
    def ai_analyze_portfolio(self):
        """AI analyzes portfolio"""
        response = self.ai.analyze_portfolio(self.portfolio_data, self.crypto_data)
        
        ai_msg = f"🤖 AI: {response}"
        ai_item = QtWidgets.QListWidgetItem(ai_msg)
        ai_item.setForeground(QtGui.QBrush(QtGui.QColor("#10b981")))
        ai_item.setBackground(QtGui.QBrush(QtGui.QColor("#1e1b4b")))
        self.ai_chat_list.addItem(ai_item)
        self.ai_chat_list.scrollToBottom()
        
    def ai_market_overview(self):
        """AI market overview"""
        response = self.ai.market_overview(self.crypto_data)
        
        ai_msg = f"🤖 AI: {response}"
        ai_item = QtWidgets.QListWidgetItem(ai_msg)
        ai_item.setForeground(QtGui.QBrush(QtGui.QColor("#10b981")))
        ai_item.setBackground(QtGui.QBrush(QtGui.QColor("#1e1b4b")))
        self.ai_chat_list.addItem(ai_item)
        self.ai_chat_list.scrollToBottom()
        
    def ai_trading_advice(self):
        """AI trading advice"""
        response = self.ai.trading_advice(self.crypto_data, self.portfolio_data)
        
        ai_msg = f"🤖 AI: {response}"
        ai_item = QtWidgets.QListWidgetItem(ai_msg)
        ai_item.setForeground(QtGui.QBrush(QtGui.QColor("#10b981")))
        ai_item.setBackground(QtGui.QBrush(QtGui.QColor("#1e1b4b")))
        self.ai_chat_list.addItem(ai_item)
        self.ai_chat_list.scrollToBottom()
            
    def load_crypto(self):
        try:
            url = "https://api.coingecko.com/api/v3/coins/markets"
            params = {
                "vs_currency": "usd",
                "ids": "bitcoin,ethereum,binancecoin,solana,cardano,ripple,dogecoin,polkadot",
                "order": "market_cap_desc",
                "sparkline": "false",
                "price_change_percentage": "24h"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            self.crypto_data = []
            for coin in data:
                self.crypto_data.append({
                    'id': coin['id'],
                    'name': coin['name'],
                    'symbol': coin['symbol'].upper(),
                    'price': coin['current_price'],
                    'change_24h': coin.get('price_change_percentage_24h', 0)
                })
                self.crypto_prices[coin['id']] = coin['current_price']
            
            self.crypto_grid.update_prices(self.crypto_data)
            
        except Exception as e:
            print(f"API error: {e}")
            
    def load_articles(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                SELECT a.id, a.title, a.created_at, a.author_username,
                       (SELECT COUNT(*) FROM article_likes WHERE article_id = a.id) as likes,
                       (SELECT COUNT(*) FROM comments WHERE article_id = a.id AND is_deleted = FALSE) as comments
                FROM articles a
                ORDER BY a.created_at DESC
                LIMIT 50
            """)
            
            articles = cur.fetchall()
            self.article_list.clear()
            
            for aid, title, created_at, author, likes, comments in articles:
                item_text = f"📰 {title}\n"
                item_text += f"   ✍️ {author or 'Unknown'}"
                if created_at:
                    date_str = created_at.strftime("%Y-%m-%d %H:%M") if hasattr(created_at, 'strftime') else str(created_at)[:16]
                    item_text += f" | 📅 {date_str}"
                item_text += f"\n   ❤️ {likes} | 💬 {comments}"
                
                item = QtWidgets.QListWidgetItem(item_text)
                item.setData(QtCore.Qt.UserRole, aid)
                self.article_list.addItem(item)
            
            cur.close()
            release_connection(conn)
                
        except Exception as e:
            print(f"Error: {e}")
            
    def load_portfolio(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                SELECT id, coin_id, coin_symbol, coin_name, amount, buy_price
                FROM user_portfolios
                WHERE username = %s
                ORDER BY created_at DESC
            """, (self.username,))
            
            portfolio = cur.fetchall()
            self.portfolio_list.clear()
            self.portfolio_data = []
            
            total_invested = 0
            total_current_value = 0
            
            for pid, coin_id, symbol, name, amount, buy_price in portfolio:
                current_price = self.crypto_prices.get(coin_id, buy_price)
                
                invested = float(amount) * float(buy_price)
                current_value = float(amount) * current_price
                pl = current_value - invested
                pl_percent = (pl / invested * 100) if invested > 0 else 0
                
                total_invested += invested
                total_current_value += current_value
                
                # Store for AI
                self.portfolio_data.append({
                    'symbol': symbol,
                    'amount': float(amount),
                    'buy_price': float(buy_price),
                    'current_price': current_price,
                    'pl_percent': pl_percent
                })
                
                if pl >= 0:
                    pl_color = "#10b981"
                    arrow = "📈"
                else:
                    pl_color = "#ef4444"
                    arrow = "📉"
                
                item_text = f"{symbol} - {name}\n"
                item_text += f"   Amount: {amount} | Buy: ${buy_price:,.2f} | Now: ${current_price:,.2f}\n"
                item_text += f"   Value: ${current_value:,.2f} | {arrow} P/L: ${pl:,.2f} ({pl_percent:+.2f}%)"
                
                item = QtWidgets.QListWidgetItem(item_text)
                item.setData(QtCore.Qt.UserRole, pid)
                item.setForeground(QtGui.QBrush(QtGui.QColor(pl_color)))
                self.portfolio_list.addItem(item)
            
            total_pl = total_current_value - total_invested
            total_pl_percent = (total_pl / total_invested * 100) if total_invested > 0 else 0
            
            self.total_invested_lbl.setText(f"Total Invested:\n${total_invested:,.2f}")
            self.current_value_lbl.setText(f"Current Value:\n${total_current_value:,.2f}")
            
            pl_color = "#10b981" if total_pl >= 0 else "#ef4444"
            self.total_pl_lbl.setText(f"Profit/Loss:\n${total_pl:,.2f} ({total_pl_percent:+.2f}%)")
            self.total_pl_lbl.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {pl_color};")
            
            cur.close()
            release_connection(conn)
            
        except Exception as e:
            print(f"Error: {e}")
            
    def load_chat_messages(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                SELECT id, username, message, created_at
                FROM community_messages
                WHERE is_deleted = FALSE
                ORDER BY created_at DESC
                LIMIT 50
            """)
            
            messages = cur.fetchall()
            self.chat_list.clear()
            
            for msg_id, username, message, created_at in reversed(messages):
                time_str = created_at.strftime("%H:%M") if hasattr(created_at, 'strftime') else str(created_at)[11:16]
                
                if username == self.username:
                    item_text = f"👤 YOU - {time_str}\n💬 {message}"
                    item = QtWidgets.QListWidgetItem(item_text)
                    item.setForeground(QtGui.QBrush(QtGui.QColor("#10b981")))
                else:
                    item_text = f"👤 {username} - {time_str}\n💬 {message}"
                    item = QtWidgets.QListWidgetItem(item_text)
                
                item.setData(QtCore.Qt.UserRole, (msg_id, username))
                self.chat_list.addItem(item)
            
            self.chat_list.scrollToBottom()
            
            cur.close()
            release_connection(conn)
            
        except Exception as e:
            print(f"Error: {e}")
            
    def send_chat_message(self):
        message = self.chat_input.text().strip()
        
        if not message:
            return
        
        if len(message) > 500:
            QtWidgets.QMessageBox.warning(self, "Too Long", "Max 500 characters")
            return
        
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                INSERT INTO community_messages (username, message, created_at, is_deleted)
                VALUES (%s, %s, %s, FALSE)
            """, (self.username, message, datetime.datetime.now()))
            
            conn.commit()
            cur.close()
            release_connection(conn)
            
            self.chat_input.clear()
            self.load_chat_messages()
            
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", str(e))
            
    def delete_chat_message(self):
        current = self.chat_list.currentItem()
        if not current:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Select message")
            return
        
        msg_id, username = current.data(QtCore.Qt.UserRole)
        
        if username != self.username:
            QtWidgets.QMessageBox.warning(self, "Not Allowed", "Only delete your own messages")
            return
        
        reply = QtWidgets.QMessageBox.question(self, "Delete", "Delete?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            try:
                conn = get_connection()
                cur = conn.cursor()
                
                cur.execute("UPDATE community_messages SET is_deleted = TRUE WHERE id = %s", (msg_id,))
                
                conn.commit()
                cur.close()
                release_connection(conn)
                
                self.load_chat_messages()
                
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", str(e))
                
    def add_to_portfolio(self):
        available_coins = [
            {'id': 'bitcoin', 'symbol': 'BTC', 'name': 'Bitcoin'},
            {'id': 'ethereum', 'symbol': 'ETH', 'name': 'Ethereum'},
            {'id': 'binancecoin', 'symbol': 'BNB', 'name': 'Binance Coin'},
            {'id': 'solana', 'symbol': 'SOL', 'name': 'Solana'},
            {'id': 'cardano', 'symbol': 'ADA', 'name': 'Cardano'},
            {'id': 'ripple', 'symbol': 'XRP', 'name': 'Ripple'},
            {'id': 'dogecoin', 'symbol': 'DOGE', 'name': 'Dogecoin'},
            {'id': 'polkadot', 'symbol': 'DOT', 'name': 'Polkadot'}
        ]
        
        dialog = AddPortfolioDialog(available_coins, self)
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            data = dialog.get_data()
            if data:
                try:
                    conn = get_connection()
                    cur = conn.cursor()
                    
                    cur.execute("""
                        INSERT INTO user_portfolios (username, coin_id, coin_symbol, coin_name, amount, buy_price, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (self.username, data['coin_id'], data['coin_symbol'], data['coin_name'], data['amount'], data['buy_price'], datetime.datetime.now()))
                    
                    conn.commit()
                    cur.close()
                    release_connection(conn)
                    
                    QtWidgets.QMessageBox.information(self, "✅ Success", "Added!")
                    self.load_portfolio()
                    
                except Exception as e:
                    QtWidgets.QMessageBox.critical(self, "Error", str(e))
            else:
                QtWidgets.QMessageBox.warning(self, "Invalid", "Enter valid values")
                
    def remove_from_portfolio(self):
        current = self.portfolio_list.currentItem()
        if not current:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Select coin")
            return
        
        portfolio_id = current.data(QtCore.Qt.UserRole)
        
        reply = QtWidgets.QMessageBox.question(self, "Remove", "Remove?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            try:
                conn = get_connection()
                cur = conn.cursor()
                
                cur.execute("DELETE FROM user_portfolios WHERE id = %s", (portfolio_id,))
                
                conn.commit()
                cur.close()
                release_connection(conn)
                
                self.load_portfolio()
                
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", str(e))
                
    def auto_refresh(self):
        current_tab = self.tabs.currentIndex()
        
        if not hasattr(self, 'refresh_counter'):
            self.refresh_counter = 0
        
        self.refresh_counter += 1
        
        if self.refresh_counter >= 6:
            self.load_crypto()
            if current_tab == 1:
                self.load_portfolio()
            self.refresh_counter = 0
        
        if current_tab == 2:
            self.load_chat_messages()
            
    def view_selected(self):
        current = self.article_list.currentItem()
        if current:
            self.view_article(current)
        else:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Select article")
            
    def view_article(self, item):
        article_id = item.data(QtCore.Qt.UserRole)
        
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                SELECT a.id, a.title, a.content, a.created_at, a.author_username,
                       (SELECT COUNT(*) FROM article_likes WHERE article_id = a.id) as likes,
                       (SELECT COUNT(*) FROM comments WHERE article_id = a.id AND is_deleted = FALSE) as comments,
                       EXISTS(SELECT 1 FROM article_likes WHERE article_id = a.id AND username = %s) as is_liked,
                       EXISTS(SELECT 1 FROM bookmarks WHERE article_id = a.id AND username = %s) as is_bookmarked
                FROM articles a
                WHERE a.id = %s
            """, (self.username, self.username, article_id))
            
            result = cur.fetchone()
            if not result:
                QtWidgets.QMessageBox.warning(self, "Not Found", "Not found")
                return
            
            aid, title, content, created_at, author, likes, comments, is_liked, is_bookmarked = result
            
            cur.close()
            release_connection(conn)
            
            from article_dialog import ArticleViewDialog
            dialog = ArticleViewDialog(aid, title, content, author, created_at, likes, comments, is_liked, is_bookmarked, self.username, self)
            dialog.exec_()
            self.load_articles()
            
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", str(e))
            
    def logout(self):
        reply = QtWidgets.QMessageBox.question(self, "Logout", "Sure?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            try:
                if self.user_id:
                    end_session(self.user_id)
            except:
                pass
            self.close()


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    
    window = CyberUserDashboard("testuser", 12345)
    window.show()
    
    sys.exit(app.exec_())