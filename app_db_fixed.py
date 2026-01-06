# app_db_fixed.py - Railway PostgreSQL Connection WITH ALL MISSING FUNCTIONS ADDED
import psycopg2
from psycopg2 import pool
from typing import Dict, Optional, List, Tuple
import secrets
import hashlib

# ========== RAILWAY DATABASE CONNECTION ==========
DATABASE_URL = "postgresql://postgres:WuZnoaOPPcCPpsPQcpJZdiswoenTjoXE@yamabiko.proxy.rlwy.net:28518/railway?sslmode=require"

# Connection pool
connection_pool = None


# ========== CONNECTION POOL MANAGEMENT ==========

def create_connection_pool():
    """Create database connection pool"""
    global connection_pool
    try:
        connection_pool = psycopg2.pool.SimpleConnectionPool(
            1, 20,
            DATABASE_URL
        )
        print("✅ Connected to Railway PostgreSQL")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False


def get_connection():
    """Get connection from pool"""
    if connection_pool is None:
        create_connection_pool()
    return connection_pool.getconn()


def release_connection(conn):
    """Release connection back to pool"""
    if connection_pool and conn:
        connection_pool.putconn(conn)


def connect():
    """Get database connection (alias for get_connection)"""
    return get_connection()


def get_conn_cursor():
    """
    ✅ FIX: return (conn, cur)
    Dipakai oleh app_db_interactions.py supaya tidak error:
    'cannot unpack non-iterable connection object'
    """
    conn = get_connection()
    cur = conn.cursor()
    return conn, cur


def heartbeat():
    """Dummy heartbeat function for compatibility"""
    return True


# ========== AUTHENTICATION FUNCTIONS ==========

