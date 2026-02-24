import logging

from rest_framework import viewsets, filters, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction
from django.http import HttpResponse
from django.utils.timezone import now

from core.permissions import IsSchoolAdmin
from .models import TimeSlot, Timetable
from .serializers import TimeSlotSerializer, TimetableSerializer
from teachers.models import Teacher
from academics.models import Subject, ClassTeacherSubject, Class

logger = logging.getLogger(__name__)


class TimeSlotViewSet(viewsets.ModelViewSet):
    queryset = TimeSlot.objects.all()
    serializer_class = TimeSlotSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["is_break"]
    ordering_fields = ["start_time"]
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action not in ["list", "retrieve"]:
            return [IsAuthenticated(), IsSchoolAdmin()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()


class TimetableViewSet(viewsets.ModelViewSet):
    queryset = Timetable.objects.select_related(
        "class_ref", "subject", "teacher__user", "time_slot", "academic_year"
    )
    serializer_class = TimetableSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = [
        "class_ref",
        "subject",
        "teacher",
        "day_of_week",
        "academic_year",
    ]
    ordering_fields = ["day_of_week", "time_slot__start_time"]
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action not in ["list", "retrieve"]:
            return [IsAuthenticated(), IsSchoolAdmin()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()


class TimetableGenerateAPIView(APIView):
    """
    POST /api/timetables/generate/
    Generates a timetable for a given class using OR-Tools CP-SAT solver.
    Migrated from template-based TimetableGenerateView.
    Body: {"class_name": "Class 10"} or {"class_id": "<uuid>"}
    """

    permission_classes = [IsAuthenticated, IsSchoolAdmin]

    def post(self, request):
        class_name = request.data.get("class_name")
        class_id = request.data.get("class_id")

        if not class_name and not class_id:
            return Response(
                {"detail": "Provide 'class_name' or 'class_id'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            if class_id:
                selected_class = Class.objects.get(pk=class_id)
            else:
                selected_class = Class.objects.get(name=class_name)
        except Class.DoesNotExist:
            return Response(
                {"detail": f"Class not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Lazy import OR-Tools to avoid import errors if not installed
        try:
            from ortools.sat.python import cp_model
        except ImportError:
            return Response(
                {"detail": "OR-Tools is not installed. Cannot generate timetable."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        all_timeslots = list(TimeSlot.objects.all().order_by("start_time"))
        lesson_timeslots = [ts for ts in all_timeslots if not ts.is_break]

        if not lesson_timeslots:
            return Response(
                {"detail": "No lesson time slots configured. Add time slots first."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Build assignments for all classes (for cross-class conflict checking)
        classes = list(Class.objects.all())
        class_assignments = {}

        # Safe UUID → integer mapping for OR-Tools
        teacher_uuid_to_int = {}
        teacher_int_to_uuid = {}
        teacher_counter = 1
        dummy_counter = 1_000_000  # Monotonic counter for dummies

        for cls in classes:
            assignments_qs = ClassTeacherSubject.objects.filter(
                class_ref=cls
            ).select_related("subject", "teacher", "teacher__user")
            assignments = []

            for cts in assignments_qs:
                teacher_uuid = cts.teacher.id
                if teacher_uuid not in teacher_uuid_to_int:
                    teacher_uuid_to_int[teacher_uuid] = teacher_counter
                    teacher_int_to_uuid[teacher_counter] = teacher_uuid
                    teacher_counter += 1

                assignments.append(
                    {
                        "subject_id": str(cts.subject.id),
                        "teacher_id": teacher_uuid_to_int[teacher_uuid],
                        "subject_name": cts.subject.name,
                        "teacher_name": cts.teacher.user.get_full_name()
                        or cts.teacher.user.username,
                    }
                )

            # Pad with dummy assignments if fewer than lesson slots
            if len(assignments) < len(lesson_timeslots):
                for _ in range(len(lesson_timeslots) - len(assignments)):
                    assignments.append(
                        {
                            "subject_id": "0",
                            "teacher_id": dummy_counter,
                            "subject_name": "Free Period",
                            "teacher_name": "N/A",
                        }
                    )
                    dummy_counter += 1
            elif len(assignments) > len(lesson_timeslots):
                assignments = assignments[: len(lesson_timeslots)]

            class_assignments[cls.id] = assignments

        # Build the CP-SAT model
        model_cp = cp_model.CpModel()
        decision_vars = {}
        teacher_vars = {}

        for cls in classes:
            assignments = class_assignments[cls.id]
            n_assignments = len(assignments)
            teacher_ids_list = [a["teacher_id"] for a in assignments]

            min_tid = min(teacher_ids_list) if teacher_ids_list else 0
            max_tid = max(teacher_ids_list) if teacher_ids_list else 0

            for day in days:
                day_vars = []
                for slot_idx in range(n_assignments):
                    var = model_cp.NewIntVar(
                        0,
                        n_assignments - 1,
                        f"cls_{cls.id.hex[:8]}_{day}_s{slot_idx}",
                    )
                    decision_vars[(cls.id, day, slot_idx)] = var
                    day_vars.append(var)

                    t_var = model_cp.NewIntVar(
                        min_tid,
                        max_tid,
                        f"cls_{cls.id.hex[:8]}_{day}_s{slot_idx}_t",
                    )
                    teacher_vars[(cls.id, day, slot_idx)] = t_var
                    model_cp.AddElement(var, teacher_ids_list, t_var)

                model_cp.AddAllDifferent(day_vars)

        # Cross-class teacher conflict constraint
        for day in days:
            for slot_idx in range(len(lesson_timeslots)):
                tvs = [teacher_vars[(cls.id, day, slot_idx)] for cls in classes]
                model_cp.AddAllDifferent(tvs)

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 30
        solve_status = solver.Solve(model_cp)

        if solve_status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            return Response(
                {
                    "detail": "No feasible timetable found. Check class assignments and timeslot configurations."
                },
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        # Build the solution
        timetable_solution = {cls.id: {day: {} for day in days} for cls in classes}
        for cls in classes:
            lesson_counter = 0
            for ts in all_timeslots:
                if ts.is_break:
                    for day in days:
                        timetable_solution[cls.id][day][str(ts.id)] = {
                            "is_break": True,
                            "display": f"Break ({ts.start_time.strftime('%I:%M %p')} - {ts.end_time.strftime('%I:%M %p')})",
                        }
                else:
                    for day in days:
                        var = decision_vars[(cls.id, day, lesson_counter)]
                        assign_idx = solver.Value(var)
                        assignment = class_assignments[cls.id][assign_idx]
                        is_free = assignment["subject_name"] == "Free Period"
                        timetable_solution[cls.id][day][str(ts.id)] = {
                            "is_break": False,
                            "subject": "" if is_free else assignment["subject_name"],
                            "teacher": "" if is_free else assignment["teacher_name"],
                            "display": (
                                "Free Period"
                                if is_free
                                else f"{assignment['subject_name']} — {assignment['teacher_name']}"
                            ),
                        }
                    lesson_counter += 1

        # Save generated timetable for the selected class
        try:
            with transaction.atomic():
                Timetable.objects.filter(class_ref=selected_class).delete()
                for day in days:
                    for ts in all_timeslots:
                        cell = timetable_solution[selected_class.id][day].get(
                            str(ts.id)
                        )
                        if not cell:
                            continue
                        if ts.is_break or not cell.get("subject"):
                            Timetable.objects.create(
                                class_ref=selected_class,
                                time_slot=ts,
                                day_of_week=day,
                                subject=None,
                                teacher=None,
                            )
                        else:
                            subject_obj = Subject.objects.filter(
                                name=cell["subject"]
                            ).first()
                            teacher_obj = None
                            if cell["teacher"]:
                                teacher_obj = Teacher.objects.filter(
                                    user__first_name__icontains=cell["teacher"].split()[
                                        0
                                    ]
                                ).first()
                            Timetable.objects.create(
                                class_ref=selected_class,
                                time_slot=ts,
                                day_of_week=day,
                                subject=subject_obj,
                                teacher=teacher_obj,
                            )
        except Exception as e:
            logger.error(f"Timetable save error: {e}", exc_info=True)
            return Response(
                {"detail": f"Timetable generated but failed to save: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # Build the response for the selected class only
        result = {
            "class_name": selected_class.name,
            "class_id": str(selected_class.id),
            "days": days,
            "timeslots": TimeSlotSerializer(all_timeslots, many=True).data,
            "timetable": timetable_solution[selected_class.id],
            "message": "Timetable generated and saved successfully.",
        }

        return Response(result, status=status.HTTP_200_OK)


class TimetableDownloadAPIView(APIView):
    """
    GET /api/timetables/download/?class_name=X
    Returns a PDF timetable for the specified class.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        class_name = request.query_params.get("class_name", "")
        class_id = request.query_params.get("class_id", "")

        try:
            if class_id:
                selected_class = Class.objects.get(pk=class_id)
            elif class_name:
                selected_class = Class.objects.get(name=class_name)
            else:
                return Response(
                    {"detail": "Provide 'class_name' or 'class_id'."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        except Class.DoesNotExist:
            return Response(
                {"detail": "Class not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import landscape, letter
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import (
                SimpleDocTemplate,
                Table,
                TableStyle,
                Paragraph,
                Spacer,
            )
        except ImportError:
            return Response(
                {"detail": "ReportLab is not installed. Cannot generate PDF."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        timetable_qs = Timetable.objects.filter(class_ref=selected_class).order_by(
            "day_of_week", "time_slot__start_time"
        )

        response_http = HttpResponse(content_type="application/pdf")
        filename = f"timetable_{selected_class.name.replace(' ', '_')}_{now().strftime('%Y%m%d')}.pdf"
        response_http["Content-Disposition"] = f'attachment; filename="{filename}"'

        doc = SimpleDocTemplate(
            response_http,
            pagesize=landscape(letter),
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=40,
        )
        elements = []

        styles = getSampleStyleSheet()
        styles.add(
            ParagraphStyle(
                name="CellText",
                parent=styles["Normal"],
                fontSize=10,
                leading=12,
                alignment=1,
                textColor=colors.HexColor("#2C3E50"),
            )
        )
        title_style = ParagraphStyle(
            name="PDFTitle",
            fontSize=26,
            leading=32,
            spaceAfter=20,
            alignment=1,
            fontName="Helvetica-Bold",
            textColor=colors.HexColor("#2980B9"),
        )
        elements.append(Paragraph(f"{selected_class.name} Timetable", title_style))
        elements.append(Spacer(1, 12))

        header = [
            "Time Slot",
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
        ]
        data = [header]

        timeslot_ids = sorted({e.time_slot.id for e in timetable_qs})
        timeslot_map = {}
        for entry in timetable_qs:
            ts = entry.time_slot
            timeslot_map[ts.id] = (
                f"{ts.start_time.strftime('%I:%M %p')} - {ts.end_time.strftime('%I:%M %p')}"
            )

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        schedule = {ts_id: {} for ts_id in timeslot_ids}
        for entry in timetable_qs:
            schedule[entry.time_slot.id][entry.day_of_week] = entry

        for ts_id in timeslot_ids:
            row = [timeslot_map.get(ts_id, "")]
            for day in days:
                entry = schedule[ts_id].get(day)
                if entry:
                    subj = entry.subject.name if entry.subject else ""
                    teach = (
                        entry.teacher.user.username
                        if entry.teacher and hasattr(entry.teacher, "user")
                        else ""
                    )
                    row.append(f"<b>{subj}</b><br/><i>{teach}</i>")
                else:
                    row.append("--")
            data.append(row)

        for i, row in enumerate(data):
            for j, cell in enumerate(row):
                if i == 0:
                    data[i][j] = Paragraph(f"<b>{cell}</b>", styles["Heading4"])
                else:
                    data[i][j] = Paragraph(cell, styles["CellText"])

        col_widths = [doc.width * 0.15] + [doc.width * 0.14] * 6
        table = Table(data, colWidths=col_widths, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3498DB")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 14),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F9F9F9")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F0F8FF")],
                    ),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(table)
        doc.build(elements)

        return response_http
