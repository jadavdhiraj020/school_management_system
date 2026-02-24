import PageHeader from '@/components/common/PageHeader';
import { Plus, Search, Loader2, UserX } from 'lucide-react';
import { cn } from '@/lib/utils';
import { useState, useEffect } from 'react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';

export default function TeacherList() {
  const [teachers, setTeachers] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState('');

  useEffect(() => {
    const fetchTeachers = async () => {
      try {
        setIsLoading(true);
        const response = await apiClient.get(API_ENDPOINTS.PEOPLE.TEACHERS);
        setTeachers(response.data.data.results || response.data.data);
        setError(null);
      } catch (err: any) {
        console.error("Failed to load teachers", err);
        setError("Could not load teachers. Ensure you have the right permissions.");
      } finally {
        setIsLoading(false);
      }
    };
    fetchTeachers();
  }, []);

  const filtered = teachers.filter(t => {
    const name = t.user?.first_name || t.employee_id || "";
    return name.toLowerCase().includes(search.toLowerCase());
  });

  if (isLoading) {
    return (
      <div className="flex h-[50vh] items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex h-[50vh] flex-col items-center justify-center text-center">
        <UserX className="w-12 h-12 text-destructive opacity-80 mb-4" />
        <h3 className="text-xl font-semibold">{error}</h3>
        <p className="text-muted-foreground mt-2">Try refreshing the page or contact the administrator.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader
        title="Teachers"
        description={`${teachers.length} teachers registered`}
        action={
          <button className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity">
            <Plus className="w-4 h-4" />
            Add Teacher
          </button>
        }
      />

      <div className="relative max-w-sm">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Search teachers by name or ID..."
          className="w-full h-10 pl-10 pr-4 rounded-lg bg-card border border-border text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/30"
        />
      </div>

      <div className="bg-card border border-border rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-secondary/50">
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Name</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Department</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium hidden md:table-cell">Qualification</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium hidden sm:table-cell">Phone</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Status</th>
              </tr>
            </thead>
            <tbody>
              {filtered?.map(teacher => {
                const name = teacher.user?.first_name ? `${teacher.user.first_name} ${teacher.user.last_name}` : teacher.employee_id;
                const isActive = teacher.user?.is_active ?? true;

                return (
                  <tr key={teacher.id} className="border-b border-border hover:bg-accent/30 transition-colors cursor-pointer">
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-primary/10 text-primary flex items-center justify-center text-xs font-bold shrink-0">
                          {name?.charAt(0) || 'U'}
                        </div>
                        <div>
                          <p className="font-medium text-foreground">{name}</p>
                          {teacher.user?.email && <p className="text-xs text-muted-foreground">{teacher.user.email}</p>}
                        </div>
                      </div>
                    </td>
                    <td className="py-3 px-4 text-foreground">{teacher.department || "—"}</td>
                    <td className="py-3 px-4 text-muted-foreground hidden md:table-cell">{teacher.qualification || "—"}</td>
                    <td className="py-3 px-4 text-muted-foreground hidden sm:table-cell">{teacher.phone || teacher.user?.phone || "—"}</td>
                    <td className="py-3 px-4">
                      <span className={cn(
                        'inline-flex px-2 py-0.5 rounded-full text-xs font-medium',
                        isActive ? 'bg-success/10 text-success' : 'bg-muted text-muted-foreground'
                      )}>
                        {isActive ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                  </tr>
                );
              })}
              {filtered.length === 0 && (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-muted-foreground">
                    No teachers found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