def verify_user(username: str, password: str):
    """Verify user credentials"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        hashed_pw = hashlib.sha256(password.encode()).hexdigest()

        cur.execute("""
            SELECT role FROM users
            WHERE username = %s AND password = %s AND is_banned = FALSE
        """, (username, hashed_pw))

        result = cur.fetchone()
        if result:
            return result[0]
        return None

    except Exception as e:
        print(f"❌ Verify user error: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def create_user(username: str, password: str, role: str = 'user'):
    """Create new user"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        hashed_pw = hashlib.sha256(password.encode()).hexdigest()

        cur.execute("""
            INSERT INTO users (username, password, role)
            VALUES (%s, %s, %s)
        """, (username, hashed_pw, role))

        conn.commit()
        return True

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Create user error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def user_exists(username: str):
    """Check if user exists"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT id FROM users WHERE username = %s", (username,))
        result = cur.fetchone()

        return result is not None

    except Exception as e:
        print(f"❌ User exists check error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def start_session(username: str):
    """Start user session"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT id FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        if not user:
            return None

        user_id = user[0]
        session_token = secrets.token_urlsafe(32)

        cur.execute("""
            INSERT INTO user_sessions (user_id, session_token, is_active)
            VALUES (%s, %s, TRUE)
            RETURNING id
        """, (user_id, session_token))

        conn.commit()
        return session_token

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Start session error: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def end_session(session_token: str):
    """End user session (logout)"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE user_sessions
            SET is_active = FALSE, ended_at = CURRENT_TIMESTAMP
            WHERE session_token = %s AND is_active = TRUE
        """, (session_token,))

        conn.commit()
        return True

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ End session error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def validate_session(session_token: str):
    """Validate if session is active"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT user_id FROM user_sessions
            WHERE session_token = %s AND is_active = TRUE
        """, (session_token,))

        result = cur.fetchone()
        if result:
            return result[0]
        return None

    except Exception as e:
        print(f"❌ Validate session error: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def get_user_by_username(username: str) -> Optional[Dict]:
    """Get user details by username"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, username, role, created_at, is_banned
            FROM users
            WHERE username = %s
        """, (username,))

        user = cur.fetchone()
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'role': user[2],
                'created_at': user[3],
                'is_banned': user[4]
            }
        return None

    except Exception as e:
        print(f"❌ Get user error: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def get_all_users():
    """Get all users (admin function) - returns list of dicts"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, username, role, created_at, is_banned
            FROM users
            ORDER BY created_at DESC
        """)

        users = []
        for row in cur.fetchall():
            users.append({
                'id': row[0],
                'username': row[1],
                'role': row[2],
                'created_at': row[3],
                'is_banned': row[4]
            })

        return users

    except Exception as e:
        print(f"❌ Get all users error: {e}")
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def get_all_users_with_ban_status() -> List[Tuple[int, str, str, bool]]:
    """
    ✅ FIX: Return list of tuples (id, username, role, is_banned)
    Used by admin_dashboard.py which expects tuples, not dicts!
    """
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, username, role, is_banned
            FROM users
            ORDER BY created_at DESC
        """)

        # Return as list of tuples directly from fetchall()
        return cur.fetchall()

    except Exception as e:
        print(f"❌ Get all users with ban status error: {e}")
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def ban_user(username: str, admin_username: str = None):
    """Ban a user (admin function)"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE users
            SET is_banned = TRUE
            WHERE username = %s
        """, (username,))

        conn.commit()
        return True

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Ban user error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def unban_user(username: str, admin_username: str = None):
    """Unban a user (admin function)"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE users
            SET is_banned = FALSE
            WHERE username = %s
        """, (username,))

        conn.commit()
        return True

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Unban user error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


# ========== NEWS/ARTICLE FUNCTIONS ==========

def get_news_detail(article_id: int):
    """Get article detail by ID"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, title, content, author, created_at
            FROM articles WHERE id = %s
        """, (article_id,))
        result = cur.fetchone()
        if result:
            return {
                'id': result[0],
                'title': result[1],
                'content': result[2],
                'author': result[3],
                'created_at': str(result[4])
            }
        return None
    except Exception as e:
        print(f"❌ Get news detail error: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def get_news_image(article_id: int):
    """Get article image (returns raw bytes or None)"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT image_data FROM article_images
            WHERE article_id = %s
        """, (article_id,))
        result = cur.fetchone()
        return result[0] if result else None
    except Exception as e:
        print(f"❌ Get news image error: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def create_news(title: str, content: str, author: str):
    """Create news article"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Get user id from username
        cur.execute("SELECT id FROM users WHERE username = %s", (author,))
        result = cur.fetchone()
        if not result:
            print(f"❌ User not found: {author}")
            return None
        author_id = result[0]
        
        # Insert article with author_id
        cur.execute("""
            INSERT INTO articles (title, content, author_id)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (title, content, author_id))
        article_id = cur.fetchone()[0]
        conn.commit()
        return article_id
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Create news error: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def create_news_with_image(title: str, content: str, author: str, image_data: bytes):
    """Create news with image"""
    article_id = create_news(title, content, author)
    if article_id:
        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO article_images (article_id, image_data)
                VALUES (%s, %s)
            """, (article_id, image_data))
            conn.commit()
            return article_id
        except Exception as e:
            if conn:
                conn.rollback()
            print(f"❌ Create news with image error: {e}")
            return None
        finally:
            if cur:
                cur.close()
            if conn:
                release_connection(conn)
    return None


