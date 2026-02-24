// ==========================================
// CENTRALIZED API ENDPOINTS REGISTRY
// Maps directly to the Django REST Framework router urls
// ==========================================

export const API_ENDPOINTS = {
  // Authentication & Users (Accounts App)
  AUTH: {
    LOGIN: "/auth/login/",
    REFRESH: "/auth/refresh/",
    USERS: "/users/",
    // Assuming 'me' logic will be handled either via specialized view or fetching user ID
  },

  // Core School Setup (Academics App)
  ACADEMICS: {
    SCHOOLS: "/academics/schools/",
    YEARS: "/academics/academic-years/",
    CLASSES: "/academics/classes/",
    SECTIONS: "/academics/sections/",
    SUBJECTS: "/academics/subjects/",
    ASSIGNMENTS: "/academics/class-teacher-subjects/", // Through model mapping
  },

  // People (Students & Teachers Apps)
  PEOPLE: {
    STUDENTS: "/students/profiles/",
    PARENTS: "/students/parents/",
    TEACHERS: "/teachers/profiles/",
  },

  // Operations
  ATTENDANCE: "/attendance/records/",

  EXAMS: {
    EXAMS: "/exams/exams/",
    RESULTS: "/exams/results/",
  },

  FEES: {
    STRUCTURES: "/fees/structures/",
    PAYMENTS: "/fees/payments/",
  },

  ASSIGNMENTS: {
    LIST: "/assignments/assignments/",
    SUBMISSIONS: "/assignments/submissions/",
  },

  NOTIFICATIONS: "/notifications/alerts/",

  TIME_TABLES: {
    SLOTS: "/timetables/slots/",
    TIMETABLES: "/timetables/schedules/",
    GENERATE: "/timetables/generate/",
    DOWNLOAD: "/timetables/download/",
  }
};
