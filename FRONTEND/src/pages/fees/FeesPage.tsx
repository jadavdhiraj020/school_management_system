import PageHeader from '@/components/common/PageHeader';
import StatsCard from '@/components/common/StatsCard';
import { CreditCard, AlertCircle, CheckCircle, Clock, Loader2 } from 'lucide-react';
import { cn } from '@/lib/utils';
import { useState, useEffect } from 'react';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';

export default function FeesPage() {
  const [payments, setPayments] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchFees = async () => {
      try {
        setIsLoading(true);
        // By default, the FeePayment endpoint returns payments. We could also list structures.
        // The ViewSet enforces that a parent/student only sees their own fees.
        const res = await apiClient.get(API_ENDPOINTS.FEES.PAYMENTS);
        setPayments(res.data.data.results || res.data.data);
        setError(null);
      } catch (err) {
        console.error("Failed to load fees", err);
        setError("Could not load fee records.");
      } finally {
        setIsLoading(false);
      }
    };
    fetchFees();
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

  const totals = payments.reduce((acc, p) => {
    const structAmount = parseFloat(p.fee_structure?.amount) || 0;
    const paidAmount = parseFloat(p.amount_paid) || 0;

    // Fallback if the payload aggregates
    const expected = p.expectedAmount || structAmount;

    acc.collected += paidAmount;
    acc.pending += Math.max(0, expected - paidAmount);
    return acc;
  }, { collected: 0, pending: 0 });

  const totalCollected = totals.collected;
  const totalPending = totals.pending;

  const paidCount = payments.filter(f => f.status === 'PAID').length;
  // Let's assume OVERDUE is generated or passed as a flag for now, typically 'PENDING'
  const overdueCount = payments.filter(f => f.status === 'PENDING' || f.status === 'OVERDUE').length;

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader title="Fees Management" description="Track fee collection and pending payments" />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard title="Total Collected" value={`₹${(totalCollected / 1000).toFixed(0)}k`} icon={CheckCircle} />
        <StatsCard title="Pending Amount" value={`₹${(totalPending / 1000).toFixed(0)}k`} icon={AlertCircle} />
        <StatsCard title="Paid Records" value={paidCount.toString()} icon={CreditCard} />
        <StatsCard title="Pending/Overdue" value={overdueCount.toString()} icon={Clock} />
      </div>

      <div className="bg-card border border-border rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-secondary/50">
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Student</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium hidden md:table-cell">Class</th>
                <th className="text-right py-3 px-4 text-muted-foreground font-medium">Structure Total</th>
                <th className="text-right py-3 px-4 text-muted-foreground font-medium">Paid</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Type</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Payment Date</th>
                <th className="text-left py-3 px-4 text-muted-foreground font-medium">Status</th>
              </tr>
            </thead>
            <tbody>
              {payments?.map((fee: any) => {
                const studentName = fee.student?.user?.first_name
                  ? `${fee.student.user.first_name} ${fee.student.user.last_name || ''}`
                  : (fee.student?.admission_number || 'Unknown');

                const className = fee.fee_structure?.class_ref?.name || 'Class';
                const totalAmount = parseFloat(fee.fee_structure?.amount) || 0;
                const paidAmount = parseFloat(fee.amount_paid) || 0;
                const status = fee.status ? fee.status.toLowerCase() : 'pending';

                return (
                  <tr key={fee.id} className="border-b border-border hover:bg-accent/30 transition-colors">
                    <td className="py-3 px-4 font-medium text-foreground">{studentName}</td>
                    <td className="py-3 px-4 text-muted-foreground hidden md:table-cell">{className}</td>
                    <td className="py-3 px-4 text-right text-foreground">₹{totalAmount.toLocaleString()}</td>
                    <td className="py-3 px-4 text-right text-foreground">₹{paidAmount.toLocaleString()}</td>
                    <td className="py-3 px-4 text-muted-foreground capitalize">{fee.fee_structure?.fee_type?.toLowerCase() || 'Tuition'}</td>
                    <td className="py-3 px-4 text-muted-foreground">
                       {fee.payment_date ? new Date(fee.payment_date).toLocaleDateString() : '—'}
                    </td>
                    <td className="py-3 px-4">
                      <span className={cn(
                        'inline-flex px-2 py-0.5 rounded-full text-xs font-medium',
                        status === 'paid' ? 'bg-success/10 text-success' :
                        status === 'partial' ? 'bg-warning/10 text-warning' :
                        status === 'overdue' ? 'bg-destructive/10 text-destructive' : 'bg-muted text-muted-foreground'
                      )}>
                        {status?.charAt(0)?.toUpperCase() + status?.slice(1)}
                      </span>
                    </td>
                  </tr>
                );
              })}

              {payments.length === 0 && (
                 <tr>
                   <td colSpan={7} className="py-8 text-center text-muted-foreground">
                      No fee payment records found.
                   </td>
                 </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