def list_my_news_with_images(author: str, limit: int = 100):
    """List news by author with images"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Get user id from username
        cur.execute("SELECT id FROM users WHERE username = %s", (author,))
        result = cur.fetchone()
        if not result:
            return []
        author_id = result[0]
        
        # Get articles by author_id
        # Return: id, title, status (always 'published'), created_at, has_image
        cur.execute("""
            SELECT a.id, a.title, 'published' as status, a.created_at,
                   CASE WHEN ai.image_data IS NOT NULL THEN TRUE ELSE FALSE END as has_image
            FROM articles a
            LEFT JOIN article_images ai ON a.id = ai.article_id
            WHERE a.author_id = %s
            ORDER BY a.created_at DESC
            LIMIT %s
        """, (author_id, limit))
        return cur.fetchall()
    except Exception as e:
        print(f"❌ List my news error: {e}")
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def list_published_news():
    """List all published news"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, title, author, created_at
            FROM articles
            ORDER BY created_at DESC
        """)
        return cur.fetchall()
    except Exception as e:
        print(f"❌ List published news error: {e}")
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


# ========== COMMENT FUNCTIONS ==========

def add_comment(article_id: int, username: str, content: str, parent_id: int = None):
    """Add comment to article"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO comments (article_id, username, content, parent_id)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (article_id, username, content, parent_id))
        comment_id = cur.fetchone()[0]
        conn.commit()
        return comment_id
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Add comment error: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def get_article_comments(article_id: int):
    """Get all comments for article (flat list)"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, username, content, parent_id, created_at
            FROM comments
            WHERE article_id = %s
            ORDER BY created_at ASC
        """, (article_id,))
        comments = []
        for row in cur.fetchall():
            comments.append({
                'id': row[0],
                'username': row[1],
                'content': row[2],
                'parent_id': row[3],
                'created_at': str(row[4])
            })
        return comments
    except Exception as e:
        print(f"❌ Get article comments error: {e}")
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def get_comment_count(article_id: int):
    """Get comment count for article"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM comments WHERE article_id = %s", (article_id,))
        return cur.fetchone()[0]
    except Exception as e:
        print(f"❌ Get comment count error: {e}")
        return 0
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def delete_comment(comment_id: int):
    """Delete comment"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM comments WHERE id = %s", (comment_id,))
        conn.commit()
        return True
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Delete comment error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def edit_comment(comment_id: int, new_content: str):
    """Edit comment"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE comments SET content = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """, (new_content, comment_id))
        conn.commit()
        return True
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Edit comment error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


# ========== ADMIN FUNCTIONS ==========

def change_user_role(username: str, new_role: str, admin_username: str = None):
    """Change user role"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE users SET role = %s WHERE username = %s", (new_role, username))
        conn.commit()
        return True
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Change user role error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def delete_user(username: str, admin_username: str = None):
    """Delete user"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM users WHERE username = %s", (username,))
        conn.commit()
        return True
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Delete user error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def get_user_stats(username: str = None):
    """Get user stats - if username provided, get for that user, else get overall stats"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        if username:
            # Get stats for specific user
            cur.execute("""
                SELECT u.id, u.username, u.role, u.is_banned,
                       COUNT(DISTINCT a.id) as article_count,
                       COUNT(DISTINCT c.id) as comment_count,
                       COALESCE(SUM(a.views), 0) as total_views
                FROM users u
                LEFT JOIN articles a ON u.username = a.author
                LEFT JOIN comments c ON u.username = c.username
                WHERE u.username = %s
                GROUP BY u.id, u.username, u.role, u.is_banned
            """, (username,))
            result = cur.fetchone()
            if result:
                return {
                    'user_id': result[0],
                    'username': result[1],
                    'role': result[2],
                    'is_banned': result[3],
                    'article_count': result[4],
                    'comment_count': result[5],
                    'total_views': result[6],
                    'likes_received': 0,
                    'bookmarks_received': 0
                }
            return None
        else:
            # Get overall stats
            cur.execute("""
                SELECT
                    COUNT(*) as total_users,
                    COUNT(CASE WHEN role = 'admin' THEN 1 END) as admin_count,
                    COUNT(CASE WHEN role = 'penerbit' THEN 1 END) as penerbit_count,
                    COUNT(CASE WHEN role = 'user' THEN 1 END) as user_count,
                    COUNT(CASE WHEN is_banned = TRUE THEN 1 END) as banned_count
                FROM users
            """)
            result = cur.fetchone()
            return {
                'total': result[0],
                'admin': result[1],
                'penerbit': result[2],
                'user': result[3],
                'banned': result[4]
            }
    except Exception as e:
        print(f"❌ Get user stats error: {e}")
        return {} if not username else None
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def health_check():
    """Check database health"""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        return True
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            release_connection(conn)


def setup_database():
    """Setup database (placeholder for compatibility)"""
    pass


# ========== INITIALIZE CONNECTION POOL ==========
create_connection_pool()