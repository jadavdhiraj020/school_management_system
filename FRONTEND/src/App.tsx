import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "@/contexts/AuthContext";
import DashboardLayout from "@/components/layout/DashboardLayout";
import Login from "@/pages/Login";
import NotFound from "@/pages/NotFound";
import ProtectedRoute from "@/components/auth/ProtectedRoute";
import { Loader2 } from "lucide-react";

// Dashboards
import AdminDashboard from "@/pages/dashboard/AdminDashboard";
import TeacherDashboard from "@/pages/dashboard/TeacherDashboard";
import StudentDashboard from "@/pages/dashboard/StudentDashboard";
import ParentDashboard from "@/pages/dashboard/ParentDashboard";
import SuperAdminDashboard from "@/pages/dashboard/SuperAdminDashboard";

// Module pages
import StudentList from "@/pages/students/StudentList";
import TeacherList from "@/pages/teachers/TeacherList";
import AttendancePage from "@/pages/attendance/AttendancePage";
import FeesPage from "@/pages/fees/FeesPage";
import ExamsPage from "@/pages/exams/ExamsPage";
import TimetablePage from "@/pages/timetable/TimetablePage";
import ClassManagement from "@/pages/classes/ClassManagement";
import LibraryPage from "@/pages/library/LibraryPage";
import SettingsPage from "@/pages/settings/SettingsPage";
import ReportsPage from "@/pages/reports/ReportsPage";
const queryClient = new QueryClient();

function DashboardRouter() {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return <div className="flex h-screen items-center justify-center"><Loader2 className="w-8 h-8 animate-spin text-primary" /></div>;
  }

  if (!user) return <Navigate to="/login" replace />;

  const dashboardByRole: Record<string, React.ReactNode> = {
    super_admin: <SuperAdminDashboard />,
    school_admin: <AdminDashboard />,
    teacher: <TeacherDashboard />,
    student: <StudentDashboard />,
    parent: <ParentDashboard />,
    accountant: <FeesPage />,
    librarian: <LibraryPage />,
  };

  return (
    <DashboardLayout>
      <Routes>
        <Route path="/dashboard" element={dashboardByRole[user.role.toLowerCase() as string] || <AdminDashboard />} />

        {/* Admin, Staff, and Teachers */}
        <Route path="/students" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN', 'TEACHER']}><StudentList /></ProtectedRoute>} />
        <Route path="/teachers" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN']}><TeacherList /></ProtectedRoute>} />
        <Route path="/attendance" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN', 'TEACHER']}><AttendancePage /></ProtectedRoute>} />

        {/* Accountants and Admins */}
        <Route path="/fees" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN', 'ACCOUNTANT', 'PARENT', 'STUDENT']}><FeesPage /></ProtectedRoute>} />
        <Route path="/fee-collection" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN', 'ACCOUNTANT']}><FeesPage /></ProtectedRoute>} />

        <Route path="/exams" element={<ProtectedRoute><ExamsPage /></ProtectedRoute>} />
        <Route path="/timetable" element={<ProtectedRoute><TimetablePage /></ProtectedRoute>} />

        {/* Academics Management */}
        <Route path="/classes" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN', 'TEACHER']}><ClassManagement /></ProtectedRoute>} />
        <Route path="/subjects" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN']}><ClassManagement /></ProtectedRoute>} />

        {/* Librarian or Admin */}
        <Route path="/library" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN', 'LIBRARIAN', 'STUDENT']}><LibraryPage /></ProtectedRoute>} />

        {/* System Only */}
        <Route path="/settings" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN']}><SettingsPage /></ProtectedRoute>} />
        <Route path="/reports" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN', 'SCHOOL_ADMIN', 'ACCOUNTANT']}><ReportsPage /></ProtectedRoute>} />
        <Route path="/users" element={<ProtectedRoute allowedRoles={['SUPER_ADMIN']}><StudentList /></ProtectedRoute>} />

        {/* Fallbacks */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="*" element={<NotFound />} />
      </Routes>
    </DashboardLayout>
  );
}

function AppRoutes() {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return <div className="flex h-screen items-center justify-center"><Loader2 className="w-8 h-8 animate-spin text-primary" /></div>;
  }

  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/dashboard" replace /> : <Login />} />
      <Route path="/*" element={<DashboardRouter />} />
    </Routes>
  );
}

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <AuthProvider>
        <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
          <AppRoutes />
        </BrowserRouter>
      </AuthProvider>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
