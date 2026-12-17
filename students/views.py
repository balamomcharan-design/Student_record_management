from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from students.forms import StudentForm
from students.models import Student


def student_list(request):
    query = request.GET.get("q", "").strip()
    students = Student.objects.all()
    if query:
        students = students.filter(
            Q(student_name__icontains=query) | Q(roll_number__icontains=query)
        )

    return render(
        request,
        "student_list.html",
        {
            "students": students.order_by("roll_number"),
            "total_students": Student.objects.count(),
            "query": query,
        },
    )


def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student added successfully.")
            return redirect("students:student_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm()

    return render(
        request,
        "add_student.html",
        {"form": form},
    )


def edit_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student updated successfully.")
            return redirect("students:student_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm(instance=student)

    return render(
        request,
        "edit_student.html",
        {"form": form, "student": student},
    )


@require_POST
def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    student.delete()
    messages.success(request, "Student deleted successfully.")
    return redirect("students:student_list")
