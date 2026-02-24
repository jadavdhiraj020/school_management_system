import PageHeader from '@/components/common/PageHeader';
import StatsCard from '@/components/common/StatsCard';
import { ClipboardCheck, Award, Clock, BookMarked, Loader2, AlertCircle } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import { useState, useEffect } from 'react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';
import { useAuth } from '@/contexts/AuthContext';

export default function StudentDashboard() {
  const { user } = useAuth();
  const [data, setData] = useState({
    timetable: [],
    exams: [],
    attendance: []
  });
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setIsLoading(true);
        // Fire parallel requests to populate dashboard components
        const [timetableRes, examsRes, attendanceRes] = await Promise.all([
          apiClient.get(API_ENDPOINTS.TIME_TABLES.TIMETABLES).catch(() => null),
          apiClient.get(API_ENDPOINTS.EXAMS.RESULTS).catch(() => null),
          apiClient.get(API_ENDPOINTS.ATTENDANCE).catch(() => null)
        ]);

        const getArr = (res: any) => res?.data?.data?.results || res?.data?.data || [];

        setData({
          timetable: getArr(timetableRes),
          exams: getArr(examsRes),
          attendance: getArr(attendanceRes),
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

  // Parse attendance safely avoiding div by zero
  const totalDays = data.attendance.length;
  const presentDays = data.attendance.filter((a: any) => ['PRESENT', 'LATE'].includes(a.status?.toUpperCase())).length;
  const attendanceRate = totalDays ? Math.round((presentDays / totalDays) * 100) : 100;

  // Render chart conditionally
  const chartData = data.exams.map((e: any) => ({
    subject: e.exam?.subject?.name || e.exam?.name || "Exam",
    obtainedMarks: typeof e.marks_obtained === 'number' ? e.marks_obtained : parseFloat(e.marks_obtained) || 0,
  })).slice(0, 5); // Limit to recent 5

  const todayStr = new Date().toLocaleDateString('en-US', { weekday: 'long' });
  const todaySlots = data.timetable.filter((s: any) => s.day_of_week === todayStr)
    .sort((a: any, b: any) => a.time_slot?.start_time?.localeCompare(b.time_slot?.start_time));

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader title="My Dashboard" description={`Welcome back, ${user?.name || user?.first_name || 'Student'}!`} />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard title="Attendance" value={`${attendanceRate}%`} icon={ClipboardCheck} trend={{ value: `${presentDays}/${totalDays} days`, positive: attendanceRate > 75 }} />
        <StatsCard title="Recent Grade" value={data.exams[0]?.grade || "N/A"} icon={Award} />
        <StatsCard title="Next Class" value={todaySlots[0]?.time_slot?.start_time?.substring(0, 5) || "--:--"} subtitle={todaySlots[0]?.subject?.name || "Free"} icon={Clock} />
        <StatsCard title="Pending Tasks" value="0" subtitle="assignments due" icon={BookMarked} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Exam Performance */}
        <div className="bg-card border border-border rounded-xl p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Exam Performance</h3>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis dataKey="subject" className="text-xs fill-muted-foreground" angle={-20} textAnchor="end" height={50} />
                <YAxis className="text-xs fill-muted-foreground" />
                <Tooltip contentStyle={{ borderRadius: '8px', border: '1px solid hsl(220 13% 91%)', fontSize: '12px' }} />
                <Bar dataKey="obtainedMarks" fill="hsl(234 89% 60%)" radius={[6, 6, 0, 0]} name="Marks" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
             <div className="flex h-48 items-center justify-center text-sm text-muted-foreground">
               No recent exam results found.
             </div>
          )}
        </div>

        {/* Today's Schedule */}
        <div className="bg-card border border-border rounded-xl p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Today's Schedule ({todayStr})</h3>
          <div className="space-y-2">
            {todaySlots.length > 0 ? todaySlots.map((slot: any) => (
              <div key={slot.id} className="flex items-center gap-4 py-2.5 px-3 rounded-lg border border-border">
                <span className="text-xs font-mono text-muted-foreground w-28 shrink-0">
                  {slot.time_slot?.start_time.substring(0, 5)} - {slot.time_slot?.end_time.substring(0, 5)}
                </span>
                <div>
                  <p className="text-sm font-medium text-foreground">{slot.subject?.name || "Subject"}</p>
                  <p className="text-xs text-muted-foreground">{slot.teacher?.user?.first_name} {slot.teacher?.user?.last_name || slot.teacher?.employee_id}</p>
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
    </div>
  );
}
