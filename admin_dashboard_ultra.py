# admin_dashboard_ultra.py - FIXED & CLEAN
from PyQt5 import QtWidgets, QtCore, QtGui
from app_db_fixed import (
    ban_user, unban_user, change_user_role, delete_user, 
    get_user_stats, get_all_users_with_ban_status,
    get_connection, release_connection
)
import datetime
import sqlite3
import json


class ModernAdminDashboard(QtWidgets.QMainWindow):
    def __init__(self, username="admin"):
        super().__init__()
        self.username = username
        self.all_users = []
        
        self.setWindowTitle(f"🚀 Admin Dashboard - {username}")
        self.setGeometry(100, 50, 1400, 850)
        self.setMinimumSize(1200, 700)
        
        self.setup_db()
        self.apply_style()
        self.setup_ui()
        self.load_users()
        
    def apply_style(self):
        self.setStyleSheet("""
            QMainWindow { background: #0f172a; }
            QWidget { background: transparent; color: #e2e8f0; font-family: 'Segoe UI'; font-size: 13px; }
            QTabWidget::pane { background: #1e293b; border-radius: 12px; }
            QTabBar::tab { 
                background: #1e293b; color: #64748b; padding: 14px 28px; 
                margin-right: 4px; border-radius: 8px 8px 0 0; font-weight: 600; font-size: 14px;
            }
            QTabBar::tab:selected { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #8b5cf6); 
                color: white; 
            }
            QTabBar::tab:hover:!selected { background: #334155; }
            QTableWidget { 
                background: #1e293b; border: 2px solid #334155; border-radius: 12px; 
                gridline-color: #2d3748; font-size: 13px;
            }
            QTableWidget::item { padding: 14px 12px; }
            QTableWidget::item:selected { background: #6366f1; }
            QHeaderView::section { 
                background: #0f172a; color: #94a3b8; padding: 16px 12px; 
                border: none; font-weight: 700; font-size: 12px;
            }
            QPushButton { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #8b5cf6); 
                color: white; border: none; padding: 12px 24px; border-radius: 8px; 
                font-weight: 600; font-size: 13px; min-height: 32px;
            }
            QPushButton:hover { background: #4f46e5; }
            QLineEdit, QTextEdit, QPlainTextEdit { 
                background: #0f172a; border: 2px solid #334155; border-radius: 8px; 
                padding: 12px; color: #e2e8f0; font-size: 13px;
            }
            QLineEdit:focus, QTextEdit:focus { border-color: #6366f1; }
            QComboBox { 
                background: #0f172a; border: 2px solid #334155; border-radius: 8px; 
                padding: 10px 14px; color: #e2e8f0; font-size: 13px; min-height: 32px;
            }
            QScrollBar:vertical { background: #1e293b; width: 12px; border-radius: 6px; }
            QScrollBar::handle:vertical { background: #475569; border-radius: 6px; }
        """)
        
    def setup_db(self):
        self.db = "admin_monitoring.db"
        with sqlite3.connect(self.db) as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS admin_actions (
                id INTEGER PRIMARY KEY, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                admin_username TEXT, action TEXT, target_user TEXT, details TEXT
            )""")
            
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
                    stop:0 #6366f1, stop:0.5 #8b5cf6, stop:1 #ec4899);
                border-radius: 16px; padding: 24px;
            }
        """)
        h_layout = QtWidgets.QVBoxLayout(header)
        
        title = QtWidgets.QLabel("🚀 ADMIN DASHBOARD")
        title.setAlignment(QtCore.Qt.AlignCenter)
        title.setStyleSheet("font-size: 32px; font-weight: 900; color: white; letter-spacing: 2px;")
        
        subtitle = QtWidgets.QLabel(f"Admin: {self.username} | Supreme Access 🔥")
        subtitle.setAlignment(QtCore.Qt.AlignCenter)
        subtitle.setStyleSheet("font-size: 14px; color: rgba(255,255,255,0.9); font-weight: 600; margin-top: 8px;")
        
        h_layout.addWidget(title)
        h_layout.addWidget(subtitle)
        layout.addWidget(header)
        
        # Tabs
        self.tabs = QtWidgets.QTabWidget()
        layout.addWidget(self.tabs)
        
        self.setup_user_tab()
        self.setup_sql_tab()
        self.setup_logs_tab()
        
        # Bottom
        bottom = QtWidgets.QHBoxLayout()
        status = QtWidgets.QLabel("🟢 Online")
        status.setStyleSheet("background: #0f172a; border: 2px solid #22c55e; border-radius: 8px; padding: 10px 16px; color: #22c55e; font-weight: 700;")
        
        logout = QtWidgets.QPushButton("🚪 Logout")
        logout.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:1 #dc2626); }")
        logout.clicked.connect(self.close)
        
        bottom.addWidget(status)
        bottom.addStretch()
        bottom.addWidget(logout)
        layout.addLayout(bottom)
        
    def setup_user_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(12)
        
        # Filters
        filter_frame = QtWidgets.QFrame()
        filter_frame.setStyleSheet("QFrame { background: #1e293b; border: 2px solid #334155; border-radius: 12px; padding: 16px; }")
        filter_layout = QtWidgets.QHBoxLayout(filter_frame)
        
        self.search = QtWidgets.QLineEdit()
        self.search.setPlaceholderText("🔍 Search username...")
        self.search.textChanged.connect(self.filter_users)
        
        self.role_filter = QtWidgets.QComboBox()
        self.role_filter.addItems(["All Roles", "admin", "penerbit", "user"])
        self.role_filter.currentTextChanged.connect(self.filter_users)
        
        self.status_filter = QtWidgets.QComboBox()
        self.status_filter.addItems(["All Status", "Active", "Banned"])
        self.status_filter.currentTextChanged.connect(self.filter_users)
        
        filter_layout.addWidget(self.search, 3)
        filter_layout.addWidget(self.role_filter, 1)
        filter_layout.addWidget(self.status_filter, 1)
        layout.addWidget(filter_frame)
        
        # Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        refresh = QtWidgets.QPushButton("🔄 Refresh")
        refresh.clicked.connect(self.load_users)
        refresh.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #22c55e, stop:1 #16a34a); }")
        
        export = QtWidgets.QPushButton("📊 Export")
        export.clicked.connect(self.export_users)
        
        self.count = QtWidgets.QLabel("Total: 0")
        self.count.setStyleSheet("background: #6366f1; color: white; padding: 10px 16px; border-radius: 8px; font-weight: 700;")
        
        btn_layout.addWidget(refresh)
        btn_layout.addWidget(export)
        btn_layout.addStretch()
        btn_layout.addWidget(self.count)
        layout.addLayout(btn_layout)
        
        # Table
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Username", "Role", "Status", "Actions", "Stats"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(60)  # Row height
        self.table.setColumnWidth(0, 70)
        self.table.setColumnWidth(2, 130)
        self.table.setColumnWidth(3, 130)
        self.table.setColumnWidth(4, 350)
        self.table.setColumnWidth(5, 100)
        layout.addWidget(self.table)
        
        self.tabs.addTab(tab, "👥 Users")
        
    def setup_sql_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(12)
        
        info = QtWidgets.QLabel("⚡ Railway PostgreSQL Query Executor")
        info.setStyleSheet("background: #1e293b; border: 2px solid #6366f1; border-radius: 12px; padding: 16px; font-size: 16px; font-weight: 700; color: #6366f1;")
        layout.addWidget(info)
        
        # SPLIT LAYOUT: Query Left | Results Right
        splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        
        # LEFT SIDE: Query Panel
        left_panel = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)
        
        query_label = QtWidgets.QLabel("📝 SQL Query:")
        query_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #6366f1;")
        left_layout.addWidget(query_label)
        
        self.sql_input = QtWidgets.QPlainTextEdit()
        self.sql_input.setPlaceholderText("SELECT * FROM users LIMIT 10;")
        self.sql_input.setFont(QtGui.QFont("Consolas", 11))
        left_layout.addWidget(self.sql_input)
        
        # Quick queries
        quick = QtWidgets.QVBoxLayout()
        quick_label = QtWidgets.QLabel("⚡ Quick Queries:")
        quick_label.setStyleSheet("font-size: 12px; font-weight: 700; color: #94a3b8; margin-top: 8px;")
        quick.addWidget(quick_label)
        
        queries = [
            ("👥 Users", "SELECT * FROM users LIMIT 10;"),
            ("📰 Articles", "SELECT * FROM articles LIMIT 10;"),
            ("🔍 Articles Structure", "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'articles' ORDER BY ordinal_position;"),
            ("📋 All Tables", "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE' ORDER BY table_name;")
        ]
        
        for label, query in queries:
            btn = QtWidgets.QPushButton(label)
            btn.setStyleSheet("QPushButton { background: #334155; font-size: 11px; padding: 10px; text-align: left; }")
            btn.clicked.connect(lambda _, q=query: self.sql_input.setPlainText(q))
            quick.addWidget(btn)
        
        left_layout.addLayout(quick)
        
        exec_btn = QtWidgets.QPushButton("▶️ Execute Query")
        exec_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #22c55e, stop:1 #16a34a); padding: 14px; font-size: 15px; font-weight: 700; }")
        exec_btn.clicked.connect(self.execute_sql)
        left_layout.addWidget(exec_btn)
        
        splitter.addWidget(left_panel)
        
        # RIGHT SIDE: Results Panel
        right_panel = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)
        
        result_label = QtWidgets.QLabel("📊 Query Results:")
        result_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #6366f1;")
        right_layout.addWidget(result_label)
        
        self.sql_result = QtWidgets.QTableWidget()
        right_layout.addWidget(self.sql_result)
        
        self.sql_info = QtWidgets.QLabel("Ready... Execute a query to see results")
        self.sql_info.setStyleSheet("background: #0f172a; border: 2px solid #334155; border-radius: 8px; padding: 10px; color: #94a3b8;")
        right_layout.addWidget(self.sql_info)
        
        splitter.addWidget(right_panel)
        
        # Set initial sizes: 40% left, 60% right
        splitter.setSizes([400, 600])
        
        layout.addWidget(splitter)
        
        self.tabs.addTab(tab, "⚡ SQL")
        
    def setup_logs_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(12)
        
        ctrl = QtWidgets.QHBoxLayout()
        clear = QtWidgets.QPushButton("🗑️ Clear")
        clear.clicked.connect(self.clear_logs)
        clear.setStyleSheet("QPushButton { background: #64748b; }")
        
        export = QtWidgets.QPushButton("💾 Export")
        export.clicked.connect(self.export_logs)
        
        ctrl.addWidget(clear)
        ctrl.addWidget(export)
        ctrl.addStretch()
        layout.addLayout(ctrl)
        
        self.logs = QtWidgets.QTextEdit()
        self.logs.setReadOnly(True)
        self.logs.setFont(QtGui.QFont("Consolas", 10))
        self.logs.setStyleSheet("QTextEdit { background: #0a0f1e; color: #10b981; border: 2px solid #1e293b; }")
        layout.addWidget(self.logs)
        
        self.tabs.addTab(tab, "📝 Logs")
        
    def load_users(self):
        try:
            self.all_users = get_all_users_with_ban_status()
            self.display_users(self.all_users)
            self.count.setText(f"Total: {len(self.all_users)}")
            self.log(f"✅ Loaded {len(self.all_users)} users")
        except Exception as e:
            self.log(f"❌ Error: {e}")
            QtWidgets.QMessageBox.critical(self, "Error", str(e))
            
    def display_users(self, users):
        self.table.setRowCount(0)
        for r, (uid, uname, role, banned) in enumerate(users):
            self.table.insertRow(r)
            
            # ID
            item = QtWidgets.QTableWidgetItem(str(uid))
            item.setTextAlignment(QtCore.Qt.AlignCenter)
            item.setFont(QtGui.QFont("Segoe UI", 12, QtGui.QFont.Bold))
            self.table.setItem(r, 0, item)
            
            # Username
            uname_item = QtWidgets.QTableWidgetItem(uname)
            uname_item.setFont(QtGui.QFont("Segoe UI", 13, QtGui.QFont.Bold))
            self.table.setItem(r, 1, uname_item)
            
            # Role
            role_w = QtWidgets.QLabel(role.upper())
            colors = {'admin': ('#fbbf24', '#78350f'), 'penerbit': ('#60a5fa', '#1e3a8a'), 'user': ('#94a3b8', '#1e293b')}
            bg, fg = colors.get(role, colors['user'])
            role_w.setStyleSheet(f"background: {bg}; color: {fg}; padding: 8px 14px; border-radius: 8px; font-weight: 900; font-size: 12px;")
            role_w.setAlignment(QtCore.Qt.AlignCenter)
            self.table.setCellWidget(r, 2, self.center(role_w))
            
            # Status
            status_w = QtWidgets.QLabel("🚫 BANNED" if banned else "✅ ACTIVE")
            status_w.setStyleSheet(f"background: {'#fee2e2' if banned else '#d1fae5'}; color: {'#991b1b' if banned else '#065f46'}; padding: 8px 14px; border-radius: 8px; font-weight: 900; font-size: 12px;")
            status_w.setAlignment(QtCore.Qt.AlignCenter)
            self.table.setCellWidget(r, 3, self.center(status_w))
            
            # Actions
            if uname != 'admin':
                actions = QtWidgets.QWidget()
                a_layout = QtWidgets.QHBoxLayout(actions)
                a_layout.setContentsMargins(8, 4, 8, 4)
                a_layout.setSpacing(8)
                
                ban = QtWidgets.QPushButton("✅ Unban" if banned else "🚫 Ban")
                ban.setStyleSheet(f"QPushButton {{ background: {'#22c55e' if banned else '#ef4444'}; padding: 8px 16px; font-size: 12px; font-weight: 700; min-height: 36px; }}")
                ban.clicked.connect(lambda _, u=uid, n=uname, b=banned: self.toggle_ban(u, n, b))
                
                role_btn = QtWidgets.QPushButton("🔄 Role")
                role_btn.setStyleSheet("QPushButton { background: #6366f1; padding: 8px 16px; font-size: 12px; font-weight: 700; min-height: 36px; }")
                role_btn.clicked.connect(lambda _, u=uid, n=uname, ro=role: self.change_role(u, n, ro))
                
                del_btn = QtWidgets.QPushButton("🗑️")
                del_btn.setFixedSize(40, 36)
                del_btn.setStyleSheet("QPushButton { background: #64748b; font-size: 16px; }")
                del_btn.clicked.connect(lambda _, u=uid, n=uname: self.delete_user_confirm(u, n))
                
                a_layout.addWidget(ban)
                a_layout.addWidget(role_btn)
                a_layout.addWidget(del_btn)
                a_layout.addStretch()
                self.table.setCellWidget(r, 4, actions)
            else:
                protected = QtWidgets.QLabel("⚡ PROTECTED")
                protected.setStyleSheet("background: #7c3aed; color: white; padding: 8px 14px; border-radius: 8px; font-weight: 900; font-size: 12px;")
                protected.setAlignment(QtCore.Qt.AlignCenter)
                self.table.setCellWidget(r, 4, self.center(protected))
            
            # Stats
            stats = QtWidgets.QPushButton("📊")
            stats.setFixedSize(44, 36)
            stats.setStyleSheet("QPushButton { background: #8b5cf6; font-size: 18px; }")
            stats.clicked.connect(lambda _, u=uid, n=uname: self.show_stats(u, n))
            self.table.setCellWidget(r, 5, self.center(stats))
            
    def filter_users(self):
        search = self.search.text().lower()
        role = self.role_filter.currentText()
        status = self.status_filter.currentText()
        
        filtered = []
        for uid, uname, urole, banned in self.all_users:
            if search and search not in uname.lower():
                continue
            if role != "All Roles" and urole != role:
                continue
            if status == "Active" and banned:
                continue
            if status == "Banned" and not banned:
                continue
            filtered.append((uid, uname, urole, banned))
        
        self.display_users(filtered)
        self.count.setText(f"Showing: {len(filtered)} / {len(self.all_users)}")
        
    def toggle_ban(self, uid, uname, is_banned):
        action = "Unban" if is_banned else "Ban"
        reply = QtWidgets.QMessageBox.question(self, f"{action} User", f"{action} '{uname}'?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            try:
                unban_user(uid) if is_banned else ban_user(uid)
                self.log(f"{'✅' if is_banned else '🚫'} {action}ned: {uname}")
                self.log_action(action.upper(), uname, f"{action}ned user")
                self.load_users()
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", str(e))
                
    def change_role(self, uid, uname, current):
        roles = ["user", "penerbit", "admin"]
        new, ok = QtWidgets.QInputDialog.getItem(self, "Change Role", f"Select role for '{uname}':", roles, roles.index(current), False)
        if ok and new != current:
            try:
                change_user_role(uid, new)
                self.log(f"🔄 Changed {uname} role to {new}")
                self.log_action("CHANGE_ROLE", uname, f"Changed to {new}")
                self.load_users()
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", str(e))
                
    def delete_user_confirm(self, uid, uname):
        reply = QtWidgets.QMessageBox.warning(self, "Delete User", f"⚠️ DELETE '{uname}'?\n\nCANNOT BE UNDONE!", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            try:
                delete_user(uid)
                self.log(f"🗑️ Deleted: {uname}")
                self.log_action("DELETE", uname, "Deleted user")
                self.load_users()
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", str(e))
                
    def show_stats(self, uid, uname):
        try:
            stats = get_user_stats(uid)
            msg = f"📊 Stats: {uname}\n\nID: {uid}\nArticles: {stats.get('articles', 0)}\nComments: {stats.get('comments', 0)}\nCreated: {stats.get('created_at', 'N/A')}"
            QtWidgets.QMessageBox.information(self, "User Stats", msg)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", str(e))
            
    def execute_sql(self):
        query = self.sql_input.toPlainText().strip()
        if not query:
            return
        
        if any(kw in query.upper() for kw in ['DELETE', 'DROP', 'TRUNCATE', 'ALTER']):
            reply = QtWidgets.QMessageBox.warning(self, "Destructive Op", "⚠️ DESTRUCTIVE!\n\nContinue?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
            if reply == QtWidgets.QMessageBox.No:
                return
        
        start = datetime.datetime.now()
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(query)
            
            if cur.description:
                cols = [d[0] for d in cur.description]
                rows = cur.fetchall()
                
                self.sql_result.clear()
                self.sql_result.setColumnCount(len(cols))
                self.sql_result.setRowCount(len(rows))
                self.sql_result.setHorizontalHeaderLabels(cols)
                
                # AUTO RESIZE COLUMNS TO FIT CONTENT
                self.sql_result.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
                
                # BIGGER ROW HEIGHT
                self.sql_result.verticalHeader().setDefaultSectionSize(40)
                
                # BIGGER FONT FOR CELLS
                for r, row in enumerate(rows):
                    for c, val in enumerate(row):
                        item = QtWidgets.QTableWidgetItem(str(val))
                        item.setFont(QtGui.QFont("Segoe UI", 12, QtGui.QFont.Bold))
                        self.sql_result.setItem(r, c, item)
                
                elapsed = (datetime.datetime.now() - start).total_seconds()
                self.sql_info.setText(f"✅ Success | {len(rows)} rows | {elapsed:.3f}s")
                self.log(f"⚡ Query: {len(rows)} rows")
            else:
                conn.commit()
                elapsed = (datetime.datetime.now() - start).total_seconds()
                self.sql_info.setText(f"✅ Success | {cur.rowcount} rows affected | {elapsed:.3f}s")
                self.sql_result.clear()
                self.log(f"⚡ Query: {cur.rowcount} affected")
            
            cur.close()
            release_connection(conn)
            self.log_action("SQL", "", query[:100])
        except Exception as e:
            self.sql_info.setText(f"❌ Error: {str(e)}")
            self.log(f"❌ SQL Error: {e}")
            QtWidgets.QMessageBox.critical(self, "SQL Error", str(e))
            
    def export_users(self):
        file, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Export", f"users_{datetime.date.today()}.json", "JSON (*.json)")
        if file:
            try:
                data = [{'id': u[0], 'username': u[1], 'role': u[2], 'banned': u[3]} for u in self.all_users]
                with open(file, 'w') as f:
                    json.dump(data, f, indent=2)
                self.log(f"📊 Exported to {file}")
                QtWidgets.QMessageBox.information(self, "Success", f"Exported to:\n{file}")
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", str(e))
                
    def export_logs(self):
        file, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Export Logs", f"logs_{datetime.date.today()}.txt", "Text (*.txt)")
        if file:
            try:
                with open(file, 'w') as f:
                    f.write(self.logs.toPlainText())
                QtWidgets.QMessageBox.information(self, "Success", f"Exported to:\n{file}")
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", str(e))
                
    def clear_logs(self):
        if QtWidgets.QMessageBox.question(self, "Clear", "Clear logs?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No) == QtWidgets.QMessageBox.Yes:
            self.logs.clear()
            self.log("🗑️ Cleared")
            
    def center(self, widget):
        container = QtWidgets.QWidget()
        layout = QtWidgets.QHBoxLayout(container)
        layout.addWidget(widget)
        layout.setAlignment(QtCore.Qt.AlignCenter)
        layout.setContentsMargins(0, 0, 0, 0)
        return container
        
    def log(self, msg):
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.logs.append(f"[{ts}] {msg}")
        self.logs.verticalScrollBar().setValue(self.logs.verticalScrollBar().maximum())
        
    def log_action(self, action, target, details):
        try:
            with sqlite3.connect(self.db) as conn:
                conn.execute("INSERT INTO admin_actions (admin_username, action, target_user, details) VALUES (?, ?, ?, ?)", (self.username, action, target, details))
        except:
            pass


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.Window, QtGui.QColor(15, 23, 42))
    palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(226, 232, 240))
    app.setPalette(palette)
    window = ModernAdminDashboard("admin")
    window.show()
    sys.exit(app.exec_())