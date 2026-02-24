import StatsCard from '@/components/common/StatsCard';
import PageHeader from '@/components/common/PageHeader';
import { Users, GraduationCap, Layers, CreditCard, ClipboardCheck, AlertCircle, Loader2 } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { useState, useEffect } from 'react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';
import { useAuth } from '@/contexts/AuthContext';

export default function AdminDashboard() {
  const { user } = useAuth();
  const [data, setData] = useState({
    students: 0,
    teachers: 0,
    classes: 0,
    fees: [] as any[],
    attendance: [] as any[]
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        setIsLoading(true);
        const [stRes, tRes, cRes, fRes, aRes] = await Promise.all([
          apiClient.get(API_ENDPOINTS.PEOPLE.STUDENTS).catch(() => null),
          apiClient.get(API_ENDPOINTS.PEOPLE.TEACHERS).catch(() => null),
          apiClient.get(API_ENDPOINTS.ACADEMICS.CLASSES).catch(() => null),
          apiClient.get(API_ENDPOINTS.FEES.PAYMENTS).catch(() => null),
          apiClient.get(API_ENDPOINTS.ATTENDANCE).catch(() => null)
        ]);

        const getLen = (res: any) => res?.data?.data?.count || res?.data?.data?.results?.length || res?.data?.data?.length || 0;
        const getArr = (res: any) => res?.data?.data?.results || res?.data?.data || [];

        setData({
          students: getLen(stRes),
          teachers: getLen(tRes),
          classes: getLen(cRes),
          fees: getArr(fRes),
          attendance: getArr(aRes)
        });
      } catch (err) {
        console.error("Dashboard agg error:", err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  if (isLoading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  // Calculate generic stats
  let totalRevenue = 0;
  let pendingFees = 0;
  data.fees.forEach(f => {
    const paid = parseFloat(f.amount_paid) || 0;
    const total = parseFloat(f.fee_structure?.amount) || paid;
    totalRevenue += paid;
    pendingFees += Math.max(0, total - paid);
  });

  const presentCount = data.attendance.filter(a => ['PRESENT', 'LATE'].includes(a.status?.toUpperCase())).length;
  const attRate = data.attendance.length ? Math.round((presentCount / data.attendance.length) * 100) : 100;

  // Render dummy revenue bars until a real timeseries endpoint is made
  const revenueData = [
    { month: 'Jan', amount: totalRevenue * 0.4 },
    { month: 'Feb', amount: totalRevenue * 0.6 },
    { month: 'Mar', amount: totalRevenue }
  ];

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader title="Dashboard" description={`Welcome back, ${user?.name || 'Administrator'}!`} />

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <StatsCard title="Total Students" value={data.students.toLocaleString()} icon={GraduationCap} />
        <StatsCard title="Total Teachers" value={data.teachers.toLocaleString()} icon={Users} />
        <StatsCard title="Total Classes" value={data.classes.toLocaleString()} icon={Layers} />
        <StatsCard title="Revenue" value={`₹${totalRevenue.toLocaleString()}`} icon={CreditCard} />
        <StatsCard title="Attendance" value={`${attRate}%`} icon={ClipboardCheck} />
        <StatsCard title="Pending Fees" value={`₹${pendingFees.toLocaleString()}`} icon={AlertCircle} />
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Revenue Chart */}
        <div className="bg-card border border-border rounded-xl p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Revenue Overview</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={revenueData}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
              <XAxis dataKey="month" className="text-xs fill-muted-foreground" />
              <YAxis className="text-xs fill-muted-foreground" tickFormatter={(v) => `₹${v}`} />
              <Tooltip contentStyle={{ borderRadius: '8px', border: '1px solid hsl(220 13% 91%)', fontSize: '12px' }} formatter={(v: number) => [`₹${v.toLocaleString()}`, 'Revenue']} />
              <Bar dataKey="amount" fill="hsl(234 89% 60%)" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Recent Activities Placeholder */}
        <div className="bg-card border border-border rounded-xl p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">System Status</h3>
          <div className="space-y-3 flex flex-col items-center justify-center h-48 opacity-50">
             <AlertCircle className="w-8 h-8" />
             <p className="text-sm">Activity feed requires Audit Log model.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
