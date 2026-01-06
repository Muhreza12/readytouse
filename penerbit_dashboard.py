# penerbit_dashboard.py - UPGRADED WITH DRAFT, TAGS, ANALYTICS! 🚀
import os
import io
import datetime
from typing import Optional
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtGui import QPixmap
from app_db_fixed import heartbeat, end_session, get_connection, release_connection

try:
    from PIL import Image
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False

MAX_IMAGE_SIZE_MB = 5
MAX_IMAGE_WIDTH = 1920
IMAGE_QUALITY = 85


class ModernStatCard(QtWidgets.QFrame):
    def __init__(self, title, value, icon, color1, color2, parent=None):
        super().__init__(parent)
        self.setFixedHeight(120)
        self.setStyleSheet(f"""
            ModernStatCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {color1}, stop:1 {color2});
                border-radius: 16px;
                border: 2px solid rgba(255,255,255,0.1);
            }}
        """)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(8)
        
        icon_lbl = QtWidgets.QLabel(icon)
        icon_lbl.setStyleSheet("font-size: 32px; color: white;")
        icon_lbl.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(icon_lbl)
        
        self.value_lbl = QtWidgets.QLabel(str(value))
        self.value_lbl.setStyleSheet("font-size: 28px; font-weight: 900; color: white;")
        self.value_lbl.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(self.value_lbl)
        
        title_lbl = QtWidgets.QLabel(title)
        title_lbl.setStyleSheet("font-size: 11px; font-weight: 700; color: rgba(255,255,255,0.8); text-transform: uppercase;")
        title_lbl.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(title_lbl)
        
    def update_value(self, value):
        self.value_lbl.setText(str(value))


class ArticleItemWidget(QtWidgets.QWidget):
    edit_clicked = QtCore.pyqtSignal(int)
    delete_clicked = QtCore.pyqtSignal(int)
    publish_clicked = QtCore.pyqtSignal(int)
    
    def __init__(self, article_id, title, status, created_at, views, likes, comments, tags, parent=None):
        super().__init__(parent)
        self.article_id = article_id
        self.setStyleSheet("""
            ArticleItemWidget {
                background: #1e1b4b;
                border-radius: 12px;
                border: 2px solid #312e81;
            }
            ArticleItemWidget:hover {
                background: #2d2a5e;
                border-color: #6366f1;
            }
        """)
        
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        info_layout = QtWidgets.QVBoxLayout()
        info_layout.setSpacing(4)
        
        title_lbl = QtWidgets.QLabel(title)
        title_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #e0e7ff;")
        title_lbl.setWordWrap(True)
        info_layout.addWidget(title_lbl)
        
        meta_text = f"📅 {created_at.strftime('%Y-%m-%d %H:%M') if hasattr(created_at, 'strftime') else str(created_at)[:16]}"
        meta_text += f" | 👁️ {views} | ❤️ {likes} | 💬 {comments}"
        if tags:
            meta_text += f" | 🏷️ {tags}"
        
        meta_lbl = QtWidgets.QLabel(meta_text)
        meta_lbl.setStyleSheet("font-size: 11px; color: #94a3b8;")
        info_layout.addWidget(meta_lbl)
        
        status_color = "#10b981" if status == "published" else "#f59e0b"
        status_text = "✅ Published" if status == "published" else "📝 Draft"
        status_lbl = QtWidgets.QLabel(status_text)
        status_lbl.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {status_color}; padding: 4px 8px; background: rgba(0,0,0,0.3); border-radius: 6px;")
        info_layout.addWidget(status_lbl)
        
        layout.addLayout(info_layout)
        layout.addStretch()
        
        actions_layout = QtWidgets.QVBoxLayout()
        actions_layout.setSpacing(6)
        
        edit_btn = QtWidgets.QPushButton("✏️ Edit")
        edit_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #a855f7); color: white; border: none; padding: 8px 16px; border-radius: 8px; font-weight: 600; font-size: 12px; } QPushButton:hover { background: #4f46e5; }")
        edit_btn.clicked.connect(lambda: self.edit_clicked.emit(self.article_id))
        actions_layout.addWidget(edit_btn)
        
        if status == "draft":
            publish_btn = QtWidgets.QPushButton("🚀 Publish")
            publish_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:1 #059669); color: white; border: none; padding: 8px 16px; border-radius: 8px; font-weight: 600; font-size: 12px; } QPushButton:hover { background: #059669; }")
            publish_btn.clicked.connect(lambda: self.publish_clicked.emit(self.article_id))
            actions_layout.addWidget(publish_btn)
        
        delete_btn = QtWidgets.QPushButton("🗑️ Delete")
        delete_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:1 #dc2626); color: white; border: none; padding: 8px 16px; border-radius: 8px; font-weight: 600; font-size: 12px; } QPushButton:hover { background: #dc2626; }")
        delete_btn.clicked.connect(lambda: self.delete_clicked.emit(self.article_id))
        actions_layout.addWidget(delete_btn)
        
        layout.addLayout(actions_layout)


