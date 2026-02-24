import { UserRole, MenuItem } from '@/types';
import {
  LayoutDashboard, Users, GraduationCap, BookOpen, Calendar,
  ClipboardCheck, CreditCard, Clock, Library, BarChart3,
  Settings, Shield, Building2, Bell, FileText, UserCheck,
  BookMarked, Coins, Receipt, AlertCircle, School, Layers,
  UserPlus, CalendarDays, Award, Briefcase
} from 'lucide-react';

export type IconName = 
  | 'LayoutDashboard' | 'Users' | 'GraduationCap' | 'BookOpen' | 'Calendar'
  | 'ClipboardCheck' | 'CreditCard' | 'Clock' | 'Library' | 'BarChart3'
  | 'Settings' | 'Shield' | 'Building2' | 'Bell' | 'FileText' | 'UserCheck'
  | 'BookMarked' | 'Coins' | 'Receipt' | 'AlertCircle' | 'School' | 'Layers'
  | 'UserPlus' | 'CalendarDays' | 'Award' | 'Briefcase';

export const iconMap: Record<IconName, React.ComponentType<any>> = {
  LayoutDashboard, Users, GraduationCap, BookOpen, Calendar,
  ClipboardCheck, CreditCard, Clock, Library, BarChart3,
  Settings, Shield, Building2, Bell, FileText, UserCheck,
  BookMarked, Coins, Receipt, AlertCircle, School, Layers,
  UserPlus, CalendarDays, Award, Briefcase
};

export interface MenuItemConfig {
  label: string;
  icon: IconName;
  path: string;
}

const superAdminMenu: MenuItemConfig[] = [
  { label: 'Dashboard', icon: 'LayoutDashboard', path: '/dashboard' },
  { label: 'Manage Schools', icon: 'Building2', path: '/schools' },
  { label: 'Subscriptions', icon: 'CreditCard', path: '/subscriptions' },
  { label: 'All Users', icon: 'Users', path: '/users' },
  { label: 'Analytics', icon: 'BarChart3', path: '/analytics' },
  { label: 'Audit Logs', icon: 'Shield', path: '/audit-logs' },
  { label: 'Settings', icon: 'Settings', path: '/settings' },
];

const schoolAdminMenu: MenuItemConfig[] = [
  { label: 'Dashboard', icon: 'LayoutDashboard', path: '/dashboard' },
  { label: 'Students', icon: 'GraduationCap', path: '/students' },
  { label: 'Teachers', icon: 'Users', path: '/teachers' },
  { label: 'Classes', icon: 'Layers', path: '/classes' },
  { label: 'Subjects', icon: 'BookOpen', path: '/subjects' },
  { label: 'Attendance', icon: 'ClipboardCheck', path: '/attendance' },
  { label: 'Exams', icon: 'FileText', path: '/exams' },
  { label: 'Fees', icon: 'CreditCard', path: '/fees' },
  { label: 'Timetable', icon: 'Clock', path: '/timetable' },
  { label: 'Library', icon: 'Library', path: '/library' },
  { label: 'Reports', icon: 'BarChart3', path: '/reports' },
  { label: 'Settings', icon: 'Settings', path: '/settings' },
];

const teacherMenu: MenuItemConfig[] = [
  { label: 'Dashboard', icon: 'LayoutDashboard', path: '/dashboard' },
  { label: 'My Classes', icon: 'School', path: '/my-classes' },
  { label: 'My Subjects', icon: 'BookOpen', path: '/my-subjects' },
  { label: 'Attendance', icon: 'ClipboardCheck', path: '/attendance' },
  { label: 'Exam Marks', icon: 'FileText', path: '/exams' },
  { label: 'Performance', icon: 'BarChart3', path: '/performance' },
  { label: 'Assignments', icon: 'BookMarked', path: '/assignments' },
];

const studentMenu: MenuItemConfig[] = [
  { label: 'Dashboard', icon: 'LayoutDashboard', path: '/dashboard' },
  { label: 'My Profile', icon: 'UserCheck', path: '/profile' },
  { label: 'Attendance', icon: 'ClipboardCheck', path: '/attendance' },
  { label: 'Subjects', icon: 'BookOpen', path: '/subjects' },
  { label: 'Exam Results', icon: 'Award', path: '/exams' },
  { label: 'Timetable', icon: 'Clock', path: '/timetable' },
  { label: 'Assignments', icon: 'BookMarked', path: '/assignments' },
];

const parentMenu: MenuItemConfig[] = [
  { label: 'Dashboard', icon: 'LayoutDashboard', path: '/dashboard' },
  { label: 'Child Profile', icon: 'GraduationCap', path: '/child-profile' },
  { label: 'Attendance', icon: 'ClipboardCheck', path: '/attendance' },
  { label: 'Exam Results', icon: 'Award', path: '/exams' },
  { label: 'Fee Status', icon: 'CreditCard', path: '/fees' },
  { label: 'Notifications', icon: 'Bell', path: '/notifications' },
];

const accountantMenu: MenuItemConfig[] = [
  { label: 'Dashboard', icon: 'LayoutDashboard', path: '/dashboard' },
  { label: 'Fee Collection', icon: 'Coins', path: '/fee-collection' },
  { label: 'Payment History', icon: 'Receipt', path: '/payment-history' },
  { label: 'Pending Fees', icon: 'AlertCircle', path: '/pending-fees' },
  { label: 'Reports', icon: 'BarChart3', path: '/reports' },
];

const librarianMenu: MenuItemConfig[] = [
  { label: 'Dashboard', icon: 'LayoutDashboard', path: '/dashboard' },
  { label: 'Book Catalog', icon: 'BookOpen', path: '/library' },
  { label: 'Issue / Return', icon: 'BookMarked', path: '/issue-return' },
  { label: 'Fines', icon: 'Coins', path: '/fines' },
];

export const menuByRole: Record<UserRole, MenuItemConfig[]> = {
  super_admin: superAdminMenu,
  school_admin: schoolAdminMenu,
  teacher: teacherMenu,
  student: studentMenu,
  parent: parentMenu,
  accountant: accountantMenu,
  librarian: librarianMenu,
};

export const roleLabelMap: Record<UserRole, string> = {
  super_admin: 'Super Admin',
  school_admin: 'School Admin',
  teacher: 'Teacher',
  student: 'Student',
  parent: 'Parent',
  accountant: 'Accountant',
  librarian: 'Librarian',
};
