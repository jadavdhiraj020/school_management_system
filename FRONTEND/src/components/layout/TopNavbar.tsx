import { useAuth } from '@/contexts/AuthContext';
import { roleLabelMap } from '@/data/menuConfig';
import { UserRole } from '@/types';
import { Bell, Search, Sun, Moon, LogOut, ChevronDown } from 'lucide-react';
import { useState, useRef, useEffect } from 'react';

export default function TopNavbar() {
  const { user, logout, switchRole, isDarkMode, toggleDarkMode } = useAuth();
  const [profileOpen, setProfileOpen] = useState(false);
  const [roleOpen, setRoleOpen] = useState(false);
  const profileRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (profileRef.current && !profileRef.current.contains(e.target as Node)) {
        setProfileOpen(false);
        setRoleOpen(false);
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  if (!user) return null;

  const roles: UserRole[] = ['super_admin', 'school_admin', 'teacher', 'student', 'parent', 'accountant', 'librarian'];

  return (
    <header className="h-16 border-b border-border bg-card flex items-center justify-between px-6 sticky top-0 z-20">
      {/* Search */}
      <div className="flex items-center gap-3 flex-1 max-w-md">
        <div className="relative w-full">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search students, teachers, classes..."
            className="w-full h-10 pl-10 pr-4 rounded-lg bg-secondary border-0 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/30"
          />
        </div>
      </div>

      {/* Right side */}
      <div className="flex items-center gap-2">
        {/* Dark mode */}
        <button
          onClick={toggleDarkMode}
          className="w-9 h-9 rounded-lg flex items-center justify-center text-muted-foreground hover:bg-secondary transition-colors"
        >
          {isDarkMode ? <Sun className="w-[18px] h-[18px]" /> : <Moon className="w-[18px] h-[18px]" />}
        </button>

        {/* Notifications */}
        <button className="w-9 h-9 rounded-lg flex items-center justify-center text-muted-foreground hover:bg-secondary transition-colors relative">
          <Bell className="w-[18px] h-[18px]" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-destructive rounded-full" />
        </button>

        {/* Profile */}
        <div className="relative" ref={profileRef}>
          <button
            onClick={() => { setProfileOpen(!profileOpen); setRoleOpen(false); }}
            className="flex items-center gap-2 pl-3 pr-2 py-1.5 rounded-lg hover:bg-secondary transition-colors"
          >
            <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-primary-foreground text-sm font-semibold">
              {user?.name?.charAt(0) || 'U'}
            </div>
            <div className="text-left hidden sm:block">
              <p className="text-sm font-medium text-foreground leading-tight">{user?.name || 'User'}</p>
              <p className="text-[11px] text-muted-foreground leading-tight">{roleLabelMap[user?.role] || ''}</p>
            </div>
            <ChevronDown className="w-3.5 h-3.5 text-muted-foreground" />
          </button>

          {profileOpen && (
            <div className="absolute right-0 top-full mt-2 w-56 rounded-xl bg-card border border-border shadow-lg py-1 animate-scale-in">
              <div className="px-4 py-3 border-b border-border">
                <p className="text-sm font-semibold text-foreground">{user?.name || 'User'}</p>
                <p className="text-xs text-muted-foreground">{user?.email || ''}</p>
              </div>

              <button
                onClick={() => setRoleOpen(!roleOpen)}
                className="w-full px-4 py-2.5 text-left text-sm text-foreground hover:bg-secondary flex items-center justify-between"
              >
                Switch Role
                <ChevronDown className="w-3.5 h-3.5 text-muted-foreground" />
              </button>

              {roleOpen && (
                <div className="border-t border-b border-border py-1">
                  {roles.map(r => (
                    <button
                      key={r}
                      onClick={() => { switchRole(r); setProfileOpen(false); setRoleOpen(false); }}
                      className={`w-full px-6 py-2 text-left text-sm hover:bg-secondary ${user?.role === r ? 'text-primary font-medium' : 'text-foreground'}`}
                    >
                      {roleLabelMap[r] || r}
                    </button>
                  ))}
                </div>
              )}

              <button
                onClick={logout}
                className="w-full px-4 py-2.5 text-left text-sm text-destructive hover:bg-secondary flex items-center gap-2"
              >
                <LogOut className="w-4 h-4" />
                Sign Out
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
