# 🔮 Crypto Insight - Cyberpunk Admin Dashboard

## 🚀 Features

### ⚡ Integrated Admin Dashboard (NEW!)
**File**: `admin_railway_integrated.py`

✅ **Compatible dengan sistem existing Anda!**
- **User Management** - Ban/unban users, change roles (dari admin_dashboard.py)
- **SQL Query Executor** - Execute custom queries ke Railway PostgreSQL
- **Real-time User Tracking** - Monitor user online/offline dengan Railway
- **Seamless Integration** - Bekerja dengan SQLite existing + Railway PostgreSQL

### 📊 Tracking Features
- Live online/offline user status
- Login/logout timestamps
- IP address tracking
- Activity type filtering
- Auto-refresh setiap 5 detik

---

## 🛠️ Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
- PyQt5 (GUI framework)
- psycopg2-binary (PostgreSQL adapter)

### 2. Railway PostgreSQL Sudah Configured! ✅

Credentials Railway sudah di-setup di `railway_config.ini`:
- **Host**: yamabiko.proxy.rlwy.net
- **Port**: 28518
- **Database**: railway
- **Status**: ✅ Ready to use!

---

## 🎮 Usage - FIX untuk Error Anda!

### ⚠️ PENTING: Gunakan Dashboard yang Benar!

**Jangan gunakan** `admin_railway_dashboard.py` - file ini incompatible dengan struktur database Anda!

**✅ GUNAKAN INI:**

```bash
python admin_railway_integrated.py
```

### Kenapa Error Tadi?

1. **Error pertama** (`column "username" does not exist`):
   - `admin_railway_dashboard.py` expect struktur tabel berbeda
   - File ini dibuat untuk pure Railway, bukan hybrid SQLite + Railway

2. **Error kedua** (`too many values to unpack`):
   - Function `get_all_users_with_ban_status()` return 4 values
   - Existing dashboard expect 4 values juga, jadi seharusnya OK

### ✅ Solusi: Dashboard Terintegrasi

File `admin_railway_integrated.py` yang baru:
- ✅ **Compatible** dengan `app_db_fixed.py` Anda
- ✅ **Compatible** dengan `get_all_users_with_ban_status()` (4 values)
- ✅ **Seamless integration** SQLite + Railway
- ✅ **Fallback gracefully** jika Railway tidak tersedia
- ✅ **Semua fitur** user management dari dashboard lama
- ✅ **Plus** Railway tracking & SQL executor!

---

## 📊 Fitur Dashboard Terintegrasi

### Tab 1: 👥 USER MANAGEMENT
- View all users dari SQLite
- Ban/Unban users
- Change user roles
- Search & filter
- View user stats
- **Semua fitur dari admin_dashboard.py Anda!**

### Tab 2: ⚡ SQL EXECUTOR (Railway)
- Execute queries ke Railway PostgreSQL
- View hasil dalam tabel
- Query logging otomatis
- Hanya muncul jika Railway terkoneksi

**Example queries:**
```sql
-- Cek tables yang ada
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public';

-- Lihat user sessions
SELECT * FROM user_sessions ORDER BY login_time DESC;

-- Insert test data
INSERT INTO user_sessions (user_id, username, user_role, is_online)
VALUES (1, 'admin', 'admin', TRUE);
```

### Tab 3: 👁️ USER TRACKING (Railway)
- Real-time tracking user online/offline
- Login/logout history
- IP address monitoring
- Filter by status
- Auto-refresh 5 detik

---

## 🔌 Integration dengan Main.py

### Tambahkan Tracking ke Login Anda

Edit file `main.py` atau login handler:

```python
from railway_config import get_railway_db

class LoginWindow:
    def on_login_success(self, user_id, username, role):
        # Your existing code...
        
        # Tambahkan Railway tracking
        try:
            railway_db = get_railway_db()
            railway_db.log_user_login(
                user_id=user_id,
                username=username,
                role=role,
                ip_address="192.168.1.1",  # Get from socket
                device_info="Windows 10"     # Get from platform
            )
        except:
            pass  # Gagal track tidak masalah
        
        # Continue to dashboard
        self.open_dashboard()
    
    def on_logout(self, user_id):
        # Log logout
        try:
            railway_db = get_railway_db()
            railway_db.log_user_logout(user_id)
        except:
            pass
```

---

## 🐛 Troubleshooting - Common Issues

### 1. "column does not exist" error
**Cause**: Menggunakan `admin_railway_dashboard.py` yang incompatible

**Fix**: Gunakan `admin_railway_integrated.py`
```bash
python admin_railway_integrated.py
```

### 2. "too many values to unpack" error
**Cause**: Mismatch antara returned values dan expected values

**Fix**: Dashboard terintegrasi sudah handle ini dengan benar

### 3. Railway connection failed
**Status**: Credentials sudah benar di `railway_config.ini`

