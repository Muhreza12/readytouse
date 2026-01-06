"""
Integrated Admin Dashboard - Compatible with existing SQLite + Railway PostgreSQL
Merges monitoring and moderation features
"""
import sys
import time
import datetime
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QTableWidgetItem

# Import existing functions
try:
    from app_db_fixed import (
        connect, ban_user, unban_user, change_user_role,
        delete_user, get_user_stats, get_all_users_with_ban_status
    )
except ImportError:
    print("Warning: app_db_fixed.py not found")

# Import Railway config
try:
    from railway_config import get_railway_db
    RAILWAY_AVAILABLE = True
except ImportError:
    RAILWAY_AVAILABLE = False
    print("Warning: Railway PostgreSQL not configured")


class IntegratedAdminDashboard(QtWidgets.QMainWindow):
    """Integrated Dashboard with SQLite + Railway PostgreSQL"""
    
    def __init__(self, admin_id=1, admin_username="admin"):
        super().__init__()
        self.admin_id = admin_id
        self.admin_username = admin_username
        self.railway_db = None
        self.all_users = []
        
        # Try initialize Railway DB
        if RAILWAY_AVAILABLE:
            try:
                self.railway_db = get_railway_db()
                self.railway_db.create_tables()
                print("✓ Railway PostgreSQL connected")
            except Exception as e:
                print(f"⚠ Railway PostgreSQL not available: {e}")
                self.railway_db = None
        
        self.init_ui()
        
        # Auto-refresh timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_data)
        self.refresh_timer.start(5000)
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("◢◣ CYBER ADMIN CONTROL - INTEGRATED ◣◢")
        self.setGeometry(100, 50, 1400, 900)
        
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QtWidgets.QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Tabs
        self.tabs = QtWidgets.QTabWidget()
        self.tabs.setObjectName("cyberpunkTabs")
        
        # Tab 1: User Management (dari admin_dashboard.py)
        self.user_tab = self.create_user_management_tab()
        self.tabs.addTab(self.user_tab, "◢ USER MANAGEMENT")
        
        # Tab 2: Railway SQL Executor (jika tersedia)
        if self.railway_db:
            self.query_tab = self.create_query_tab()
            self.tabs.addTab(self.query_tab, "◣ SQL EXECUTOR")
        
        # Tab 3: Tracking (Railway)
        if self.railway_db:
            self.tracking_tab = self.create_tracking_tab()
            self.tabs.addTab(self.tracking_tab, "◢ USER TRACKING")
        
        main_layout.addWidget(self.tabs)
        
        # Status bar
        self.status_label = QtWidgets.QLabel(
            f"◢ SYSTEM ONLINE | SQLite: ✅ | Railway: {'✅' if self.railway_db else '❌'} ◣"
        )
        self.status_label.setObjectName("statusBar")
        main_layout.addWidget(self.status_label)
        
        self.apply_stylesheet()
        
        # Load initial data
        self.load_users()
        if self.railway_db:
            self.refresh_tracking()
    
    def create_header(self):
        """Create header"""
        header = QtWidgets.QFrame()
        header.setObjectName("headerFrame")
        header.setFixedHeight(80)
        
        layout = QtWidgets.QHBoxLayout(header)
        layout.setContentsMargins(20, 10, 20, 10)
        
        # Logo
        logo = QtWidgets.QLabel("◢◣")
        logo.setObjectName("logoSymbol")
        
        title = QtWidgets.QLabel("CYBER ADMIN CONTROL")
        title.setObjectName("titleText")
        
        admin_info = QtWidgets.QLabel(f"ADMIN: {self.admin_username}")
        admin_info.setObjectName("adminInfo")
        
        self.time_label = QtWidgets.QLabel()
        self.time_label.setObjectName("timeLabel")
        self.update_time()
        
        self.clock_timer = QTimer()
        self.clock_timer.timeout.connect(self.update_time)
        self.clock_timer.start(1000)
        
        layout.addWidget(logo)
        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(admin_info)
        layout.addWidget(self.time_label)
        
        return header
    
    def update_time(self):
        """Update time"""
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.time_label.setText(f"◢ {current_time} ◣")
    
    def create_user_management_tab(self):
        """User management tab (from existing admin_dashboard)"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Search panel
        search_panel = QtWidgets.QFrame()
        search_panel.setObjectName("searchPanel")
        search_layout = QtWidgets.QHBoxLayout(search_panel)
        
        search_label = QtWidgets.QLabel("🔍 SEARCH:")
        search_label.setObjectName("filterLabel")
        
        self.search_input = QtWidgets.QLineEdit()
        self.search_input.setPlaceholderText("Type username...")
        self.search_input.setObjectName("filterInput")
        self.search_input.textChanged.connect(self.filter_users)
        
        role_label = QtWidgets.QLabel("👤 ROLE:")
        role_label.setObjectName("filterLabel")
        
        self.role_filter = QtWidgets.QComboBox()
        self.role_filter.setObjectName("filterCombo")
        self.role_filter.addItems(["All", "user", "penerbit", "admin"])
        self.role_filter.currentTextChanged.connect(self.filter_users)
        
        ban_label = QtWidgets.QLabel("🚫 STATUS:")
        ban_label.setObjectName("filterLabel")
        
        self.ban_filter = QtWidgets.QComboBox()
        self.ban_filter.setObjectName("filterCombo")
        self.ban_filter.addItems(["All", "Active", "Banned"])
        self.ban_filter.currentTextChanged.connect(self.filter_users)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input, 2)
        search_layout.addWidget(role_label)
        search_layout.addWidget(self.role_filter)
        search_layout.addWidget(ban_label)
        search_layout.addWidget(self.ban_filter)
        
        layout.addWidget(search_panel)
        
        # Toolbar
        toolbar = QtWidgets.QHBoxLayout()
        
        refresh_btn = QtWidgets.QPushButton("🔄 REFRESH")
        refresh_btn.setObjectName("refreshBtn")
        refresh_btn.clicked.connect(self.load_users)
        toolbar.addWidget(refresh_btn)
        
        toolbar.addStretch()
        layout.addLayout(toolbar)
        
        # Table
        self.user_table = QtWidgets.QTableWidget()
        self.user_table.setObjectName("userTable")
        self.user_table.setColumnCount(6)
        self.user_table.setHorizontalHeaderLabels([
            "ID", "USERNAME", "ROLE", "STATUS", "ACTIONS", "INFO"
        ])
        self.user_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.user_table)
        
        return tab
    
    def create_query_tab(self):
        """SQL Query executor tab"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        input_label = QtWidgets.QLabel("◢ SQL QUERY INPUT ◣")
        input_label.setObjectName("sectionLabel")
        layout.addWidget(input_label)
        
        self.query_input = QtWidgets.QTextEdit()
        self.query_input.setObjectName("queryInput")
        self.query_input.setPlaceholderText(
            "-- Enter your SQL query here\n"
            "-- Example: SELECT * FROM user_sessions WHERE is_online = TRUE;"
        )
        self.query_input.setMinimumHeight(150)
        layout.addWidget(self.query_input)
        
        # Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        
        execute_btn = QtWidgets.QPushButton("◢ EXECUTE QUERY ◣")
        execute_btn.setObjectName("executeBtn")
        execute_btn.clicked.connect(self.execute_query)
        
        clear_btn = QtWidgets.QPushButton("◣ CLEAR ◢")
        clear_btn.setObjectName("clearBtn")
        clear_btn.clicked.connect(lambda: self.query_input.clear())
        
        btn_layout.addWidget(execute_btn)
        btn_layout.addWidget(clear_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Results
        result_label = QtWidgets.QLabel("◢ QUERY RESULTS ◣")
        result_label.setObjectName("sectionLabel")
        layout.addWidget(result_label)
        
        self.query_result_table = QtWidgets.QTableWidget()
        self.query_result_table.setObjectName("resultTable")
        layout.addWidget(self.query_result_table)
        
        self.query_info_label = QtWidgets.QLabel("Ready to execute query...")
        self.query_info_label.setObjectName("infoLabel")
        layout.addWidget(self.query_info_label)
        
        return tab
    
    def create_tracking_tab(self):
        """User tracking tab"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Stats cards
        stats_container = QtWidgets.QWidget()
        stats_layout = QtWidgets.QHBoxLayout(stats_container)
        stats_layout.setSpacing(20)
        
        self.online_count_label = self.create_stat_card("ONLINE USERS", "0", "#00ff00")
        self.total_sessions_label = self.create_stat_card("TOTAL SESSIONS", "0", "#00ffff")
        self.admin_count_label = self.create_stat_card("ADMINS", "0", "#ff00ff")
        
        stats_layout.addWidget(self.online_count_label)
        stats_layout.addWidget(self.total_sessions_label)
        stats_layout.addWidget(self.admin_count_label)
        stats_layout.addStretch()
        
        layout.addWidget(stats_container)
        
        # Filters
        filter_layout = QtWidgets.QHBoxLayout()
        
        filter_label = QtWidgets.QLabel("FILTER:")
        filter_label.setObjectName("filterLabel")
        
        self.status_filter = QtWidgets.QComboBox()
        self.status_filter.setObjectName("filterCombo")
        self.status_filter.addItems(["All", "Online Only", "Offline Only"])
        self.status_filter.currentIndexChanged.connect(self.refresh_tracking)
        
        refresh_btn = QtWidgets.QPushButton("◢ REFRESH ◣")
        refresh_btn.setObjectName("refreshBtn")
        refresh_btn.clicked.connect(self.refresh_tracking)
        
        filter_layout.addWidget(filter_label)
        filter_layout.addWidget(self.status_filter)
        filter_layout.addWidget(refresh_btn)
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # Table
        table_label = QtWidgets.QLabel("◢ USER SESSIONS ◣")
        table_label.setObjectName("sectionLabel")
        layout.addWidget(table_label)
        
        self.tracking_table = QtWidgets.QTableWidget()
        self.tracking_table.setObjectName("trackingTable")
        self.tracking_table.setColumnCount(7)
        self.tracking_table.setHorizontalHeaderLabels([
            "USER ID", "USERNAME", "ROLE", "STATUS", "LOGIN TIME", "LOGOUT TIME", "IP ADDRESS"
        ])
        self.tracking_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.tracking_table)
        
        return tab
    
    def create_stat_card(self, title, value, color):
        """Create stat card"""
        card = QtWidgets.QFrame()
        card.setObjectName("statCard")
        card.setMinimumSize(180, 80)
        
        layout = QtWidgets.QVBoxLayout(card)
        layout.setContentsMargins(15, 10, 15, 10)
        
        title_label = QtWidgets.QLabel(title)
        title_label.setObjectName("statTitle")
        title_label.setAlignment(QtCore.Qt.AlignCenter)
        
        value_label = QtWidgets.QLabel(value)
        value_label.setObjectName("statValue")
        value_label.setAlignment(QtCore.Qt.AlignCenter)
        value_label.setStyleSheet(f"color: {color}; font-size: 32px; font-weight: 900;")
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        return card
    
    def load_users(self):
        """Load users from SQLite"""
        try:
            rows = get_all_users_with_ban_status()
            self.all_users = rows
            self.display_users(rows)
            
            # Log to Railway if available
            if self.railway_db:
                for uid, uname, role, is_banned in rows:
                    # Optionally sync to Railway
                    pass
                    
        except Exception as e:
            self.show_error(f"Failed to load users: {str(e)}")
    
    def display_users(self, rows):
        """Display users in table"""
        self.user_table.setRowCount(len(rows))
        
        for r, (uid, uname, role, is_banned) in enumerate(rows):
            # ID
            id_item = QTableWidgetItem(str(uid))
            id_item.setTextAlignment(QtCore.Qt.AlignCenter)
            self.user_table.setItem(r, 0, id_item)
            
            # Username
            username_item = QTableWidgetItem(uname)
            self.user_table.setItem(r, 1, username_item)
            
            # Role
            role_item = QTableWidgetItem(role.upper())
            role_item.setTextAlignment(QtCore.Qt.AlignCenter)
            self.user_table.setItem(r, 2, role_item)
            
            # Status
            status = "BANNED" if is_banned else "ACTIVE"
            status_item = QTableWidgetItem(status)
            status_item.setTextAlignment(QtCore.Qt.AlignCenter)
            status_item.setForeground(QtGui.QColor("#ff0000" if is_banned else "#00ff00"))
            self.user_table.setItem(r, 3, status_item)
            
            # Actions
            if uname != 'admin':
                actions_widget = QtWidgets.QWidget()
                actions_layout = QtWidgets.QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(4, 4, 4, 4)
                
                ban_btn = QtWidgets.QPushButton("🚫 Ban" if not is_banned else "✅ Unban")
                ban_btn.clicked.connect(lambda checked, u=uname, b=is_banned: self.toggle_ban(u, b))
                actions_layout.addWidget(ban_btn)
                
                self.user_table.setCellWidget(r, 4, actions_widget)
            
            # Info
            info_btn = QtWidgets.QPushButton("ℹ️ Stats")
            info_btn.clicked.connect(lambda checked, u=uname: self.show_user_stats(u))
            self.user_table.setCellWidget(r, 5, info_btn)
    
    def filter_users(self):
        """Filter users"""
        search_text = self.search_input.text().lower()
        role_filter = self.role_filter.currentText()
        ban_filter = self.ban_filter.currentText()
        
        filtered = []
        for uid, uname, role, is_banned in self.all_users:
            if search_text and search_text not in uname.lower():
                continue
            if role_filter != "All" and role != role_filter:
                continue
            if ban_filter == "Active" and is_banned:
                continue
            if ban_filter == "Banned" and not is_banned:
                continue
            filtered.append((uid, uname, role, is_banned))
        
        self.display_users(filtered)
    
    def toggle_ban(self, username, currently_banned):
        """Toggle ban status"""
        try:
            if currently_banned:
                unban_user(username, self.admin_username)
                msg = "unbanned"
            else:
                ban_user(username, self.admin_username)
                msg = "banned"
            
            self.show_success(f"User {username} {msg}!")
            self.load_users()
            
            # Log to Railway
            if self.railway_db:
                self.railway_db.log_activity(
                    0, self.admin_username,
                    "Ban" if not currently_banned else "Unban",
                    f"{'Banned' if not currently_banned else 'Unbanned'} user: {username}"
                )
        except Exception as e:
            self.show_error(f"Failed to toggle ban: {str(e)}")
    
    def show_user_stats(self, username):
        """Show user statistics"""
        try:
            stats = get_user_stats(username)
            if stats:
                msg = f"""
                Username: {stats['username']}
                Role: {stats['role']}
                Articles: {stats['article_count']}
                Comments: {stats['comment_count']}
                Total Views: {stats['total_views']}
                """
                QtWidgets.QMessageBox.information(self, f"Stats: {username}", msg)
        except Exception as e:
            self.show_error(f"Failed to load stats: {str(e)}")
    
    def execute_query(self):
        """Execute SQL query on Railway"""
        if not self.railway_db:
            self.show_error("Railway DB not connected")
            return
        
        query_text = self.query_input.toPlainText().strip()
        if not query_text:
            return
        
        start_time = time.time()
        is_select = query_text.upper().strip().startswith('SELECT')
        
        result = self.railway_db.execute_query(query_text, fetch=is_select)
        exec_time = time.time() - start_time
        
        if result['success']:
            if is_select and 'data' in result:
                self.display_query_results(result['data'])
            self.query_info_label.setText(f"✓ Query executed in {exec_time:.3f}s | {result['rowcount']} rows")
            self.show_success("Query executed!")
        else:
            self.show_error(f"Query failed: {result.get('error')}")
            self.query_info_label.setText(f"✗ Error: {result.get('error')}")
    
    def display_query_results(self, data):
        """Display query results"""
        if not data:
            self.query_result_table.setRowCount(0)
            return
        
        columns = list(data[0].keys())
        self.query_result_table.setColumnCount(len(columns))
        self.query_result_table.setHorizontalHeaderLabels(columns)
        self.query_result_table.setRowCount(len(data))
        
        for row_idx, row_data in enumerate(data):
            for col_idx, col_name in enumerate(columns):
                value = str(row_data[col_name]) if row_data[col_name] is not None else ""
                self.query_result_table.setItem(row_idx, col_idx, QTableWidgetItem(value))
    
    def refresh_tracking(self):
        """Refresh tracking data from Railway"""
        if not self.railway_db:
            return
        
        try:
            filter_text = self.status_filter.currentText()
            
            if filter_text == "Online Only":
                result = self.railway_db.get_online_users()
            else:
                result = self.railway_db.get_user_session_history(limit=100)
            
            if result['success'] and 'data' in result:
                data = result['data']
                
                # Update stats
                online_count = sum(1 for d in data if d.get('is_online', False))
                admin_count = sum(1 for d in data if d.get('user_role') == 'admin')
                
                # Update stat cards
                for child in self.online_count_label.children():
                    if isinstance(child, QtWidgets.QLabel) and child.objectName() == "statValue":
                        child.setText(str(online_count))
                
                for child in self.total_sessions_label.children():
                    if isinstance(child, QtWidgets.QLabel) and child.objectName() == "statValue":
                        child.setText(str(len(data)))
                
                for child in self.admin_count_label.children():
                    if isinstance(child, QtWidgets.QLabel) and child.objectName() == "statValue":
                        child.setText(str(admin_count))
                
                # Filter if needed
                if filter_text == "Offline Only":
                    data = [d for d in data if not d.get('is_online', False)]
                
                # Update table
                self.tracking_table.setRowCount(len(data))
                
                for row_idx, row_data in enumerate(data):
                    self.tracking_table.setItem(row_idx, 0, QTableWidgetItem(str(row_data.get('user_id', ''))))
                    self.tracking_table.setItem(row_idx, 1, QTableWidgetItem(str(row_data.get('username', ''))))
                    self.tracking_table.setItem(row_idx, 2, QTableWidgetItem(str(row_data.get('user_role', ''))))
                    
                    status = "ONLINE" if row_data.get('is_online') else "OFFLINE"
                    status_item = QTableWidgetItem(status)
                    status_item.setForeground(QtGui.QColor("#00ff00" if row_data.get('is_online') else "#ff0000"))
                    self.tracking_table.setItem(row_idx, 3, status_item)
                    
                    self.tracking_table.setItem(row_idx, 4, QTableWidgetItem(str(row_data.get('login_time', ''))))
                    self.tracking_table.setItem(row_idx, 5, QTableWidgetItem(str(row_data.get('logout_time', ''))))
                    self.tracking_table.setItem(row_idx, 6, QTableWidgetItem(str(row_data.get('ip_address', ''))))
        
        except Exception as e:
            print(f"Error refreshing tracking: {e}")
    
    def refresh_data(self):
        """Auto-refresh all data"""
        current_tab = self.tabs.currentIndex()
        
        if current_tab == 0:  # User management
            pass  # No auto-refresh for user list
        elif current_tab == 2 and self.railway_db:  # Tracking tab
            self.refresh_tracking()
    
    def show_success(self, message):
        """Show success message"""
        self.status_label.setText(f"◢ SUCCESS: {message} ◣")
        self.status_label.setStyleSheet("color: #00ff00;")
        QTimer.singleShot(3000, lambda: self.status_label.setText(
            f"◢ SYSTEM ONLINE | SQLite: ✅ | Railway: {'✅' if self.railway_db else '❌'} ◣"
        ))
    
    def show_error(self, message):
        """Show error message"""
        self.status_label.setText(f"◣ ERROR: {message} ◢")
        self.status_label.setStyleSheet("color: #ff0000;")
        QTimer.singleShot(3000, lambda: self.status_label.setText(
            f"◢ SYSTEM ONLINE | SQLite: ✅ | Railway: {'✅' if self.railway_db else '❌'} ◣"
        ))
    
    def apply_stylesheet(self):
        """Apply cyberpunk stylesheet (abbreviated for size)"""
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(10, 10, 20, 1),
                    stop:1 rgba(20, 10, 30, 1)
                );
            }
            #headerFrame {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(30, 10, 40, 0.9),
                    stop:0.5 rgba(10, 30, 50, 0.9),
                    stop:1 rgba(30, 10, 40, 0.9)
                );
                border-bottom: 3px solid #ff00ff;
            }
            #logoSymbol {
                font-size: 36px;
                font-weight: 900;
                color: #ff00ff;
                text-shadow: 0 0 15px #ff00ff;
            }
            #titleText {
                color: #00ffff;
                font-size: 24px;
                font-weight: 900;
                letter-spacing: 4px;
                text-shadow: 0 0 15px #00ffff;
                font-family: 'Consolas', monospace;
            }
            #adminInfo, #timeLabel {
                color: #ff00ff;
                font-size: 14px;
                font-weight: 700;
                letter-spacing: 2px;
                text-shadow: 0 0 10px #ff00ff;
                font-family: 'Consolas', monospace;
            }
            QTabWidget::pane {
                border: 2px solid #00ffff;
                background: rgba(10, 10, 20, 0.8);
            }
            QTabBar::tab {
                background: rgba(30, 10, 40, 0.8);
                border: 2px solid #ff00ff;
                padding: 10px 20px;
                color: #00ffff;
                font-weight: 700;
                font-family: 'Consolas', monospace;
            }
            QTabBar::tab:selected {
                background: rgba(10, 30, 50, 0.9);
                color: #ff00ff;
            }
            #sectionLabel, #filterLabel {
                color: #00ffff;
                font-weight: 900;
                letter-spacing: 2px;
                font-family: 'Consolas', monospace;
            }
            QTableWidget {
                background: rgba(0, 0, 0, 0.7);
                border: 2px solid #00ffff;
                color: #00ffff;
                font-family: 'Consolas', monospace;
            }
            QHeaderView::section {
                background: rgba(30, 10, 40, 0.9);
                border: 1px solid #ff00ff;
                color: #ff00ff;
                font-weight: 900;
                padding: 8px;
            }
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(255, 0, 255, 0.8),
                    stop:1 rgba(0, 255, 255, 0.8)
                );
                border: 2px solid #ff00ff;
                color: white;
                font-weight: 900;
                padding: 8px 16px;
                font-family: 'Consolas', monospace;
            }
            QPushButton:hover {
                box-shadow: 0 0 20px rgba(255, 0, 255, 0.8);
            }
            QTextEdit, QLineEdit {
                background: rgba(0, 0, 0, 0.6);
                border: 2px solid #00ffff;
                color: #00ff00;
                font-family: 'Consolas', monospace;
                padding: 8px;
            }
            QComboBox {
                background: rgba(0, 0, 0, 0.6);
                border: 2px solid #ff00ff;
                color: #00ffff;
                padding: 5px;
            }
            #statusBar {
                background: rgba(30, 10, 40, 0.9);
                border-top: 2px solid #00ffff;
                color: #00ffff;
                font-weight: 700;
                padding: 10px;
                font-family: 'Consolas', monospace;
            }
            #statCard {
                background: rgba(30, 10, 40, 0.8);
                border: 2px solid #00ffff;
                border-radius: 5px;
            }
            #statTitle {
                color: #00ffff;
                font-weight: 700;
                font-family: 'Consolas', monospace;
            }
        """)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    app.setFont(QtGui.QFont("Consolas", 10))
    
    window = IntegratedAdminDashboard(admin_id=1, admin_username="admin")
    window.show()
    
    sys.exit(app.exec_())
