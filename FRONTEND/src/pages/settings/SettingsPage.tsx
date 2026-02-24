import PageHeader from '@/components/common/PageHeader';
import EmptyState from '@/components/common/EmptyState';
import { Settings } from 'lucide-react';

export default function SettingsPage() {
  return (
    <div className="animate-fade-in">
      <PageHeader title="Settings" description="System configuration and preferences" />
      <EmptyState
        title="Settings coming soon"
        description="This module is under development. Connect your Django REST backend to manage system settings."
        icon={Settings}
      />
    </div>
  );
}
