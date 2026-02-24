import PageHeader from '@/components/common/PageHeader';
import StatsCard from '@/components/common/StatsCard';
import { School, BookMarked, ClipboardCheck, Clock, Loader2, AlertCircle } from 'lucide-react';
import { useState, useEffect } from 'react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';
import { useAuth } from '@/contexts/AuthContext';

export default function TeacherDashboard() {
  const { user } = useAuth();
  const [data, setData] = useState({
    timetable: [],
    classes: [],
    assignments: [] // Mapped to teacher assignments for this scope
  });
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setIsLoading(true);
        const [timetableRes, classesRes, assignRes] = await Promise.all([
          apiClient.get(API_ENDPOINTS.TIME_TABLES.TIMETABLES).catch(() => null),
          apiClient.get(API_ENDPOINTS.ACADEMICS.CLASSES).catch(() => null),
          apiClient.get(API_ENDPOINTS.ASSIGNMENTS.LIST).catch(() => null)
        ]);

        const getArr = (res: any) => res?.data?.data?.results || res?.data?.data || [];

        setData({
          timetable: getArr(timetableRes),
          classes: getArr(classesRes),
          assignments: getArr(assignRes),
        });
        setError(null);
      } catch (err) {
        console.error("Dashboard fetch error:", err);
        setError("Could not load dashboard data.");
      } finally {
        setIsLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  if (isLoading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex h-[60vh] flex-col items-center justify-center text-center">
        <AlertCircle className="w-12 h-12 text-destructive opacity-80 mb-4" />
        <h3 className="text-xl font-semibold">{error}</h3>
        <p className="text-muted-foreground mt-2">Try refreshing the page.</p>
      </div>
    );
  }

  const todayStr = new Date().toLocaleDateString('en-US', { weekday: 'long' });
  const todaySlots = data.timetable.filter((s: any) => s.day_of_week === todayStr)
    .sort((a: any, b: any) => a.time_slot?.start_time?.localeCompare(b.time_slot?.start_time));

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader title="Teacher Dashboard" description={`Welcome back, ${user?.name || user?.first_name || 'Prof'}!`} />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard title="My Classes" value={data.classes.length.toString()} icon={School} />
        <StatsCard title="Assignments" value={data.assignments.length.toString()} icon={BookMarked} />
        <StatsCard title="Marked Today" value="0/0" subtitle="attendance" icon={ClipboardCheck} />
        <StatsCard title="Next Class" value={todaySlots[0]?.time_slot?.start_time?.substring(0, 5) || "--:--"} subtitle={todaySlots[0]?.class_model?.name || "Free"} icon={Clock} />
      </div>

      <div className="bg-card border border-border rounded-xl p-5">
        <h3 className="text-sm font-semibold text-foreground mb-4">Today's Schedule ({todayStr})</h3>
        <div className="space-y-2">
          {todaySlots.length > 0 ? todaySlots.map((slot: any) => (
            <div key={slot.id} className="flex items-center gap-4 py-3 px-4 rounded-lg border border-border hover:bg-accent/50 transition-colors">
              <div className="text-center shrink-0 w-20">
                <p className="text-xs text-muted-foreground">{slot.time_slot?.start_time?.substring(0, 5)}</p>
                <p className="text-xs text-muted-foreground">{slot.time_slot?.end_time?.substring(0, 5)}</p>
              </div>
              <div className="h-8 w-1 rounded-full bg-primary shrink-0" />
              <div>
                <p className="text-sm font-medium text-foreground">{slot.subject?.name}</p>
                <p className="text-xs text-muted-foreground">Class: {slot.class_model?.name}</p>
              </div>
            </div>
          )) : (
             <div className="py-8 text-center text-sm text-muted-foreground">
               No classes scheduled for today.
             </div>
          )}
        </div>
      </div>
    </div>
  );
}
