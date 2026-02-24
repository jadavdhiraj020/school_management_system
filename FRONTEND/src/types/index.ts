export type UserRole = 'super_admin' | 'school_admin' | 'teacher' | 'student' | 'parent' | 'accountant' | 'librarian';

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  avatar?: string;
  schoolId?: string;
}

export interface MenuItem {
  label: string;
  icon: string;
  path: string;
  children?: MenuItem[];
}

export interface Student {
  id: string;
  name: string;
  email: string;
  rollNumber: string;
  className: string;
  section: string;
  parentName: string;
  phone: string;
  avatar?: string;
  status: 'active' | 'inactive';
  attendancePercent: number;
  feeStatus: 'paid' | 'partial' | 'pending';
}

export interface Teacher {
  id: string;
  name: string;
  email: string;
  subject: string;
  phone: string;
  classes: string[];
  avatar?: string;
  status: 'active' | 'inactive';
}

export interface AttendanceRecord {
  studentId: string;
  studentName: string;
  rollNumber: string;
  status: 'present' | 'absent' | 'late';
  date: string;
}

export interface ExamResult {
  subject: string;
  totalMarks: number;
  obtainedMarks: number;
  grade: string;
}

export interface FeeRecord {
  id: string;
  studentName: string;
  className: string;
  totalAmount: number;
  paidAmount: number;
  dueDate: string;
  status: 'paid' | 'partial' | 'overdue' | 'pending';
}

export interface TimetableSlot {
  id: string;
  day: string;
  period: number;
  subject: string;
  teacher: string;
  startTime: string;
  endTime: string;
}

export interface ClassInfo {
  id: string;
  name: string;
  sections: string[];
  classTeacher: string;
  totalStudents: number;
  subjects: string[];
}

export interface Book {
  id: string;
  title: string;
  author: string;
  isbn: string;
  category: string;
  available: number;
  total: number;
  status: 'available' | 'issued';
}