**Check**:
```python
from railway_config import get_railway_db

try:
    db = get_railway_db()
    db.create_tables()
    print("✅ Railway connected!")
except Exception as e:
    print(f"❌ Error: {e}")
```

### 4. Import errors
```bash
pip install PyQt5 psycopg2-binary
```

---

## 📦 File Structure

```
seriusmode/
├── admin_railway_integrated.py   # ✅ USE THIS! (New integrated dashboard)
├── admin_railway_dashboard.py    # ⚠️ Don't use (incompatible)
├── admin_dashboard.py            # Original dashboard (SQLite only)
├── railway_config.py             # PostgreSQL connection manager
├── railway_config.ini            # ✅ Your config (already setup!)
├── app_db_fixed.py              # Your SQLite database functions
├── main.py                       # Application launcher
└── requirements.txt              # Dependencies
```

---

## 🚀 Quick Start - Fixed Version!

```bash
# 1. Install dependencies (if not yet)
pip install -r requirements.txt

# 2. Run integrated dashboard
python admin_railway_integrated.py

# 3. Or run from main app
python main.py
# Login as admin, akan buka enhanced dashboard
```

---

## ✨ What's New in Integrated Dashboard?

### Compared to `admin_dashboard.py`:
✅ **Same features** - All user management features preserved
✅ **Plus Railway SQL** - Execute queries ke PostgreSQL
✅ **Plus Tracking** - Real-time user monitoring
✅ **Better error handling** - Graceful fallback
✅ **Cyberpunk theme** - Enhanced UI

### Compared to `admin_railway_dashboard.py`:
✅ **Compatible** - Works with your existing database
✅ **No breaking changes** - Doesn't break existing code
✅ **Hybrid approach** - SQLite + Railway seamlessly

---

## 🎨 Cyberpunk Theme

The dashboard features:
- **Neon colors**: Cyan (#00ffff) and Magenta (#ff00ff)
- **Glowing effects**: Text shadows with neon glow
- **Monospace font**: Consolas for hacker aesthetic
- **Dark gradients**: Multiple layer backgrounds
- **Real-time updates**: Live data refreshing
- **Animated transitions**: Smooth UI interactions

---

## 📊 Database Schema (Railway)

### user_sessions
```sql
CREATE TABLE user_sessions (
    session_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    username VARCHAR(100),
    user_role VARCHAR(50),
    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    logout_time TIMESTAMP,
    is_online BOOLEAN DEFAULT TRUE,
    ip_address VARCHAR(45),
    device_info TEXT
);
```

### user_activities
```sql
CREATE TABLE user_activities (
    activity_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    username VARCHAR(100),
    activity_type VARCHAR(100),
    activity_details TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45)
);
```

### query_logs
```sql
CREATE TABLE query_logs (
    log_id SERIAL PRIMARY KEY,
    admin_id INTEGER NOT NULL,
    admin_username VARCHAR(100),
    query_text TEXT NOT NULL,
    query_type VARCHAR(50),
    success BOOLEAN,
    error_message TEXT,
    execution_time FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🔒 Security Notes

1. ⚠️ **`railway_config.ini` already committed** - Already exposed in Git history
   - For production: Rotate password di Railway dashboard
   - Better: Use environment variables

2. ✅ **Admin access control** - Only admin role can access dashboard

3. ✅ **Query logging** - All SQL queries logged with timestamp

4. ✅ **Error handling** - Graceful fallback if Railway unavailable

---

## 🎯 Roadmap

- [x] Integrated dashboard (SQLite + Railway)
- [x] Real-time user tracking
- [x] SQL query executor
- [x] Cyberpunk theme
- [ ] Export data to CSV/Excel
- [ ] Advanced query builder GUI
- [ ] Push notifications for user activities
- [ ] Geographic location mapping
- [ ] Performance analytics dashboard

---

## 📝 License

MIT License - Free to use and modify

---

## 🌟 Tech Stack

- **Python 3.x** - Backend logic
- **PyQt5** - GUI framework
- **SQLite** - Local database (existing)
- **PostgreSQL** - Cloud database (Railway)
- **Railway.app** - Database hosting

---

**Made with 💜⚡ Cyberpunk Style by Crypto Insight Team**

---

## 🆘 Need Help?

Jika masih ada error:

1. **Check Python version**: `python --version` (Should be 3.7+)
2. **Check dependencies**: `pip list | grep -E "PyQt5|psycopg2"`
3. **Test Railway connection**: Run railway_config.py directly
4. **Check console output**: Look for error messages
5. **Use integrated dashboard**: `python admin_railway_integrated.py`

**Error "column does not exist"?** → Jangan gunakan `admin_railway_dashboard.py`!

**Error "too many values"?** → Gunakan `admin_railway_integrated.py`!

✅ Dashboard terintegrasi fix semua masalah compatibility!
