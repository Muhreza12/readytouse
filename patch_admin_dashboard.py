# patch_admin_dashboard.py - Quick Fix untuk admin_dashboard_ultra
"""
Monkey Patch untuk fix closeEvent di ModernAdminDashboard
"""

try:
    from admin_dashboard_ultra import ModernAdminDashboard
    
    # Save original closeEvent (jika ada)
    _original_close = getattr(ModernAdminDashboard, 'closeEvent', None)
    
    def patched_close_event(self, event):
        """Handle window close event - PATCHED"""
        # Stop timers
        if hasattr(self, 'monitor_timer'):
            try:
                self.monitor_timer.stop()
            except:
                pass
        
        # Close monitoring database
        if hasattr(self, 'monitor_conn'):
            try:
                self.monitor_conn.close()
            except:
                pass
        
        # Add log
        try:
            self.add_log(f"👋 Admin {self.username} logged out")
            self.log_admin_activity("ADMIN_LOGOUT", f"Admin {self.username} logged out")
        except:
            pass
        
        # Call original if exists, otherwise accept
        if _original_close and callable(_original_close):
            try:
                _original_close(self, event)
            except:
                event.accept()
        else:
            event.accept()
    
    # Apply patch
    ModernAdminDashboard.closeEvent = patched_close_event
    
    print("✅ ModernAdminDashboard.closeEvent patched successfully!")
    
except ImportError as e:
    print(f"⚠️ Could not patch ModernAdminDashboard: {e}")
except Exception as e:
    print(f"❌ Error patching ModernAdminDashboard: {e}")