class PenerbitDashboard(QtWidgets.QMainWindow):
    def __init__(self, username: str, session_id: Optional[int] = None):
        super().__init__()
        self.username = username
        self.session_id = session_id
        self.user_id = None
        self.current_image_data = None
        self.current_image_filename = None
        self.editing_article_id = None
        
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE username = %s", (username,))
            result = cur.fetchone()
            if result:
                self.user_id = result[0]
            cur.close()
            release_connection(conn)
        except:
            pass
        
        self.setWindowTitle(f"🔮 CRYPTO INSIGHT — PENERBIT DASHBOARD")
        self.setGeometry(100, 50, 1400, 900)
        self.setMinimumSize(1200, 800)
        
        self.apply_style()
        self.setup_ui()
        self.load_stats()
        
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.keep_alive)
        self.timer.start(30000)
        
    def apply_style(self):
        self.setStyleSheet("""
            QMainWindow { background: #0a0f1e; }
            QWidget { background: transparent; color: #e0e7ff; font-family: 'Segoe UI'; }
            QTabWidget::pane { background: #1e1b4b; border-radius: 12px; border: 2px solid #312e81; }
            QTabBar::tab { background: #1e1b4b; color: #94a3b8; padding: 14px 28px; margin-right: 4px; border-radius: 12px 12px 0 0; font-weight: 700; font-size: 13px; }
            QTabBar::tab:selected { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #a855f7); color: white; }
            QTabBar::tab:hover:!selected { background: #312e81; }
            QLineEdit, QTextEdit, QComboBox { background: #1e1b4b; border: 2px solid #312e81; border-radius: 10px; padding: 12px; color: #e0e7ff; font-size: 14px; }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus { border-color: #6366f1; }
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #a855f7); color: white; border: none; padding: 14px 28px; border-radius: 10px; font-weight: 700; font-size: 14px; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4f46e5, stop:1 #9333ea); }
            QListWidget { background: transparent; border: none; }
            QScrollArea { background: transparent; border: none; }
        """)
        
    def setup_ui(self):
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QVBoxLayout(central)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header = QtWidgets.QFrame()
        header.setStyleSheet("QFrame { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:0.5 #a855f7, stop:1 #ec4899); border-radius: 16px; padding: 20px; }")
        h_layout = QtWidgets.QHBoxLayout(header)
        
        title = QtWidgets.QLabel("⚡ PENERBIT DASHBOARD ⚡")
        title.setStyleSheet("font-size: 32px; font-weight: 900; color: white;")
        
        subtitle = QtWidgets.QLabel(f"Welcome, {self.username}!")
        subtitle.setStyleSheet("font-size: 14px; color: rgba(255,255,255,0.9); font-weight: 600;")
        
        h_layout.addWidget(title)
        h_layout.addStretch()
        h_layout.addWidget(subtitle)
        layout.addWidget(header)
        
        stats_layout = QtWidgets.QHBoxLayout()
        stats_layout.setSpacing(12)
        
        self.total_card = ModernStatCard("Total Articles", "0", "📰", "#6366f1", "#8b5cf6")
        self.published_card = ModernStatCard("Published", "0", "✅", "#10b981", "#059669")
        self.drafts_card = ModernStatCard("Drafts", "0", "📝", "#f59e0b", "#d97706")
        self.views_card = ModernStatCard("Total Views", "0", "👁️", "#ec4899", "#db2777")
        
        stats_layout.addWidget(self.total_card)
        stats_layout.addWidget(self.published_card)
        stats_layout.addWidget(self.drafts_card)
        stats_layout.addWidget(self.views_card)
        
        layout.addLayout(stats_layout)
        
        self.tabs = QtWidgets.QTabWidget()
        
        self.setup_create_tab()
        self.setup_my_articles_tab()
        self.setup_analytics_tab()
        
        layout.addWidget(self.tabs)
        
        logout_btn = QtWidgets.QPushButton("🚪 Logout")
        logout_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:1 #dc2626); max-width: 200px; }")
        logout_btn.clicked.connect(self.logout)
        
        logout_layout = QtWidgets.QHBoxLayout()
        logout_layout.addStretch()
        logout_layout.addWidget(logout_btn)
        layout.addLayout(logout_layout)
        
    def setup_create_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        
        scroll_widget = QtWidgets.QWidget()
        scroll_layout = QtWidgets.QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(20)
        
        title_label = QtWidgets.QLabel("📝 Article Title:")
        title_label.setStyleSheet("font-size: 16px; font-weight: 700; color: #a855f7;")
        scroll_layout.addWidget(title_label)
        
        self.title_input = QtWidgets.QLineEdit()
        self.title_input.setPlaceholderText("Enter article title...")
        self.title_input.setMinimumHeight(50)
        scroll_layout.addWidget(self.title_input)
        
        tag_cat_layout = QtWidgets.QHBoxLayout()
        tag_cat_layout.setSpacing(12)
        
        tags_layout = QtWidgets.QVBoxLayout()
        tags_label = QtWidgets.QLabel("🏷️ Tags (comma separated):")
        tags_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #10b981;")
        tags_layout.addWidget(tags_label)
        
        self.tags_input = QtWidgets.QLineEdit()
        self.tags_input.setPlaceholderText("e.g., Bitcoin, Ethereum, Trading")
        tags_layout.addWidget(self.tags_input)
        tag_cat_layout.addLayout(tags_layout)
        
        cat_layout = QtWidgets.QVBoxLayout()
        cat_label = QtWidgets.QLabel("📂 Category:")
        cat_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #f59e0b;")
        cat_layout.addWidget(cat_label)
        
        self.category_combo = QtWidgets.QComboBox()
        self.category_combo.addItems(["News", "Analysis", "Tutorial", "Market Update", "Opinion", "Technology"])
        cat_layout.addWidget(self.category_combo)
        tag_cat_layout.addLayout(cat_layout)
        
        scroll_layout.addLayout(tag_cat_layout)
        
        image_label = QtWidgets.QLabel("📸 Article Image (Optional):")
        image_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #6366f1;")
        scroll_layout.addWidget(image_label)
        
        image_layout = QtWidgets.QHBoxLayout()
        
        self.image_preview = QtWidgets.QLabel("No image selected")
        self.image_preview.setFixedSize(200, 150)
        self.image_preview.setAlignment(QtCore.Qt.AlignCenter)
        self.image_preview.setStyleSheet("QLabel { background: #1e1b4b; border: 2px dashed #6366f1; border-radius: 12px; color: #94a3b8; font-size: 12px; }")
        image_layout.addWidget(self.image_preview)
        
        image_buttons = QtWidgets.QVBoxLayout()
        
        upload_btn = QtWidgets.QPushButton("📤 Upload Image")
        upload_btn.clicked.connect(self.upload_image)
        upload_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #06b6d4, stop:1 #0891b2); }")
        image_buttons.addWidget(upload_btn)
        
        remove_img_btn = QtWidgets.QPushButton("🗑️ Remove Image")
        remove_img_btn.clicked.connect(self.remove_image)
        remove_img_btn.setStyleSheet("QPushButton { background: #64748b; }")
        image_buttons.addWidget(remove_img_btn)
        
        image_buttons.addStretch()
        image_layout.addLayout(image_buttons)
        image_layout.addStretch()
        
        scroll_layout.addLayout(image_layout)
        
        content_label = QtWidgets.QLabel("📄 Article Content:")
        content_label.setStyleSheet("font-size: 16px; font-weight: 700; color: #ec4899;")
        scroll_layout.addWidget(content_label)
        
        self.content_input = QtWidgets.QTextEdit()
        self.content_input.setPlaceholderText("Write your article here...")
        self.content_input.setMinimumHeight(300)
        scroll_layout.addWidget(self.content_input)
        
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)
        
        btn_layout = QtWidgets.QHBoxLayout()
        
        save_draft_btn = QtWidgets.QPushButton("💾 Save as Draft")
        save_draft_btn.clicked.connect(self.save_as_draft)
        save_draft_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f59e0b, stop:1 #d97706); }")
        
        publish_btn = QtWidgets.QPushButton("🚀 Publish Article")
        publish_btn.clicked.connect(self.publish_article)
        publish_btn.setStyleSheet("QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:1 #059669); }")
        
        clear_btn = QtWidgets.QPushButton("🗑️ Clear Form")
        clear_btn.clicked.connect(self.clear_form)
        clear_btn.setStyleSheet("QPushButton { background: #64748b; }")
        
        btn_layout.addWidget(save_draft_btn)
        btn_layout.addWidget(publish_btn)
        btn_layout.addWidget(clear_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.tabs.addTab(tab, "✍️ Create Article")
        
    def setup_my_articles_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_layout = QtWidgets.QHBoxLayout()
        
        header_label = QtWidgets.QLabel("📚 My Articles")
        header_label.setStyleSheet("font-size: 24px; font-weight: 900; color: #a855f7;")
        
        self.filter_combo = QtWidgets.QComboBox()
        self.filter_combo.addItems(["All Articles", "Published Only", "Drafts Only"])
        self.filter_combo.currentTextChanged.connect(self.load_my_articles)
        self.filter_combo.setStyleSheet("max-width: 200px;")
        
        refresh_btn = QtWidgets.QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_my_articles)
        refresh_btn.setStyleSheet("QPushButton { background: #10b981; max-width: 150px; }")
        
        header_layout.addWidget(header_label)
        header_layout.addStretch()
        header_layout.addWidget(self.filter_combo)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        self.articles_scroll = QtWidgets.QScrollArea()
        self.articles_scroll.setWidgetResizable(True)
        self.articles_scroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        
        self.articles_widget = QtWidgets.QWidget()
        self.articles_layout = QtWidgets.QVBoxLayout(self.articles_widget)
        self.articles_layout.setSpacing(12)
        self.articles_layout.addStretch()
        
        self.articles_scroll.setWidget(self.articles_widget)
        layout.addWidget(self.articles_scroll)
        
        self.tabs.addTab(tab, "📚 My Articles")
        
    def setup_analytics_tab(self):
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QtWidgets.QLabel("📊 Analytics & Insights")
        title.setStyleSheet("font-size: 28px; font-weight: 900; color: #10b981;")
        layout.addWidget(title)
        
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        
        scroll_widget = QtWidgets.QWidget()
        scroll_layout = QtWidgets.QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(20)
        
        overview_label = QtWidgets.QLabel("📈 Overview")
        overview_label.setStyleSheet("font-size: 20px; font-weight: 700; color: #6366f1;")
        scroll_layout.addWidget(overview_label)
        
        self.overview_text = QtWidgets.QTextEdit()
        self.overview_text.setReadOnly(True)
        self.overview_text.setMaximumHeight(150)
        self.overview_text.setStyleSheet("font-size: 14px; line-height: 1.6;")
        scroll_layout.addWidget(self.overview_text)
        
        top_label = QtWidgets.QLabel("🏆 Top 5 Articles (by views)")
        top_label.setStyleSheet("font-size: 20px; font-weight: 700; color: #f59e0b;")
        scroll_layout.addWidget(top_label)
        
        self.top_articles_list = QtWidgets.QListWidget()
        self.top_articles_list.setMaximumHeight(300)
        scroll_layout.addWidget(self.top_articles_list)
        
        recent_label = QtWidgets.QLabel("⏱️ Recent Activity")
        recent_label.setStyleSheet("font-size: 20px; font-weight: 700; color: #ec4899;")
        scroll_layout.addWidget(recent_label)
        
        self.recent_text = QtWidgets.QTextEdit()
        self.recent_text.setReadOnly(True)
        self.recent_text.setMaximumHeight(200)
        scroll_layout.addWidget(self.recent_text)
        
        scroll_layout.addStretch()
        
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)
        
        refresh_analytics = QtWidgets.QPushButton("🔄 Refresh Analytics")
        refresh_analytics.clicked.connect(self.load_analytics)
        refresh_analytics.setStyleSheet("QPushButton { background: #10b981; max-width: 250px; }")
        
        refresh_layout = QtWidgets.QHBoxLayout()
        refresh_layout.addStretch()
        refresh_layout.addWidget(refresh_analytics)
        layout.addLayout(refresh_layout)
        
        self.tabs.addTab(tab, "📊 Analytics")
        
    def load_stats(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("SELECT COUNT(*) FROM articles WHERE author_username = %s", (self.username,))
            total = cur.fetchone()[0]
            self.total_card.update_value(total)
            
            cur.execute("SELECT COUNT(*) FROM articles WHERE author_username = %s AND status = 'published'", (self.username,))
            published = cur.fetchone()[0]
            self.published_card.update_value(published)
            
            cur.execute("SELECT COUNT(*) FROM articles WHERE author_username = %s AND status = 'draft'", (self.username,))
            drafts = cur.fetchone()[0]
            self.drafts_card.update_value(drafts)
            
            cur.execute("SELECT COALESCE(SUM(views), 0) FROM articles WHERE author_username = %s", (self.username,))
            views = cur.fetchone()[0]
            self.views_card.update_value(views)
            
            cur.close()
            release_connection(conn)
        except Exception as e:
            print(f"Stats error: {e}")
            
    def load_my_articles(self):
        while self.articles_layout.count() > 1:
            item = self.articles_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            filter_text = self.filter_combo.currentText()
            if filter_text == "Published Only":
                where_clause = "AND status = 'published'"
            elif filter_text == "Drafts Only":
                where_clause = "AND status = 'draft'"
            else:
                where_clause = ""
            
            query = f"""
                SELECT a.id, a.title, a.status, a.created_at,
                       COALESCE(a.views, 0) as views,
                       (SELECT COUNT(*) FROM article_likes WHERE article_id = a.id) as likes,
                       (SELECT COUNT(*) FROM comments WHERE article_id = a.id AND is_deleted = FALSE) as comments,
                       a.tags
                FROM articles a
                WHERE a.author_username = %s {where_clause}
                ORDER BY a.created_at DESC
            """
            
            cur.execute(query, (self.username,))
            articles = cur.fetchall()
            
            if not articles:
                no_articles = QtWidgets.QLabel("📭 No articles found. Start writing!")
                no_articles.setStyleSheet("font-size: 16px; color: #94a3b8; padding: 40px;")
                no_articles.setAlignment(QtCore.Qt.AlignCenter)
                self.articles_layout.insertWidget(0, no_articles)
            else:
                for aid, title, status, created_at, views, likes, comments, tags in articles:
                    item = ArticleItemWidget(aid, title, status, created_at, views, likes, comments, tags)
                    item.edit_clicked.connect(self.edit_article)
                    item.delete_clicked.connect(self.delete_article)
                    item.publish_clicked.connect(self.publish_draft)
                    self.articles_layout.insertWidget(self.articles_layout.count() - 1, item)
            
            cur.close()
            release_connection(conn)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Failed to load articles: {e}")
            
    def load_analytics(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                SELECT COUNT(*) as total, COALESCE(SUM(views), 0) as total_views, COALESCE(AVG(views), 0) as avg_views
                FROM articles WHERE author_username = %s AND status = 'published'
            """, (self.username,))
            total, total_views, avg_views = cur.fetchone()
            
            cur.execute("""
                SELECT COUNT(*) FROM article_likes al JOIN articles a ON al.article_id = a.id WHERE a.author_username = %s
            """, (self.username,))
            total_likes = cur.fetchone()[0]
            
            cur.execute("""
                SELECT COUNT(*) FROM comments c JOIN articles a ON c.article_id = a.id
                WHERE a.author_username = %s AND c.is_deleted = FALSE
            """, (self.username,))
            total_comments = cur.fetchone()[0]
            
            overview = f"""📈 PERFORMANCE SUMMARY

📰 Published Articles: {total}
👁️ Total Views: {total_views:,}
📊 Average Views per Article: {avg_views:.1f}
❤️ Total Likes: {total_likes}
💬 Total Comments: {total_comments}
🎯 Engagement Rate: {((total_likes + total_comments) / max(total_views, 1) * 100):.2f}%
"""
            self.overview_text.setPlainText(overview)
            
            cur.execute("""
                SELECT title, views, (SELECT COUNT(*) FROM article_likes WHERE article_id = a.id) as likes
                FROM articles a WHERE author_username = %s AND status = 'published' ORDER BY views DESC LIMIT 5
            """, (self.username,))
            
            self.top_articles_list.clear()
            for idx, (title, views, likes) in enumerate(cur.fetchall(), 1):
                medal = ["🥇", "🥈", "🥉", "🏅", "🏅"][idx-1]
                item_text = f"{medal} {title}\n    👁️ {views:,} views | ❤️ {likes} likes"
                item = QtWidgets.QListWidgetItem(item_text)
                item.setForeground(QtGui.QBrush(QtGui.QColor("#e0e7ff")))
                self.top_articles_list.addItem(item)
            
            cur.execute("""
                SELECT title, created_at, status FROM articles WHERE author_username = %s ORDER BY created_at DESC LIMIT 5
            """, (self.username,))
            
            recent = "RECENT ARTICLES:\n\n"
            for title, created_at, status in cur.fetchall():
                status_icon = "✅" if status == "published" else "📝"
                date_str = created_at.strftime("%Y-%m-%d %H:%M") if hasattr(created_at, 'strftime') else str(created_at)[:16]
                recent += f"{status_icon} {title}\n    📅 {date_str}\n\n"
            
            self.recent_text.setPlainText(recent)
            
            cur.close()
            release_connection(conn)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Analytics error: {e}")
            
    def upload_image(self):
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg *.gif *.bmp)")
        if not filename:
            return
        
        try:
            file_size_mb = os.path.getsize(filename) / (1024 * 1024)
            if file_size_mb > MAX_IMAGE_SIZE_MB:
                QtWidgets.QMessageBox.warning(self, "File Too Large", f"Image size ({file_size_mb:.1f}MB) exceeds {MAX_IMAGE_SIZE_MB}MB limit.")
                return
            
            if PILLOW_AVAILABLE:
                img = Image.open(filename)
                if img.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                if img.width > MAX_IMAGE_WIDTH:
                    ratio = MAX_IMAGE_WIDTH / img.width
                    new_height = int(img.height * ratio)
                    img = img.resize((MAX_IMAGE_WIDTH, new_height), Image.Resampling.LANCZOS)
                
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='JPEG', quality=IMAGE_QUALITY, optimize=True)
                self.current_image_data = img_byte_arr.getvalue()
                
                pixmap = QtGui.QPixmap(filename)
                pixmap = pixmap.scaled(200, 150, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
                self.image_preview.setPixmap(pixmap)
            else:
                with open(filename, 'rb') as f:
                    self.current_image_data = f.read()
                pixmap = QtGui.QPixmap(filename)
                pixmap = pixmap.scaled(200, 150, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
                self.image_preview.setPixmap(pixmap)
            
            self.current_image_filename = os.path.basename(filename)
            QtWidgets.QMessageBox.information(self, "Success", "Image uploaded!")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Failed to upload image: {e}")
            
    def remove_image(self):
        self.current_image_data = None
        self.current_image_filename = None
        self.image_preview.clear()
        self.image_preview.setText("No image selected")
        
    def save_as_draft(self):
        self.save_article(status="draft")
        
    def publish_article(self):
        self.save_article(status="published")
        
    def save_article(self, status="published"):
        title = self.title_input.text().strip()
        content = self.content_input.toPlainText().strip()
        tags = self.tags_input.text().strip()
        category = self.category_combo.currentText()
        
        if not title:
            QtWidgets.QMessageBox.warning(self, "Missing Title", "Please enter article title")
            return
        if not content:
            QtWidgets.QMessageBox.warning(self, "Missing Content", "Please enter article content")
            return
        
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            if self.editing_article_id:
                if self.current_image_data:
                    cur.execute("""
                        UPDATE articles SET title = %s, content = %s, status = %s, tags = %s, category = %s,
                                          image_data = %s, image_filename = %s, updated_at = %s WHERE id = %s
                    """, (title, content, status, tags, category, self.current_image_data, 
                          self.current_image_filename, datetime.datetime.now(), self.editing_article_id))
                else:
                    cur.execute("""
                        UPDATE articles SET title = %s, content = %s, status = %s, tags = %s, category = %s, updated_at = %s WHERE id = %s
                    """, (title, content, status, tags, category, datetime.datetime.now(), self.editing_article_id))
                msg = f"Article updated and {'published' if status == 'published' else 'saved as draft'}!"
            else:
                if self.current_image_data:
                    cur.execute("""
                        INSERT INTO articles (title, content, author_username, status, tags, category, image_data, image_filename, created_at, views)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 0)
                    """, (title, content, self.username, status, tags, category, self.current_image_data, self.current_image_filename, datetime.datetime.now()))
                else:
                    cur.execute("""
                        INSERT INTO articles (title, content, author_username, status, tags, category, created_at, views)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, 0)
                    """, (title, content, self.username, status, tags, category, datetime.datetime.now()))
                msg = f"Article {'published' if status == 'published' else 'saved as draft'}!"
            
            conn.commit()
            cur.close()
            release_connection(conn)
            
            QtWidgets.QMessageBox.information(self, "Success", msg)
            self.clear_form()
            self.load_stats()
            self.load_my_articles()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Failed to save article: {e}")
            
    def clear_form(self):
        self.title_input.clear()
        self.content_input.clear()
        self.tags_input.clear()
        self.category_combo.setCurrentIndex(0)
        self.remove_image()
        self.editing_article_id = None
        
    def edit_article(self, article_id):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT title, content, tags, category, image_data, image_filename FROM articles WHERE id = %s", (article_id,))
            result = cur.fetchone()
            if not result:
                QtWidgets.QMessageBox.warning(self, "Not Found", "Article not found")
                return
            
            title, content, tags, category, image_data, image_filename = result
            
            self.title_input.setText(title or "")
            self.content_input.setPlainText(content or "")
            self.tags_input.setText(tags or "")
            
            idx = self.category_combo.findText(category or "News")
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
            
            if image_data:
                self.current_image_data = bytes(image_data)
                self.current_image_filename = image_filename
                pixmap = QtGui.QPixmap()
                pixmap.loadFromData(self.current_image_data)
                pixmap = pixmap.scaled(200, 150, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
                self.image_preview.setPixmap(pixmap)
            
            self.editing_article_id = article_id
            self.tabs.setCurrentIndex(0)
            
            cur.close()
            release_connection(conn)
            QtWidgets.QMessageBox.information(self, "Edit Mode", "Article loaded for editing!")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Failed to load article: {e}")
            
    def delete_article(self, article_id):
        reply = QtWidgets.QMessageBox.question(self, "Confirm Delete", "Are you sure you want to delete this article?",
                                               QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            try:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("DELETE FROM articles WHERE id = %s", (article_id,))
                conn.commit()
                cur.close()
                release_connection(conn)
                QtWidgets.QMessageBox.information(self, "Deleted", "Article deleted!")
                self.load_stats()
                self.load_my_articles()
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", f"Failed to delete: {e}")
                
    def publish_draft(self, article_id):
        reply = QtWidgets.QMessageBox.question(self, "Publish Draft", "Publish this draft article?",
                                               QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            try:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("UPDATE articles SET status = 'published', updated_at = %s WHERE id = %s",
                           (datetime.datetime.now(), article_id))
                conn.commit()
                cur.close()
                release_connection(conn)
                QtWidgets.QMessageBox.information(self, "Published", "Article published!")
                self.load_stats()
                self.load_my_articles()
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Error", f"Failed to publish: {e}")
                
    def keep_alive(self):
        try:
            if self.user_id:
                heartbeat(self.user_id)
        except:
            pass
            
    def logout(self):
        reply = QtWidgets.QMessageBox.question(self, "Logout", "Are you sure you want to logout?",
                                               QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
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
    window = PenerbitDashboard("testpenerbit", 12345)
    window.show()
    sys.exit(app.exec_())