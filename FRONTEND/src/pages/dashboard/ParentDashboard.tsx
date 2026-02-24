import PageHeader from '@/components/common/PageHeader';
import StatsCard from '@/components/common/StatsCard';
import { ClipboardCheck, Award, CreditCard, Bell } from 'lucide-react';

export default function ParentDashboard() {
  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader title="Parent Dashboard" description="Monitoring Aarav's academic progress" />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard title="Child Attendance" value="92%" icon={ClipboardCheck} trend={{ value: '+2%', positive: true }} />
        <StatsCard title="Overall Grade" value="A" icon={Award} />
        <StatsCard title="Fee Status" value="Paid" subtitle="Next due: Mar 15" icon={CreditCard} />
        <StatsCard title="Notifications" value="3" subtitle="unread messages" icon={Bell} />
      </div>

      <div className="bg-card border border-border rounded-xl p-5">
        <h3 className="text-sm font-semibold text-foreground mb-4">Recent Updates</h3>
        <div className="space-y-3">
          {[
            { text: 'Midterm exam results published — Aarav scored 92% in Mathematics', time: '1 day ago' },
            { text: 'Attendance marked present for today', time: '3 hours ago' },
            { text: 'New assignment uploaded: Science Project', time: '2 days ago' },
          ].map((item, i) => (
            <div key={i} className="flex items-start gap-3 py-2 border-b border-border last:border-0">
              <div className="w-2 h-2 rounded-full bg-primary mt-2 shrink-0" />
              <div>
                <p className="text-sm text-foreground">{item.text}</p>
                <p className="text-xs text-muted-foreground mt-0.5">{item.time}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
