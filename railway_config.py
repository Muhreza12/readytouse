"""
Railway PostgreSQL Configuration Module
Handles connection to Railway PostgreSQL database
"""
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
import configparser
import os
from datetime import datetime

class RailwayDBManager:
    """Manager untuk koneksi Railway PostgreSQL"""
    
    def __init__(self, config_file='railway_config.ini'):
        self.config_file = config_file
        self.connection_pool = None
        self._load_config()
        self._init_connection_pool()
    
    def _load_config(self):
        """Load konfigurasi dari file atau environment variables"""
        config = configparser.ConfigParser()
        
        # Coba load dari file
        if os.path.exists(self.config_file):
            config.read(self.config_file)
            self.db_config = {
                'host': config.get('railway', 'host'),
                'port': config.getint('railway', 'port'),
                'database': config.get('railway', 'database'),
                'user': config.get('railway', 'user'),
                'password': config.get('railway', 'password')
            }
        else:
            # Load dari environment variables (untuk deployment)
            self.db_config = {
                'host': os.getenv('RAILWAY_HOST', 'localhost'),
                'port': int(os.getenv('RAILWAY_PORT', '5432')),
                'database': os.getenv('RAILWAY_DATABASE', 'railway'),
                'user': os.getenv('RAILWAY_USER', 'postgres'),
                'password': os.getenv('RAILWAY_PASSWORD', '')
            }
    
    def _init_connection_pool(self):
        """Initialize connection pool"""
        try:
            self.connection_pool = psycopg2.pool.SimpleConnectionPool(
                1, 20,
                host=self.db_config['host'],
                port=self.db_config['port'],
                database=self.db_config['database'],
                user=self.db_config['user'],
                password=self.db_config['password']
            )
            print("✓ Railway PostgreSQL connection pool initialized")
        except Exception as e:
            print(f"✗ Failed to initialize connection pool: {e}")
            self.connection_pool = None
    
    def get_connection(self):
        """Get connection from pool"""
        if self.connection_pool:
            return self.connection_pool.getconn()
        return None
    
    def return_connection(self, conn):
        """Return connection to pool"""
        if self.connection_pool and conn:
            self.connection_pool.putconn(conn)
    
    def execute_query(self, query, params=None, fetch=True):
        """Execute SQL query"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            if not conn:
                return {'success': False, 'error': 'No database connection'}
            
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(query, params)
            
            if fetch:
                result = cursor.fetchall()
                return {'success': True, 'data': result, 'rowcount': len(result)}
            else:
                conn.commit()
                return {'success': True, 'rowcount': cursor.rowcount}
                
        except Exception as e:
            if conn:
                conn.rollback()
            return {'success': False, 'error': str(e)}
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.return_connection(conn)
    
    def create_tables(self):
        """Create tables for user tracking"""
        queries = [
            """
            CREATE TABLE IF NOT EXISTS user_sessions (
                session_id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                username VARCHAR(100),
                user_role VARCHAR(50),
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                logout_time TIMESTAMP,
                is_online BOOLEAN DEFAULT TRUE,
                ip_address VARCHAR(45),
                device_info TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS user_activities (
                activity_id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                username VARCHAR(100),
                activity_type VARCHAR(100),
                activity_details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address VARCHAR(45)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS query_logs (
                log_id SERIAL PRIMARY KEY,
                admin_id INTEGER NOT NULL,
                admin_username VARCHAR(100),
                query_text TEXT NOT NULL,
                query_type VARCHAR(50),
                success BOOLEAN,
                error_message TEXT,
                execution_time FLOAT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id 
            ON user_sessions(user_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_user_sessions_is_online 
            ON user_sessions(is_online)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_user_activities_user_id 
            ON user_activities(user_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_user_activities_timestamp 
            ON user_activities(timestamp)
            """
        ]
        
        for query in queries:
            result = self.execute_query(query, fetch=False)
            if not result['success']:
                print(f"Error creating table: {result['error']}")
        
        print("✓ Tables created successfully")
    
    def log_user_login(self, user_id, username, role, ip_address='', device_info=''):
        """Log user login"""
        query = """
        INSERT INTO user_sessions 
        (user_id, username, user_role, ip_address, device_info, is_online)
        VALUES (%s, %s, %s, %s, %s, TRUE)
        RETURNING session_id
        """
        result = self.execute_query(query, (user_id, username, role, ip_address, device_info))
        return result
    
    def log_user_logout(self, user_id):
        """Log user logout"""
        query = """
        UPDATE user_sessions 
        SET logout_time = CURRENT_TIMESTAMP, is_online = FALSE
        WHERE user_id = %s AND is_online = TRUE
        """
        return self.execute_query(query, (user_id,), fetch=False)
    
    def log_activity(self, user_id, username, activity_type, details, ip_address=''):
        """Log user activity"""
        query = """
        INSERT INTO user_activities 
        (user_id, username, activity_type, activity_details, ip_address)
        VALUES (%s, %s, %s, %s, %s)
        """
        return self.execute_query(query, (user_id, username, activity_type, details, ip_address), fetch=False)
    
    def get_online_users(self):
        """Get currently online users"""
        query = """
        SELECT user_id, username, user_role, login_time, ip_address
        FROM user_sessions
        WHERE is_online = TRUE
        ORDER BY login_time DESC
        """
        return self.execute_query(query)
    
    def get_user_session_history(self, user_id=None, limit=100):
        """Get user session history"""
        if user_id:
            query = """
            SELECT * FROM user_sessions
            WHERE user_id = %s
            ORDER BY login_time DESC
            LIMIT %s
            """
            params = (user_id, limit)
        else:
            query = """
            SELECT * FROM user_sessions
            ORDER BY login_time DESC
            LIMIT %s
            """
            params = (limit,)
        
        return self.execute_query(query, params)
    
    def get_user_activities(self, user_id=None, activity_type=None, limit=100):
        """Get user activities"""
        conditions = []
        params = []
        
        if user_id:
            conditions.append("user_id = %s")
            params.append(user_id)
        
        if activity_type:
            conditions.append("activity_type = %s")
            params.append(activity_type)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        params.append(limit)
        
        query = f"""
        SELECT * FROM user_activities
        WHERE {where_clause}
        ORDER BY timestamp DESC
        LIMIT %s
        """
        
        return self.execute_query(query, tuple(params))
    
    def log_query_execution(self, admin_id, admin_username, query_text, 
                           query_type, success, error_msg, exec_time):
        """Log admin query execution"""
        query = """
        INSERT INTO query_logs
        (admin_id, admin_username, query_text, query_type, success, error_message, execution_time)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (admin_id, admin_username, query_text, query_type, success, error_msg, exec_time)
        return self.execute_query(query, params, fetch=False)
    
    def get_query_logs(self, admin_id=None, limit=50):
        """Get query execution logs"""
        if admin_id:
            query = """
            SELECT * FROM query_logs
            WHERE admin_id = %s
            ORDER BY timestamp DESC
            LIMIT %s
            """
            params = (admin_id, limit)
        else:
            query = """
            SELECT * FROM query_logs
            ORDER BY timestamp DESC
            LIMIT %s
            """
            params = (limit,)
        
        return self.execute_query(query, params)
    
    def close(self):
        """Close all connections"""
        if self.connection_pool:
            self.connection_pool.closeall()
            print("✓ Connection pool closed")


# Singleton instance
_railway_db = None

def get_railway_db():
    """Get singleton Railway DB instance"""
    global _railway_db
    if _railway_db is None:
        _railway_db = RailwayDBManager()
    return _railway_db
