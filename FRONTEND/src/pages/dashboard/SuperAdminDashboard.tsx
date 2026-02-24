import PageHeader from '@/components/common/PageHeader';
import StatsCard from '@/components/common/StatsCard';
import { Building2, Users, CreditCard, Shield } from 'lucide-react';

export default function SuperAdminDashboard() {
  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader title="Super Admin Panel" description="Manage all schools and subscriptions" />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard title="Total Schools" value="12" icon={Building2} trend={{ value: '+2 this quarter', positive: true }} />
        <StatsCard title="Total Users" value="4,850" icon={Users} />
        <StatsCard title="Active Subscriptions" value="10" icon={CreditCard} />
        <StatsCard title="System Health" value="99.9%" subtitle="uptime" icon={Shield} />
      </div>

      <div className="bg-card border border-border rounded-xl p-5">
        <h3 className="text-sm font-semibold text-foreground mb-4">Registered Schools</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border">
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">School Name</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Plan</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Students</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Status</th>
              </tr>
            </thead>
            <tbody>
              {[
                { name: 'Green Valley School', plan: 'Enterprise', students: 1250, status: 'Active' },
                { name: 'Sunrise Academy', plan: 'Pro', students: 800, status: 'Active' },
                { name: 'Delhi Public School', plan: 'Enterprise', students: 2100, status: 'Active' },
                { name: 'Maple Leaf International', plan: 'Basic', students: 350, status: 'Trial' },
              ].map((school, i) => (
                <tr key={i} className="border-b border-border hover:bg-accent/50 transition-colors">
                  <td className="py-3 px-4 font-medium text-foreground">{school.name}</td>
                  <td className="py-3 px-4 text-muted-foreground">{school.plan}</td>
                  <td className="py-3 px-4 text-muted-foreground">{school.students.toLocaleString()}</td>
                  <td className="py-3 px-4">
                    <span className={`inline-flex px-2 py-0.5 rounded-full text-xs font-medium ${school.status === 'Active' ? 'bg-success/10 text-success' : 'bg-warning/10 text-warning'}`}>
                      {school.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
