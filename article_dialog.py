# article_dialog.py - Article View Dialog
from PyQt5 import QtWidgets, QtCore
from app_db_fixed import get_connection, release_connection
import datetime


class ArticleViewDialog(QtWidgets.QDialog):
    def __init__(self, article_id, title, content, author, created_at, like_count, comment_count, is_liked, is_bookmarked, username, parent=None):
        super().__init__(parent)
        self.article_id = article_id
        self.username = username
        self.is_liked = is_liked
        self.is_bookmarked = is_bookmarked
        self.like_count = like_count
        
        self.setWindowTitle(f"📰 {title}")
        self.setGeometry(150, 100, 1000, 750)
        self.setStyleSheet("""
            QDialog { background: #0a0f1e; }
            QTextEdit { 
                background: #1e1b4b; border: 2px solid #312e81; border-radius: 8px; 
                padding: 12px; color: #e0e7ff;
            }
            QPushButton { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #a855f7); 
                color: white; border: none; padding: 10px 20px; border-radius: 8px; font-weight: 600;
            }
            QListWidget {
                background: #1e1b4b; border: 2px solid #312e81; border-radius: 8px; padding: 8px; color: #e0e7ff;
            }
        """)
        
        layout = QtWidgets.QVBoxLayout(self)
        
        # Header
        header = QtWidgets.QLabel(f"📰 {title}\n👤 {author} | 📅 {created_at} | 💬 {comment_count}")
        header.setStyleSheet("font-size: 16px; font-weight: 700; color: #a855f7; padding: 16px;")
        header.setWordWrap(True)
        layout.addWidget(header)
        
        # Actions
        action_layout = QtWidgets.QHBoxLayout()
        
        self.like_btn = QtWidgets.QPushButton(f"{'❤️' if self.is_liked else '🤍'} ({self.like_count})")
        self.like_btn.setStyleSheet(f"QPushButton {{ background: {'#ef4444' if self.is_liked else '#64748b'}; }}")
        self.like_btn.clicked.connect(self.toggle_like)
        
        self.bookmark_btn = QtWidgets.QPushButton(f"{'🔖' if self.is_bookmarked else '📑'}")
        self.bookmark_btn.setStyleSheet(f"QPushButton {{ background: {'#f59e0b' if self.is_bookmarked else '#64748b'}; }}")
        self.bookmark_btn.clicked.connect(self.toggle_bookmark)
        
        action_layout.addWidget(self.like_btn)
        action_layout.addWidget(self.bookmark_btn)
        action_layout.addStretch()
        layout.addLayout(action_layout)
        
        # Content
        content_text = QtWidgets.QTextEdit()
        content_text.setReadOnly(True)
        content_text.setPlainText(content)
        layout.addWidget(content_text, 2)
        
        # Comments
        self.comment_list = QtWidgets.QListWidget()
        layout.addWidget(self.comment_list, 1)
        
        self.comment_input = QtWidgets.QTextEdit()
        self.comment_input.setPlaceholderText("Comment...")
        self.comment_input.setMaximumHeight(80)
        layout.addWidget(self.comment_input)
        
        # Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        add = QtWidgets.QPushButton("💬 Add")
        add.clicked.connect(self.add_comment)
        add.setStyleSheet("QPushButton { background: #10b981; }")
        
        close_btn = QtWidgets.QPushButton("❌")
        close_btn.clicked.connect(self.close)
        close_btn.setStyleSheet("QPushButton { background: #64748b; }")
        
        btn_layout.addWidget(add)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)
        
        self.load_comments()
        
    def toggle_like(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            if self.is_liked:
                cur.execute("DELETE FROM article_likes WHERE article_id = %s AND username = %s", (self.article_id, self.username))
                self.is_liked = False
                self.like_count -= 1
                self.like_btn.setText(f"🤍 ({self.like_count})")
                self.like_btn.setStyleSheet("QPushButton { background: #64748b; }")
            else:
                cur.execute("INSERT INTO article_likes (article_id, username, liked_at) VALUES (%s, %s, %s)", (self.article_id, self.username, datetime.datetime.now()))
                self.is_liked = True
                self.like_count += 1
                self.like_btn.setText(f"❤️ ({self.like_count})")
                self.like_btn.setStyleSheet("QPushButton { background: #ef4444; }")
            
            conn.commit()
            cur.close()
            release_connection(conn)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", str(e))
            
    def toggle_bookmark(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            if self.is_bookmarked:
                cur.execute("DELETE FROM bookmarks WHERE article_id = %s AND username = %s", (self.article_id, self.username))
                self.is_bookmarked = False
                self.bookmark_btn.setText("📑")
                self.bookmark_btn.setStyleSheet("QPushButton { background: #64748b; }")
            else:
                cur.execute("INSERT INTO bookmarks (article_id, username, created_at) VALUES (%s, %s, %s)", (self.article_id, self.username, datetime.datetime.now()))
                self.is_bookmarked = True
                self.bookmark_btn.setText("🔖")
                self.bookmark_btn.setStyleSheet("QPushButton { background: #f59e0b; }")
            
            conn.commit()
            cur.close()
            release_connection(conn)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", str(e))
            
    def load_comments(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                SELECT content, created_at, username
                FROM comments
                WHERE article_id = %s AND is_deleted = FALSE
                ORDER BY created_at DESC
            """, (self.article_id,))
            
            self.comment_list.clear()
            for content, created_at, username in cur.fetchall():
                date_str = created_at.strftime("%Y-%m-%d %H:%M") if hasattr(created_at, 'strftime') else str(created_at)[:16]
                self.comment_list.addItem(f"👤 {username} - {date_str}\n💬 {content}")
            
            cur.close()
            release_connection(conn)
        except Exception as e:
            print(f"Error: {e}")
            
    def add_comment(self):
        content = self.comment_input.toPlainText().strip()
        if not content:
            return
        
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                INSERT INTO comments (article_id, username, content, created_at, is_deleted)
                VALUES (%s, %s, %s, %s, FALSE)
            """, (self.article_id, self.username, content, datetime.datetime.now()))
            
            conn.commit()
            cur.close()
            release_connection(conn)
            
            self.comment_input.clear()
            self.load_comments()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", str(e))