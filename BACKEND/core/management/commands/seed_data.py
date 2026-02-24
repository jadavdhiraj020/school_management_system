import random
from datetime import timedelta, date
from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker
from accounts.models import CustomUser
from academics.models import (
    School,
    AcademicYear,
    Class,
    Section,
    Subject,
    ClassTeacherSubject,
)
from teachers.models import Teacher
from students.models import Parent, Student
from attendance.models import Attendance
from exams.models import Exam, ExamResult
from fees.models import FeeStructure, FeePayment
from assignments.models import Assignment, Submission
from notifications.models import Notification
from time_tables.models import TimeSlot, Timetable


class Command(BaseCommand):
    help = "Seeds the database with realistic test data"

    def handle(self, *args, **kwargs):
        fake = Faker()
        self.stdout.write("Seeding database. This might take a while...")

        # Roles
        ROLES = [
            "SUPER_ADMIN",
            "SCHOOL_ADMIN",
            "TEACHER",
            "STUDENT",
            "PARENT",
            "ACCOUNTANT",
            "LIBRARIAN",
        ]

        # Clear existing data using all_objects to bypass soft deletes if we want,
        # but the prompt says they want a proper script. Let's just create.

        # Helper to create user
        def create_user(role, email=None, prefix=""):
            email = email or fake.unique.email()
            user = CustomUser.objects.create_user(
                email=email,
                username=email.split("@")[0] + str(random.randint(100, 9999)),
                password="password123",
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                role=role,
                phone=fake.phone_number()[:15],
                date_of_birth=fake.date_of_birth(minimum_age=10, maximum_age=65),
            )
            return user

        # 1. Users
        super_admin = create_user("SUPER_ADMIN", email="superadmin@example.com")
        school_admin = create_user("SCHOOL_ADMIN", email="admin@example.com")

        self.stdout.write("Created Admins...")

        # 2. School and Academic Year
        school = School.objects.create(
            name="Springfield High School",
            address=fake.address(),
            phone=fake.phone_number()[:15],
            email="contact@springfield.edu",
            website="https://springfield.edu",
            admin=school_admin,
        )

        ay_start = date(timezone.now().year, 4, 1)
        ay_end = date(timezone.now().year + 1, 3, 31)
        academic_year = AcademicYear.objects.create(
            school=school,
            name=f"{ay_start.year}-{ay_end.year}",
            start_date=ay_start,
            end_date=ay_end,
            is_current=True,
        )

        self.stdout.write("Created School & Academic Year...")

        # 3. Staff (Teachers, Accountants, Librarians)
        teachers = []
        for i in range(10):
            tu = create_user("TEACHER")
            t = Teacher.objects.create(
                user=tu,
                employee_id=f"TCH{i+1000}",
                department=random.choice(
                    ["Science", "Math", "English", "History", "Arts"]
                ),
                qualification="Masters",
                date_of_birth=tu.date_of_birth,
                gender=random.choice(["M", "F"]),
                phone=tu.phone,
                address=fake.address(),
                joining_date=fake.date_between(start_date="-5y", end_date="today"),
            )
            teachers.append(t)

        for _ in range(3):
            create_user("ACCOUNTANT")

        for _ in range(2):
            create_user("LIBRARIAN")

        self.stdout.write(f"Created Teachers, Accountants, Librarians...")

        # 4. Academics: Classes, Sections, Subjects
        classes = []
        subjects = []
        sections = []

        subject_names = [
            "Mathematics",
            "Physics",
            "Chemistry",
            "Biology",
            "English",
            "History",
            "Geography",
            "Computer Science",
        ]
        for s_name in subject_names:
            sub = Subject.objects.create(
                school=school, name=s_name, code=s_name[:3].upper()
            )
            subjects.append(sub)

        for i in range(5):
            c_name = f"Class {i+6}"
            cls = Class.objects.create(
                school=school,
                name=c_name,
                academic_year=academic_year,
                class_teacher=random.choice(teachers),
                ordering=i + 6,
            )
            classes.append(cls)

            # 2 Sections per class
            for s_name in ["A", "B"]:
                sec = Section.objects.create(
                    class_ref=cls, name=s_name, max_students=30
                )
                sections.append(sec)

            # Assign subjects and teachers to class
            class_subjects = random.sample(subjects, 6)
            for sub in class_subjects:
                ClassTeacherSubject.objects.create(
                    class_ref=cls, teacher=random.choice(teachers), subject=sub
                )

        self.stdout.write("Created Classes, Sections & Subjects...")

        # 5. Parents & Students
        parents = []
        for _ in range(50):
            pu = create_user("PARENT")
            p = Parent.objects.create(
                user=pu,
                occupation=fake.job(),
                relationship_type=random.choice(["Father", "Mother", "Guardian"]),
            )
            parents.append(p)

        students = []
        for i in range(50):
            su = create_user("STUDENT")
            cls = random.choice(classes)
            sec = random.choice(cls.sections.all())
            p = parents[i]  # 1:1 parent mapping roughly

            st = Student.objects.create(
                user=su,
                class_ref=cls,
                section=sec,
                parent=p,
                date_of_birth=su.date_of_birth,
                gender=random.choice(["M", "F"]),
                blood_group=random.choice(["A+", "B+", "O+", "AB+"]),
                admission_number=f"ADM{random.randint(10000, 99999)}",
                phone=su.phone,
                address=fake.address(),
                enrollment_date=fake.date_between(start_date="-2y", end_date="today"),
            )
            students.append(st)

        self.stdout.write(f"Created {len(students)} Students & Parents...")

        # 6. Fees
        fee_structures = []
        for cls in classes:
            fs = FeeStructure.objects.create(
                school=school,
                class_ref=cls,
                academic_year=academic_year,
                fee_type=random.choice(["TUITION", "TRANSPORT", "LIBRARY"]),
                amount=random.uniform(5000, 20000),
                due_date=timezone.now().date() + timedelta(days=30),
            )
            fee_structures.append(fs)

        fee_payments_count = 0
        for st in students:
            # Assign relevant fee structure
            fs = FeeStructure.objects.filter(class_ref=st.class_ref).first()
            if fs:
                status = random.choice(["PAID", "PARTIAL", "PENDING"])
                paid = (
                    float(fs.amount)
                    if status == "PAID"
                    else (float(fs.amount) / 2 if status == "PARTIAL" else 0)
                )
                FeePayment.objects.create(
                    student=st,
                    fee_structure=fs,
                    amount_paid=paid,
                    payment_date=timezone.now().date() if status != "PENDING" else None,
                    payment_method=(
                        random.choice(["CASH", "CARD", "UPI", "ONLINE"])
                        if status != "PENDING"
                        else ""
                    ),
                    transaction_id=fake.uuid4()[:10] if status != "PENDING" else "",
                    status=status,
                )
                fee_payments_count += 1

        # 7. Attendance
        attendance_count = 0
        today = timezone.now().date()
        for i in range(30):
            d = today - timedelta(days=i)
            if d.weekday() >= 5:  # skip weekends
                continue
            for st in students:
                Attendance.objects.create(
                    student=st,
                    class_ref=st.class_ref,
                    section=st.section,
                    date=d,
                    status=random.choices(
                        ["PRESENT", "ABSENT", "LATE"], weights=[80, 15, 5]
                    )[0],
                    teacher=st.class_ref.class_teacher,
                )
                attendance_count += 1

        self.stdout.write(f"Generated {attendance_count} Attendance records...")

        # 8. Exams
        exams_count = 0
        for cls in classes:
            cls_subjects = ClassTeacherSubject.objects.filter(class_ref=cls)
            for exam_idx in range(3):
                subject = (
                    random.choice(cls_subjects).subject
                    if cls_subjects.exists()
                    else subjects[0]
                )
                exam = Exam.objects.create(
                    name=f"Term {exam_idx+1} Exam - {subject.name}",
                    class_ref=cls,
                    subject=subject,
                    academic_year=academic_year,
                    exam_date=today - timedelta(days=random.randint(5, 60)),
                    total_marks=100,
                    exam_type=random.choice(["UNIT_TEST", "MID_TERM", "FINAL"]),
                )
                exams_count += 1

                for st in Student.objects.filter(class_ref=cls):
                    marks = random.uniform(30, 100)
                    grade = (
                        "A"
                        if marks >= 90
                        else ("B" if marks >= 75 else ("C" if marks >= 60 else "F"))
                    )
                    ExamResult.objects.create(
                        exam=exam,
                        student=st,
                        marks_obtained=marks,
                        grade=grade,
                        remarks="Good" if marks > 75 else "Needs Improvement",
                    )

        # 9. Assignments
        for cls in classes:
            cls_teachers = ClassTeacherSubject.objects.filter(class_ref=cls)
            if not cls_teachers:
                continue
            for _ in range(10):
                ct = random.choice(cls_teachers)
                assign = Assignment.objects.create(
                    title=f"Assignment {fake.word()}",
                    description=fake.text(),
                    class_ref=cls,
                    subject=ct.subject,
                    teacher=ct.teacher,
                    due_date=today + timedelta(days=random.randint(1, 14)),
                    max_marks=50,
                )

                # Submissions
                for st in Student.objects.filter(class_ref=cls):
                    if random.random() > 0.2:  # 80% submitted
                        Submission.objects.create(
                            assignment=assign,
                            student=st,
                            submitted_at=timezone.now()
                            - timedelta(days=random.randint(0, 5)),
                            marks=random.uniform(20, 50),
                            feedback="Well done",
                            status="GRADED",
                        )

        # 10. Timetable
        slots = []
        for s in [(8, 9), (9, 10), (10, 11), (11, 12), (13, 14), (14, 15)]:
            slot, _ = TimeSlot.objects.get_or_create(
                start_time=f"{s[0]:02d}:00:00", end_time=f"{s[1]:02d}:00:00"
            )
            slots.append(slot)

        for cls in classes:
            for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]:
                for slot in slots:
                    if random.random() > 0.1:
                        ct = (
                            ClassTeacherSubject.objects.filter(class_ref=cls)
                            .order_by("?")
                            .first()
                        )

                        if ct:
                            # Avoid overlapping teacher assignments by checking first
                            if not Timetable.objects.filter(
                                teacher=ct.teacher, time_slot=slot, day_of_week=day
                            ).exists():
                                try:
                                    Timetable.objects.create(
                                        class_ref=cls,
                                        section=cls.sections.first(),
                                        subject=ct.subject,
                                        teacher=ct.teacher,
                                        time_slot=slot,
                                        day_of_week=day,
                                        academic_year=academic_year,
                                    )
                                except Exception:
                                    pass

        # Notifications
        Notification.objects.create(
            title="Welcome to EduCore",
            message="The new academic year has started.",
            sender=school_admin,
            target_roles=["STUDENT", "PARENT", "TEACHER"],
            is_read=False,
            priority="HIGH",
        )

        self.stdout.write(self.style.SUCCESS("\n=== Seeding Summary ==="))
        self.stdout.write(f"Total Students: {len(students)}")
        self.stdout.write(f"Total Teachers: {len(teachers)}")
        self.stdout.write(f"Total Attendance Records: {attendance_count}")
        self.stdout.write(f"Total Exams: {exams_count}")
        self.stdout.write(f"Total Fee Payments: {fee_payments_count}")
        self.stdout.write(
            self.style.SUCCESS("Database seeding completed successfully.")
        )
