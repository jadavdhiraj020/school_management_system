import PageHeader from '@/components/common/PageHeader';
import { cn } from '@/lib/utils';
import { useState, useEffect } from 'react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';
import { Loader2, AlertCircle } from 'lucide-react';

const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];

export default function TimetablePage() {
  const [timetable, setTimetable] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchTimetable = async () => {
      try {
        setIsLoading(true);
        const res = await apiClient.get(API_ENDPOINTS.TIME_TABLES.TIMETABLES);
        setTimetable(res.data.data.results || res.data.data);
        setError(null);
      } catch (err) {
        console.error("Failed to load timetable", err);
        setError("Could not load your class schedule.");
      } finally {
        setIsLoading(false);
      }
    };
    fetchTimetable();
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

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader title="Timetable" description="Weekly class schedule" />

      <div className="bg-card border border-border rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-secondary/50">
                <th className="text-left py-3 px-4 text-muted-foreground font-medium w-32 border-r border-border">Day</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Classes Scheduled</th>
              </tr>
            </thead>
            <tbody>
              {days.map(day => {
                // DRF returns day_of_week based on the Django model. Ensure it matches.
                const slots = timetable.filter(s => s.day_of_week === day || s.day_of_week === day.toUpperCase())
                  .sort((a, b) => {
                     const aTime = a.time_slot?.start_time || "00:00";
                     const bTime = b.time_slot?.start_time || "00:00";
                     return aTime.localeCompare(bTime);
                  });

                return (
                  <tr key={day} className="border-b border-border">
                    <td className="py-4 px-4 font-medium text-foreground align-top border-r border-border">{day}</td>
                    <td className="py-2 px-4">
                      {slots.length > 0 ? (
                        <div className="flex flex-wrap gap-2">
                          {slots.map(slot => (
                            <div key={slot.id} className="bg-accent rounded-lg p-3 min-w-[140px] flex-1 max-w-sm border border-border">
                              <p className="text-sm font-semibold text-accent-foreground">{slot.subject?.name || slot.subject || "Subject"}</p>
                              <div className="flex justify-between items-center mt-1">
                                <p className="text-[11px] font-mono text-muted-foreground bg-background/50 px-1.5 py-0.5 rounded">
                                  {slot.time_slot?.start_time?.substring(0, 5)} - {slot.time_slot?.end_time?.substring(0, 5)}
                                </p>
                                <p className="text-[11px] text-muted-foreground font-medium truncate ml-2">
                                  {slot.class_model?.name || slot.teacher?.user?.first_name || "Staff"}
                                </p>
                              </div>
                            </div>
                          ))}
                        </div>
                      ) : (
                        <div className="py-4 text-muted-foreground text-sm italic">
                          No classes scheduled.
                        </div>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
