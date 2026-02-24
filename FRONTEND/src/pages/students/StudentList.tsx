import PageHeader from '@/components/common/PageHeader';
import { useState, useEffect } from 'react';
import { Search, Plus, Filter, Loader2, UserX } from 'lucide-react';
import { cn } from '@/lib/utils';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';

export default function StudentList() {
  const [students, setStudents] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [search, setSearch] = useState('');
  const [classFilter, setClassFilter] = useState('all');

  // Load students from Django API
  useEffect(() => {
    const fetchStudents = async () => {
      try {
        setIsLoading(true);
        // We use the centralized client which injects the JWT automatically
        const response = await apiClient.get(API_ENDPOINTS.PEOPLE.STUDENTS);
        // The DRF CustomResponseRenderer wraps everything in { success, message, data }
        setStudents(response.data.data.results || response.data.data);
        setError(null);
      } catch (err: any) {
        console.error("Failed to load students", err);
        setError("Could not load students. Ensure you have the right permissions.");
      } finally {
        setIsLoading(false);
      }
    };
    fetchStudents();
  }, []);

  // Filter against active API state
  const filtered = students.filter(s => {
    // Handling possible null names/classes gracefully since API payloads differ slightly from mockData
    const studentName = s.full_name || s.user?.first_name || "Unknown";
    const rollNumber = s.admission_number || "";
    const className = s.class_ref?.name || "Unassigned";

    const matchesSearch = studentName.toLowerCase().includes(search.toLowerCase()) || String(rollNumber).includes(search);
    const matchesClass = classFilter === 'all' || className === classFilter;
    return matchesSearch && matchesClass;
  });

  const classes = [...new Set(students.map(s => s.class_ref?.name || "Unassigned"))];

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
        title="Students"
        description={`${students.length} students enrolled`}
        action={
          <button className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity">
            <Plus className="w-4 h-4" />
            Add Student
          </button>
        }
      />

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search by name or admission number..."
            className="w-full h-10 pl-10 pr-4 rounded-lg bg-card border border-border text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/30"
          />
        </div>
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-muted-foreground" />
          <select
            value={classFilter}
            onChange={e => setClassFilter(e.target.value)}
            className="h-10 px-3 rounded-lg bg-card border border-border text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-primary/30"
          >
            <option value="all">All Classes</option>
            {classes?.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="bg-card border border-border rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-secondary/50">
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Admission #</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Name</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium hidden md:table-cell">Class</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium hidden lg:table-cell">Gender</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Phone</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium hidden sm:table-cell">Enrolled</th>
              </tr>
            </thead>
            <tbody>
              {filtered?.map(student => {
                const name = student.full_name || student.user?.first_name || student.user?.username || "Unknown";
                const admissionNum = student.admission_number || "N/A";
                const className = student.class_ref?.name || "Unassigned";
                const section = student.section?.name ? `-${student.section.name}` : "";

                return (
                  <tr key={student.id} className="border-b border-border hover:bg-accent/30 transition-colors cursor-pointer">
                    <td className="py-3 px-4 font-mono text-muted-foreground">{admissionNum}</td>
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-primary/10 text-primary flex items-center justify-center text-xs font-bold shrink-0">
                          {name?.charAt(0) || 'S'}
                        </div>
                        <div>
                          <p className="font-medium text-foreground">{name}</p>
                          {student.user?.email && <p className="text-xs text-muted-foreground">{student.user.email}</p>}
                        </div>
                      </div>
                    </td>
                    <td className="py-3 px-4 text-muted-foreground hidden md:table-cell">{className}{section}</td>
                    <td className="py-3 px-4 text-muted-foreground hidden lg:table-cell">{student.gender || "—"}</td>
                    <td className="py-3 px-4">
                      <span className="text-muted-foreground">{student.phone || student.user?.phone || '—'}</span>
                    </td>
                    <td className="py-3 px-4 hidden sm:table-cell">
                      {new Date(student.enrollment_date).toLocaleDateString()}
                    </td>
                  </tr>
                );
              })}
              {filtered.length === 0 && (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-muted-foreground">
                    No students found matching your criteria.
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
