from django.test import TestCase
from django.urls import reverse

from students.forms import StudentForm
from students.models import Student


class StudentFormTests(TestCase):
    def test_form_has_all_student_fields_and_validates_marks(self):
        self.assertEqual(
            set(StudentForm().fields),
            {
                "roll_number",
                "student_name",
                "age",
                "gender",
                "department",
                "email",
                "phone",
                "marks",
            },
        )
        self.assertEqual(
            list(StudentForm().fields["gender"].choices)[1:],
            [("Male", "Male"), ("Female", "Female"), ("Other", "Other")],
        )

        form_data = {
            "roll_number": "STU-001",
            "student_name": "Taylor Student",
            "age": 20,
            "gender": "Other",
            "department": "Science",
            "email": "taylor@example.com",
            "phone": "555-0100",
            "marks": "100.01",
        }
        self.assertFalse(StudentForm(data=form_data).is_valid())


class StudentViewsTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            roll_number="STU-001",
            student_name="Alex Morgan",
            age=20,
            gender="Other",
            department="Science",
            email="alex@example.com",
            phone="555-0100",
            marks="91.50",
        )

    def test_list_searches_name_case_insensitively_and_roll_number(self):
        name_response = self.client.get(reverse("students:student_list"), {"q": "aLeX"})
        self.assertContains(name_response, "Alex Morgan")

        roll_response = self.client.get(reverse("students:student_list"), {"q": "stu-001"})
        self.assertContains(roll_response, "STU-001")

    def test_add_and_edit_student(self):
        form_data = {
            "roll_number": "STU-002",
            "student_name": "Jamie Lee",
            "age": 19,
            "gender": "Female",
            "department": "Arts",
            "email": "jamie@example.com",
            "phone": "555-0101",
            "marks": "88.00",
        }
        add_response = self.client.post(reverse("students:add_student"), form_data)
        self.assertRedirects(add_response, reverse("students:student_list"))
        student = Student.objects.get(roll_number="STU-002")

        form_data["student_name"] = "Jamie Taylor"
        edit_response = self.client.post(
            reverse("students:edit_student", args=[student.pk]),
            form_data,
        )
        self.assertRedirects(edit_response, reverse("students:student_list"))
        student.refresh_from_db()
        self.assertEqual(student.student_name, "Jamie Taylor")

    def test_delete_requires_post(self):
        url = reverse("students:delete_student", args=[self.student.pk])

        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

        response = self.client.post(url)
        self.assertRedirects(response, reverse("students:student_list"))
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())
