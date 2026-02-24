import PageHeader from '@/components/common/PageHeader';
import { useState, useEffect } from 'react';
import { cn } from '@/lib/utils';
import { CalendarDays, Check, X, Clock, Loader2, AlertCircle, Save } from 'lucide-react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';

export default function AttendancePage() {
  const [records, setRecords] = useState<any[]>([]);
  const [classes, setClasses] = useState<any[]>([]);
  const [selectedClass, setSelectedClass] = useState('');
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);

  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load available classes
  useEffect(() => {
    const fetchClasses = async () => {
      try {
        const res = await apiClient.get(API_ENDPOINTS.ACADEMICS.CLASSES);
        const classData = res.data.data.results || res.data.data;
        setClasses(classData);
        if (classData.length > 0) {
          setSelectedClass(classData[0].id);
        }
      } catch (err) {
        console.error("Failed to load classes for attendance", err);
        setError("Could not load classes.");
        setIsLoading(false);
      }
    };
    fetchClasses();
  }, []);

  // Load attendance when class or date changes
  useEffect(() => {
    const fetchAttendance = async () => {
      if (!selectedClass) return;
      try {
        setIsLoading(true);
        setError(null);

        // 1. Fetch Students in that Class
        const studentRes = await apiClient.get(API_ENDPOINTS.PEOPLE.STUDENTS, {
          params: { class_ref: selectedClass }
        });
        const students = studentRes.data.data.results || studentRes.data.data;

        // 2. Fetch existing attendance for this date and class
        const attRes = await apiClient.get(API_ENDPOINTS.ATTENDANCE, {
          params: { date: selectedDate, class_model: selectedClass }
        });
        const existingAtt = attRes.data.data.results || attRes.data.data;

        // Merge existing attendance back onto the student list mapping
        const mergedRecords = students.map((student: any) => {
          const pastRecord = existingAtt.find((a: any) => a.student?.id === student.id || a.student === student.id);
          return {
            studentId: student.id,
            rollNumber: student.admission_number || "N/A",
            studentName: student.user?.first_name ? `${student.user.first_name} ${student.user.last_name || ''}` : 'Unknown',
            status: pastRecord ? pastRecord.status.toLowerCase() : 'present', // Default to present if marking new
            attendanceId: pastRecord ? pastRecord.id : null // Keep ID to update later if needed
          };
        });

        setRecords(mergedRecords);
      } catch (err) {
        console.error("Failed to load attendance", err);
        setError("Could not load attendance data.");
      } finally {
        setIsLoading(false);
      }
    };

    fetchAttendance();
  }, [selectedClass, selectedDate]);

  const toggleStatus = (studentId: string) => {
    setRecords(prev => prev.map(r => {
      if (r.studentId !== studentId) return r;
      const next = r.status === 'present' ? 'absent' : r.status === 'absent' ? 'late' : 'present';
      return { ...r, status: next };
    }));
  };

  const handleSave = async () => {
    setIsSaving(true);
    try {
      // Because we map over all students, we just submit them.
      // Depending on if the backend expects a bulk list or individual items,
      // mapping over a POST per item logic or assuming it can handle parallel inserts.
      const payload = records.map(r => ({
        student: r.studentId,
        date: selectedDate,
        status: r.status.toUpperCase(),
        remarks: "Marked via Bulk Interface"
      }));

      // A properly configured DRF API might have a bulk endpoint, but if not we run a promise map
      await Promise.all(payload.map(p => apiClient.post(API_ENDPOINTS.ATTENDANCE, p)));

      alert("Attendance Saved Successfully!");
    } catch (err) {
      console.error("Failed to save attendance:", err);
      setError("Failed to push attendance changes to the server.");
    } finally {
      setIsSaving(false);
    }
  };

  const presentCount = records.filter(r => r.status === 'present').length;
  const absentCount = records.filter(r => r.status === 'absent').length;
  const lateCount = records.filter(r => r.status === 'late').length;

  if (isLoading && classes.length === 0) {
    return (
      <div className="flex h-[50vh] items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader
        title="Attendance"
        description="Mark and manage student attendance"
        action={
          <button
            disabled={isSaving || records.length === 0}
            onClick={handleSave}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            {isSaving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
            Save Roll Call
          </button>
        }
      />

      {error && (
        <div className="bg-destructive/15 text-destructive flex items-center gap-2 p-3 rounded-md text-sm">
           <AlertCircle className="w-4 h-4" /> {error}
        </div>
      )}

      {/* Controls */}
      <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center">
        <div className="flex items-center gap-2">
          <CalendarDays className="w-4 h-4 text-muted-foreground" />
          <input
            type="date"
            value={selectedDate}
            onChange={e => setSelectedDate(e.target.value)}
            className="h-10 px-3 rounded-lg bg-card border border-border text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-primary/30"
          />
        </div>
        <select
          value={selectedClass}
          onChange={e => setSelectedClass(e.target.value)}
          className="h-10 px-3 rounded-lg bg-card border border-border text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-primary/30 min-w-[200px]"
        >
          {classes?.map(c => (
             <option key={c.id} value={c.id}>{c.name}</option>
          ))}
        </select>
      </div>

      {isLoading && classes.length > 0 ? (
         <div className="flex p-12 items-center justify-center">
           <Loader2 className="w-8 h-8 animate-spin text-primary" />
         </div>
      ) : (
        <>
          {/* Summary */}
          <div className="grid grid-cols-3 gap-4">
            <div className="bg-success/10 rounded-xl p-4 text-center">
              <p className="text-2xl font-bold text-success">{presentCount}</p>
              <p className="text-xs text-success font-medium">Present</p>
            </div>
            <div className="bg-destructive/10 rounded-xl p-4 text-center">
              <p className="text-2xl font-bold text-destructive">{absentCount}</p>
              <p className="text-xs text-destructive font-medium">Absent</p>
            </div>
            <div className="bg-warning/10 rounded-xl p-4 text-center">
              <p className="text-2xl font-bold text-warning">{lateCount}</p>
              <p className="text-xs text-warning font-medium">Late</p>
            </div>
          </div>

          {/* Attendance List */}
          <div className="bg-card border border-border rounded-xl overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-secondary/50">
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Admission #</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Student</th>
                  <th className="text-center py-3 px-4 text-muted-foreground font-medium">Status</th>
                  <th className="text-center py-3 px-4 text-muted-foreground font-medium">Action</th>
                </tr>
              </thead>
              <tbody>
                {records?.map(record => (
                  <tr key={record.studentId} className="border-b border-border">
                    <td className="py-3 px-4 font-mono text-muted-foreground">{record.rollNumber}</td>
                    <td className="py-3 px-4 font-medium text-foreground">{record.studentName}</td>
                    <td className="py-3 px-4 text-center">
                      <span className={cn(
                        'inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium w-24 justify-center',
                        record.status === 'present' ? 'bg-success/10 text-success' :
                        record.status === 'absent' ? 'bg-destructive/10 text-destructive' : 'bg-warning/10 text-warning'
                      )}>
                        {record?.status === 'present' ? <Check className="w-3 h-3" /> : record?.status === 'absent' ? <X className="w-3 h-3" /> : <Clock className="w-3 h-3" />}
                        {record?.status?.charAt(0)?.toUpperCase() + record?.status?.slice(1)}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-center">
                      <button
                        onClick={() => toggleStatus(record.studentId)}
                        className="px-3 py-1.5 rounded-lg bg-secondary text-xs font-medium text-foreground hover:bg-accent transition-colors"
                      >
                        Toggle Role
                      </button>
                    </td>
                  </tr>
                ))}
                {records.length === 0 && (
                   <tr>
                     <td colSpan={4} className="py-8 text-center text-muted-foreground">
                        No students enrolled in this class yet.
                     </td>
                   </tr>
                )}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
