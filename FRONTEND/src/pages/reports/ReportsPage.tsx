import PageHeader from '@/components/common/PageHeader';
import EmptyState from '@/components/common/EmptyState';
import { BarChart3 } from 'lucide-react';

export default function ReportsPage() {
  return (
    <div className="animate-fade-in">
      <PageHeader title="Reports" description="Generate and view analytical reports" />
      <EmptyState
        title="Reports module"
        description="Connect your Django REST backend to generate attendance, academic, and financial reports."
        icon={BarChart3}
      />
    </div>
  );
}
