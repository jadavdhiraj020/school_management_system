import PageHeader from '@/components/common/PageHeader';
import { Plus, Users, Loader2, AlertCircle } from 'lucide-react';
import { useState, useEffect } from 'react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';

export default function ClassManagement() {
  const [classes, setClasses] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchClasses = async () => {
      try {
        setIsLoading(true);
        // Using centralized API client
        const response = await apiClient.get(API_ENDPOINTS.ACADEMICS.CLASSES);
        setClasses(response.data.data.results || response.data.data);
        setError(null);
      } catch (err: any) {
        console.error("Failed to load classes", err);
        setError("Could not load classes. Ensure you have the right permissions.");
      } finally {
        setIsLoading(false);
      }
    };
    fetchClasses();
  }, []);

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
        <AlertCircle className="w-12 h-12 text-destructive opacity-80 mb-4" />
        <h3 className="text-xl font-semibold">{error}</h3>
        <p className="text-muted-foreground mt-2">Try refreshing the page or contact the administrator.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader
        title="Class Management"
        description="View assigned classes and their details"
        action={
          <button className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity">
            <Plus className="w-4 h-4" />
            Add Class
          </button>
        }
      />

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {classes.map(cls => {
          const teacherName = cls.class_teacher?.user?.first_name
            ? `${cls.class_teacher.user.first_name} ${cls.class_teacher.user.last_name || ''}`
            : 'Unassigned';

          return (
            <div key={cls.id} className="bg-card border border-border rounded-xl p-5 hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="text-lg font-semibold text-foreground">{cls.name}</h3>
                  <p className="text-sm text-muted-foreground">Teacher: {teacherName}</p>
                </div>
                <div className="flex items-center gap-1.5 text-muted-foreground bg-secondary/50 px-2 py-1 rounded-md">
                  <Users className="w-4 h-4" />
                  <span className="text-sm font-medium">Class</span>
                </div>
              </div>

              {/* Sections could be nested or mapped if returned. For now we just detail basic info */}
              <div className="mt-4 pt-4 border-t border-border">
                <p className="text-xs text-muted-foreground mb-2">School Year Reference</p>
                <span className="inline-flex px-3 py-1 rounded-full bg-accent/50 text-xs font-medium text-accent-foreground border border-border">
                  {cls.academic_year?.name || 'Standard Year'}
                </span>
              </div>
            </div>
          );
        })}

        {classes.length === 0 && (
          <div className="col-span-full py-12 text-center text-muted-foreground bg-card border border-dashed border-border rounded-xl">
            <Users className="w-12 h-12 mx-auto mb-4 opacity-50" />
            <p>No classes found.</p>
          </div>
        )}
      </div>
    </div>
  );
}
