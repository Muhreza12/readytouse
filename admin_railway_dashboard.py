"""
Cyberpunk Admin Dashboard with Railway PostgreSQL Integration
Features:
- SQL Query Executor
- Real-time User Tracking (Online/Offline)
- Activity Monitoring
- Query History
"""
import sys
import time
from datetime import datetime
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QTimer, pyqtSignal
from PyQt5.QtWidgets import QTableWidgetItem
try:
    from railway_config import get_railway_db
except ImportError:
    print("Warning: railway_config.py not found. Some features may not work.")

class CyberpunkAdminDashboard(QtWidgets.QMainWindow):
    """Cyberpunk-themed Admin Dashboard"""
    
    def __init__(self, admin_id=1, admin_username="admin"):
        super().__init__()
        self.admin_id = admin_id
        self.admin_username = admin_username
        self.railway_db = None
        
        try:
            self.railway_db = get_railway_db()
            # Initialize tables if needed
            self.railway_db.create_tables()
        except:
            pass
        
        self.init_ui()
        
        # Auto-refresh timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_data)
        self.refresh_timer.start(5000)  # Refresh every 5 seconds
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("◢◣ CYBER ADMIN CONTROL ◣◢")
        self.setGeometry(100, 50, 1400, 900)
        
        # Central widget
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QtWidgets.QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Content area with tabs
        self.tabs = QtWidgets.QTabWidget()
        self.tabs.setObjectName("cyberpunkTabs")
        
        # Tab 1: SQL Query Executor
        self.query_tab = self.create_query_tab()
        self.tabs.addTab(self.query_tab, "◢ SQL EXECUTOR")
        
        # Tab 2: User Tracking
        self.tracking_tab = self.create_tracking_tab()
        self.tabs.addTab(self.tracking_tab, "◣ USER TRACKING")
        
        # Tab 3: Activity Monitor
        self.activity_tab = self.create_activity_tab()
        self.tabs.addTab(self.activity_tab, "◢ ACTIVITY MONITOR")
        
        # Tab 4: Query Logs
        self.logs_tab = self.create_logs_tab()
        self.tabs.addTab(self.logs_tab, "◣ QUERY LOGS")
        
        main_layout.addWidget(self.tabs)
        
        # Status bar
        self.status_label = QtWidgets.QLabel("◢ SYSTEM ONLINE ◣")
        self.status_label.setObjectName("statusBar")
        main_layout.addWidget(self.status_label)
        
        self.apply_stylesheet()
    
    def create_header(self):
        """Create cyberpunk header"""
        header = QtWidgets.QFrame()
        header.setObjectName("headerFrame")
        header.setFixedHeight(80)
        
        layout = QtWidgets.QHBoxLayout(header)
        layout.setContentsMargins(20, 10, 20, 10)
        
        # Logo and title
        title_container = QtWidgets.QWidget()
        title_layout = QtWidgets.QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(15)
        
        logo = QtWidgets.QLabel("◢◣")
        logo.setObjectName("logoSymbol")
        
        title = QtWidgets.QLabel("CYBER ADMIN CONTROL")
        title.setObjectName("titleText")
        
        title_layout.addWidget(logo)
        title_layout.addWidget(title)
        title_layout.addStretch()
        
        # Admin info
        admin_info = QtWidgets.QLabel(f"ADMIN: {self.admin_username}")
        admin_info.setObjectName("adminInfo")
        
        # Time label
        self.time_label = QtWidgets.QLabel()
        self.time_label.setObjectName("timeLabel")
        self.update_time()
        
        # Timer for clock
        self.clock_timer = QTimer()
        self.clock_timer.timeout.connect(self.update_time)
        self.clock_timer.start(1000)
        
        layout.addWidget(title_container)
        layout.addStretch()
        layout.addWidget(admin_info)
        layout.addWidget(self.time_label)
        
        return header
    
    def update_time(self):
        """Update time display"""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.time_label.setText(f"◢ {current_time} ◣")
    
    def create_query_tab(self):
        """Create SQL query executor tab"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Query input area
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
        
        # Results area
        result_label = QtWidgets.QLabel("◢ QUERY RESULTS ◣")
        result_label.setObjectName("sectionLabel")
        layout.addWidget(result_label)
        
        self.query_result_table = QtWidgets.QTableWidget()
        self.query_result_table.setObjectName("resultTable")
        layout.addWidget(self.query_result_table)
        
        # Info label
        self.query_info_label = QtWidgets.QLabel("Ready to execute query...")
        self.query_info_label.setObjectName("infoLabel")
        layout.addWidget(self.query_info_label)
        
        return tab
    
    def create_tracking_tab(self):
        """Create user tracking tab"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header with stats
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
    
    def create_activity_tab(self):
        """Create activity monitoring tab"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Filters
        filter_container = QtWidgets.QWidget()
        filter_layout = QtWidgets.QHBoxLayout(filter_container)
        
        user_label = QtWidgets.QLabel("USER ID:")
        user_label.setObjectName("filterLabel")
        
        self.activity_user_input = QtWidgets.QLineEdit()
        self.activity_user_input.setObjectName("filterInput")
        self.activity_user_input.setPlaceholderText("Enter user ID or leave empty for all")
        self.activity_user_input.setMaximumWidth(250)
        
        activity_type_label = QtWidgets.QLabel("TYPE:")
        activity_type_label.setObjectName("filterLabel")
        
        self.activity_type_combo = QtWidgets.QComboBox()
        self.activity_type_combo.setObjectName("filterCombo")
        self.activity_type_combo.addItems(["All", "Login", "Logout", "View", "Create", "Update", "Delete"])
        
        search_btn = QtWidgets.QPushButton("◢ SEARCH ◣")
        search_btn.setObjectName("searchBtn")
        search_btn.clicked.connect(self.refresh_activities)
        
        filter_layout.addWidget(user_label)
        filter_layout.addWidget(self.activity_user_input)
        filter_layout.addWidget(activity_type_label)
        filter_layout.addWidget(self.activity_type_combo)
        filter_layout.addWidget(search_btn)
        filter_layout.addStretch()
        
        layout.addWidget(filter_container)
        
        # Table
        table_label = QtWidgets.QLabel("◢ USER ACTIVITIES ◣")
        table_label.setObjectName("sectionLabel")
        layout.addWidget(table_label)
        
        self.activity_table = QtWidgets.QTableWidget()
        self.activity_table.setObjectName("activityTable")
        self.activity_table.setColumnCount(6)
        self.activity_table.setHorizontalHeaderLabels([
            "USER ID", "USERNAME", "ACTIVITY TYPE", "DETAILS", "TIMESTAMP", "IP ADDRESS"
        ])
        self.activity_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.activity_table)
        
        return tab
    
    def create_logs_tab(self):
        """Create query logs tab"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Controls
        control_layout = QtWidgets.QHBoxLayout()
        
        refresh_btn = QtWidgets.QPushButton("◢ REFRESH LOGS ◣")
        refresh_btn.setObjectName("refreshBtn")
        refresh_btn.clicked.connect(self.refresh_logs)
        
        clear_logs_btn = QtWidgets.QPushButton("◣ CLEAR LOGS ◢")
        clear_logs_btn.setObjectName("clearBtn")
        clear_logs_btn.clicked.connect(self.clear_query_logs)
        
        control_layout.addWidget(refresh_btn)
        control_layout.addWidget(clear_logs_btn)
        control_layout.addStretch()
        
        layout.addLayout(control_layout)
        
        # Table
        table_label = QtWidgets.QLabel("◢ QUERY EXECUTION LOGS ◣")
        table_label.setObjectName("sectionLabel")
        layout.addWidget(table_label)
        
        self.logs_table = QtWidgets.QTableWidget()
        self.logs_table.setObjectName("logsTable")
        self.logs_table.setColumnCount(7)
        self.logs_table.setHorizontalHeaderLabels([
            "ADMIN", "QUERY", "TYPE", "SUCCESS", "ERROR", "EXEC TIME (s)", "TIMESTAMP"
        ])
        self.logs_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.logs_table)
        
        return tab
    
    def create_stat_card(self, title, value, color):
        """Create stat card widget"""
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
    
    def execute_query(self):
        """Execute SQL query"""
        if not self.railway_db:
            self.show_error("Railway DB not connected")
            return
        
        query_text = self.query_input.toPlainText().strip()
        if not query_text:
            self.show_error("Please enter a query")
            return
        
        start_time = time.time()
        
        try:
            # Determine if it's a SELECT query
            is_select = query_text.upper().strip().startswith('SELECT')
            
            result = self.railway_db.execute_query(query_text, fetch=is_select)
            exec_time = time.time() - start_time
            
            if result['success']:
                # Log successful query
                self.railway_db.log_query_execution(
                    self.admin_id, self.admin_username, query_text,
                    'SELECT' if is_select else 'MODIFY',
                    True, None, exec_time
                )
                
                if is_select and 'data' in result:
                    self.display_query_results(result['data'])
                    self.query_info_label.setText(
                        f"✓ Query executed successfully in {exec_time:.3f}s | {result['rowcount']} rows returned"
                    )
                else:
                    self.query_result_table.setRowCount(0)
                    self.query_info_label.setText(
                        f"✓ Query executed successfully in {exec_time:.3f}s | {result['rowcount']} rows affected"
                    )
                
                self.show_success("Query executed successfully!")
            else:
                # Log failed query
                error_msg = result.get('error', 'Unknown error')
                self.railway_db.log_query_execution(
                    self.admin_id, self.admin_username, query_text,
                    'SELECT' if is_select else 'MODIFY',
                    False, error_msg, exec_time
                )
                
                self.show_error(f"Query failed: {error_msg}")
                self.query_info_label.setText(f"✗ Error: {error_msg}")
        
        except Exception as e:
            exec_time = time.time() - start_time
            error_msg = str(e)
            
            # Log exception
            if self.railway_db:
                self.railway_db.log_query_execution(
                    self.admin_id, self.admin_username, query_text,
                    'UNKNOWN', False, error_msg, exec_time
                )
            
            self.show_error(f"Exception: {error_msg}")
            self.query_info_label.setText(f"✗ Exception: {error_msg}")
    
    def display_query_results(self, data):
        """Display query results in table"""
        if not data:
            self.query_result_table.setRowCount(0)
            return
        
        # Get column names from first row
        columns = list(data[0].keys())
        
        self.query_result_table.setColumnCount(len(columns))
        self.query_result_table.setHorizontalHeaderLabels(columns)
        self.query_result_table.setRowCount(len(data))
        
        for row_idx, row_data in enumerate(data):
            for col_idx, col_name in enumerate(columns):
                value = str(row_data[col_name]) if row_data[col_name] is not None else ""
                item = QTableWidgetItem(value)
                self.query_result_table.setItem(row_idx, col_idx, item)
        
        self.query_result_table.resizeColumnsToContents()
    
    def refresh_tracking(self):
        """Refresh user tracking data"""
        if not self.railway_db:
            return
        
        try:
            # Get filter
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
                
                # Find stat value labels and update
                for child in self.online_count_label.children():
                    if isinstance(child, QtWidgets.QLabel) and child.objectName() == "statValue":
                        child.setText(str(online_count))
                
                for child in self.total_sessions_label.children():
                    if isinstance(child, QtWidgets.QLabel) and child.objectName() == "statValue":
                        child.setText(str(len(data)))
                
                for child in self.admin_count_label.children():
                    if isinstance(child, QtWidgets.QLabel) and child.objectName() == "statValue":
                        child.setText(str(admin_count))
                
                # Filter data if needed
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
                    
                    login_time = row_data.get('login_time', '')
                    if login_time:
                        login_time = str(login_time)
                    self.tracking_table.setItem(row_idx, 4, QTableWidgetItem(login_time))
                    
                    logout_time = row_data.get('logout_time', '')
                    if logout_time:
                        logout_time = str(logout_time)
                    self.tracking_table.setItem(row_idx, 5, QTableWidgetItem(logout_time))
                    
                    self.tracking_table.setItem(row_idx, 6, QTableWidgetItem(str(row_data.get('ip_address', ''))))
                
                self.tracking_table.resizeColumnsToContents()
        
        except Exception as e:
            print(f"Error refreshing tracking: {e}")
    
    def refresh_activities(self):
        """Refresh activity data"""
        if not self.railway_db:
            return
        
        try:
            user_id = self.activity_user_input.text().strip()
            user_id = int(user_id) if user_id else None
            
            activity_type = self.activity_type_combo.currentText()
            activity_type = activity_type if activity_type != "All" else None
            
            result = self.railway_db.get_user_activities(user_id, activity_type, limit=100)
            
            if result['success'] and 'data' in result:
                data = result['data']
                self.activity_table.setRowCount(len(data))
                
                for row_idx, row_data in enumerate(data):
                    self.activity_table.setItem(row_idx, 0, QTableWidgetItem(str(row_data.get('user_id', ''))))
                    self.activity_table.setItem(row_idx, 1, QTableWidgetItem(str(row_data.get('username', ''))))
                    self.activity_table.setItem(row_idx, 2, QTableWidgetItem(str(row_data.get('activity_type', ''))))
                    self.activity_table.setItem(row_idx, 3, QTableWidgetItem(str(row_data.get('activity_details', ''))))
                    
                    timestamp = str(row_data.get('timestamp', ''))
                    self.activity_table.setItem(row_idx, 4, QTableWidgetItem(timestamp))
                    
                    self.activity_table.setItem(row_idx, 5, QTableWidgetItem(str(row_data.get('ip_address', ''))))
                
                self.activity_table.resizeColumnsToContents()
        
        except Exception as e:
            print(f"Error refreshing activities: {e}")
    
    def refresh_logs(self):
        """Refresh query logs"""
        if not self.railway_db:
            return
        
        try:
            result = self.railway_db.get_query_logs(limit=50)
            
            if result['success'] and 'data' in result:
                data = result['data']
                self.logs_table.setRowCount(len(data))
                
                for row_idx, row_data in enumerate(data):
                    self.logs_table.setItem(row_idx, 0, QTableWidgetItem(str(row_data.get('admin_username', ''))))
                    
                    # Truncate long queries
                    query = str(row_data.get('query_text', ''))
                    if len(query) > 100:
                        query = query[:100] + "..."
                    self.logs_table.setItem(row_idx, 1, QTableWidgetItem(query))
                    
                    self.logs_table.setItem(row_idx, 2, QTableWidgetItem(str(row_data.get('query_type', ''))))
                    
                    success = "✓" if row_data.get('success') else "✗"
                    success_item = QTableWidgetItem(success)
                    success_item.setForeground(QtGui.QColor("#00ff00" if row_data.get('success') else "#ff0000"))
                    self.logs_table.setItem(row_idx, 3, success_item)
                    
                    self.logs_table.setItem(row_idx, 4, QTableWidgetItem(str(row_data.get('error_message', ''))))
                    
                    exec_time = row_data.get('execution_time', 0)
                    self.logs_table.setItem(row_idx, 5, QTableWidgetItem(f"{exec_time:.4f}"))
                    
                    timestamp = str(row_data.get('timestamp', ''))
                    self.logs_table.setItem(row_idx, 6, QTableWidgetItem(timestamp))
                
                self.logs_table.resizeColumnsToContents()
        
        except Exception as e:
            print(f"Error refreshing logs: {e}")
    
    def clear_query_logs(self):
        """Clear query logs (admin only)"""
        reply = QtWidgets.QMessageBox.question(
            self, 'Confirm', 
            'Are you sure you want to clear all query logs?',
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        
        if reply == QtWidgets.QMessageBox.Yes:
            if self.railway_db:
                result = self.railway_db.execute_query("TRUNCATE TABLE query_logs", fetch=False)
                if result['success']:
                    self.show_success("Query logs cleared!")
                    self.refresh_logs()
                else:
                    self.show_error(f"Failed to clear logs: {result.get('error')}")
    
    def refresh_data(self):
        """Auto-refresh all data"""
        current_tab = self.tabs.currentIndex()
        
        if current_tab == 1:  # Tracking tab
            self.refresh_tracking()
        elif current_tab == 2:  # Activity tab
            self.refresh_activities()
        elif current_tab == 3:  # Logs tab
            self.refresh_logs()
    
    def show_success(self, message):
        """Show success message"""
        self.status_label.setText(f"◢ SUCCESS: {message} ◣")
        self.status_label.setStyleSheet("color: #00ff00;")
        QTimer.singleShot(3000, lambda: self.status_label.setText("◢ SYSTEM ONLINE ◣"))
    
    def show_error(self, message):
        """Show error message"""
        self.status_label.setText(f"◣ ERROR: {message} ◢")
        self.status_label.setStyleSheet("color: #ff0000;")
        QTimer.singleShot(3000, lambda: self.status_label.setText("◢ SYSTEM ONLINE ◣"))
    
    def apply_stylesheet(self):
        """Apply cyberpunk stylesheet"""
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
                box-shadow: 0 0 20px rgba(255, 0, 255, 0.5);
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
            
            #cyberpunkTabs {
                background: transparent;
                border: none;
            }
            
            #cyberpunkTabs::pane {
                border: 2px solid #00ffff;
                background: rgba(10, 10, 20, 0.8);
            }
            
            #cyberpunkTabs::tab-bar {
                left: 10px;
            }
            
            QTabBar::tab {
                background: rgba(30, 10, 40, 0.8);
                border: 2px solid #ff00ff;
                border-bottom: none;
                padding: 10px 20px;
                margin-right: 5px;
                color: #00ffff;
                font-weight: 700;
                font-family: 'Consolas', monospace;
                letter-spacing: 2px;
            }
            
            QTabBar::tab:selected {
                background: rgba(10, 30, 50, 0.9);
                border-color: #00ffff;
                color: #ff00ff;
                text-shadow: 0 0 10px #ff00ff;
            }
            
            QTabBar::tab:hover {
                background: rgba(40, 20, 50, 0.9);
                box-shadow: 0 0 15px rgba(255, 0, 255, 0.5);
            }
            
            #sectionLabel {
                color: #00ffff;
                font-size: 16px;
                font-weight: 900;
                letter-spacing: 3px;
                text-shadow: 0 0 10px #00ffff;
                font-family: 'Consolas', monospace;
                padding: 5px;
            }
            
            #queryInput, QTextEdit {
                background: rgba(0, 0, 0, 0.6);
                border: 2px solid #00ffff;
                color: #00ff00;
                font-family: 'Consolas', monospace;
                font-size: 12px;
                padding: 10px;
                selection-background-color: rgba(0, 255, 255, 0.3);
            }
            
            #executeBtn, #searchBtn, #refreshBtn {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(255, 0, 255, 0.8),
                    stop:1 rgba(0, 255, 255, 0.8)
                );
                border: 2px solid #ff00ff;
                color: white;
                font-weight: 900;
                font-size: 13px;
                padding: 10px 20px;
                letter-spacing: 2px;
                font-family: 'Consolas', monospace;
            }
            
            #executeBtn:hover, #searchBtn:hover, #refreshBtn:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(255, 0, 255, 1),
                    stop:1 rgba(0, 255, 255, 1)
                );
                box-shadow: 0 0 20px rgba(255, 0, 255, 0.8);
            }
            
            #clearBtn {
                background: rgba(255, 0, 0, 0.3);
                border: 2px solid #ff0000;
                color: #ff0000;
                font-weight: 700;
                font-size: 13px;
                padding: 10px 20px;
                letter-spacing: 2px;
                font-family: 'Consolas', monospace;
            }
            
            #clearBtn:hover {
                background: rgba(255, 0, 0, 0.5);
                box-shadow: 0 0 15px rgba(255, 0, 0, 0.6);
            }
            
            QTableWidget {
                background: rgba(0, 0, 0, 0.7);
                border: 2px solid #00ffff;
                gridline-color: rgba(0, 255, 255, 0.3);
                color: #00ffff;
                font-family: 'Consolas', monospace;
                font-size: 11px;
            }
            
            QTableWidget::item {
                padding: 5px;
                border: none;
            }
            
            QTableWidget::item:selected {
                background: rgba(255, 0, 255, 0.4);
                color: #ffffff;
            }
            
            QHeaderView::section {
                background: rgba(30, 10, 40, 0.9);
                border: 1px solid #ff00ff;
                color: #ff00ff;
                font-weight: 900;
                font-size: 11px;
                padding: 8px;
                letter-spacing: 1px;
                text-shadow: 0 0 5px #ff00ff;
            }
            
            #statCard {
                background: rgba(30, 10, 40, 0.8);
                border: 2px solid #00ffff;
                border-radius: 5px;
                box-shadow: 0 0 15px rgba(0, 255, 255, 0.3);
            }
            
            #statTitle {
                color: #00ffff;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 2px;
                font-family: 'Consolas', monospace;
            }
            
            #statValue {
                font-family: 'Consolas', monospace;
                text-shadow: 0 0 15px currentColor;
            }
            
            #filterLabel {
                color: #ff00ff;
                font-weight: 700;
                font-size: 12px;
                letter-spacing: 1px;
                font-family: 'Consolas', monospace;
            }
            
            #filterCombo, #filterInput, QComboBox, QLineEdit {
                background: rgba(0, 0, 0, 0.6);
                border: 2px solid #ff00ff;
                color: #00ffff;
                font-family: 'Consolas', monospace;
                padding: 5px 10px;
                font-size: 11px;
            }
            
            QComboBox::drop-down {
                border: none;
                background: rgba(255, 0, 255, 0.3);
            }
            
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #ff00ff;
            }
            
            QComboBox QAbstractItemView {
                background: rgba(10, 10, 20, 0.95);
                border: 2px solid #ff00ff;
                selection-background-color: rgba(255, 0, 255, 0.5);
                color: #00ffff;
            }
            
            #infoLabel {
                color: #00ffff;
                font-family: 'Consolas', monospace;
                font-size: 11px;
                padding: 5px;
            }
            
            #statusBar {
                background: rgba(30, 10, 40, 0.9);
                border-top: 2px solid #00ffff;
                color: #00ffff;
                font-weight: 700;
                font-size: 13px;
                padding: 10px;
                letter-spacing: 3px;
                text-align: center;
                font-family: 'Consolas', monospace;
                text-shadow: 0 0 10px #00ffff;
            }
            
            QScrollBar:vertical {
                background: rgba(0, 0, 0, 0.5);
                width: 12px;
                border: 1px solid #00ffff;
            }
            
            QScrollBar::handle:vertical {
                background: rgba(0, 255, 255, 0.5);
                border: 1px solid #00ffff;
            }
            
            QScrollBar::handle:vertical:hover {
                background: rgba(255, 0, 255, 0.5);
                border: 1px solid #ff00ff;
            }
            
            QScrollBar:horizontal {
                background: rgba(0, 0, 0, 0.5);
                height: 12px;
                border: 1px solid #00ffff;
            }
            
            QScrollBar::handle:horizontal {
                background: rgba(0, 255, 255, 0.5);
                border: 1px solid #00ffff;
            }
        """)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    app.setFont(QtGui.QFont("Consolas", 10))
    
    window = CyberpunkAdminDashboard(admin_id=1, admin_username="CyberAdmin")
    window.show()
    
    # Initial data load
    window.refresh_tracking()
    window.refresh_activities()
    window.refresh_logs()
    
    sys.exit(app.exec_())
