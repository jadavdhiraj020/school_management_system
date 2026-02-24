import PageHeader from '@/components/common/PageHeader';
import { cn } from '@/lib/utils';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import { useState, useEffect } from 'react';
import { Loader2, AlertCircle } from 'lucide-react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';

export default function ExamsPage() {
  const [results, setResults] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchExams = async () => {
      try {
        setIsLoading(true);
        const res = await apiClient.get(API_ENDPOINTS.EXAMS.RESULTS);
        setResults(res.data.data.results || res.data.data);
        setError(null);
      } catch (err) {
        console.error("Failed to load exam results", err);
        setError("Could not load your exam results.");
      } finally {
        setIsLoading(false);
      }
    };
    fetchExams();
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

  // Calculate aggregates safely
  const total = results.reduce((s, r) => s + (parseFloat(r.marks_obtained) || 0), 0);
  const maxTotal = results.reduce((s, r) => s + (parseFloat(r.exam?.total_marks) || 100), 0);
  const percentage = maxTotal > 0 ? ((total / maxTotal) * 100).toFixed(1) : "0.0";

  // Chart Mapping
  const chartData = results.map(r => ({
    subject: r.exam?.subject?.name || r.exam?.name || "Unknown",
    obtainedMarks: typeof r.marks_obtained === 'number' ? r.marks_obtained : parseFloat(r.marks_obtained) || 0,
    totalMarks: typeof r.exam?.total_marks === 'number' ? r.exam.total_marks : parseFloat(r.exam?.total_marks) || 100,
  }));

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader title="Examinations" description="Exam results and grade management" />

      {/* Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-card border border-border rounded-xl p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Subject-wise Performance</h3>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis dataKey="subject" className="text-xs fill-muted-foreground" />
                <YAxis domain={[0, 100]} className="text-xs fill-muted-foreground" />
                <Tooltip contentStyle={{ borderRadius: '8px', border: '1px solid hsl(220 13% 91%)', fontSize: '12px' }} />
                <Bar dataKey="obtainedMarks" fill="hsl(234 89% 60%)" radius={[6, 6, 0, 0]} name="Obtained" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex h-[280px] items-center justify-center text-muted-foreground border border-dashed rounded-lg border-border">
               No exam results found to chart.
            </div>
          )}
        </div>

        <div className="bg-card border border-border rounded-xl p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Report Card</h3>
          <div className="text-center mb-4">
            <p className="text-4xl font-extrabold text-primary">{percentage}%</p>
            <p className="text-sm text-muted-foreground mt-1">Overall Percentage</p>
          </div>
          <div className="space-y-2">
            {results.map(r => {
               const subjectName = r.exam?.subject?.name || r.exam?.name || "Unknown";
               const obtained = parseFloat(r.marks_obtained) || 0;
               const max = parseFloat(r.exam?.total_marks) || 100;
               const grade = r.grade || 'N/A';
               const isGood = ['A+', 'A', 'B'].includes(grade) || (obtained/max) >= 0.75;

               return (
                <div key={r.id} className="flex justify-between items-center py-1.5 border-b border-border last:border-0">
                  <span className="text-sm text-foreground">{subjectName}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-sm text-muted-foreground">{obtained}/{max}</span>
                    <span className={cn(
                      'text-xs font-bold px-1.5 py-0.5 rounded',
                      isGood ? 'bg-success/10 text-success' : 'bg-warning/10 text-warning'
                    )}>{grade}</span>
                  </div>
                </div>
               );
            })}

            {results.length === 0 && (
              <div className="py-4 text-center text-sm text-muted-foreground">
                No recent exams available.
              </div>
            )}
          </div>
          {results.length > 0 && (
            <div className="mt-4 pt-3 border-t border-border flex justify-between">
              <span className="text-sm font-semibold text-foreground">Total</span>
              <span className="text-sm font-semibold text-foreground">{total}/{maxTotal}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
