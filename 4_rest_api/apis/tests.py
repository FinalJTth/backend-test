from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from .models import School, Classroom, Teacher, Student


class BaseAPITestCase(APITestCase):
    """
    Base class for all API tests.

    The setUpTestData method runs once per test class and provides a shared school and
    classroom.
    """

    @classmethod
    def setUpTestData(cls):
        cls.school = School.objects.create(
            name='Central School', short_name='CS', address='1 Main St'
        )
        cls.classroom = Classroom.objects.create(
            school=cls.school, grade=1, room=1
        )

    def setUp(self):
        user = User.objects.create_user(username='tester', password='pass')
        self.client.force_authenticate(user=user)
        # Without this header, DRF's BrowsableAPIRenderer renders HTML for
        # body-less requests (e.g. DELETE), returning 200 instead of 204.
        self.client.defaults['HTTP_ACCEPT'] = 'application/json'


    def make_school(self, name='Other School', short_name='OS', address='99 Other St'):
        return School.objects.create(name=name, short_name=short_name, address=address)

    def make_classroom(self, school=None, grade=2, room=1):
        return Classroom.objects.create(
            school=school or self.school,
            grade=grade,
            room=room,
        )

    def make_teacher(
        self,
        classrooms=None,
        first_name='Alice',
        last_name='Smith',
        gender='female',
    ):
        teacher = Teacher.objects.create(
            first_name=first_name,
            last_name=last_name,
            gender=gender,
        )
        teacher.classroom.set(
            classrooms if classrooms is not None else [self.classroom]
        )
        return teacher

    def make_student(
        self,
        classroom=None,
        first_name='Bob',
        last_name='Jones',
        gender='male',
    ):
        return Student.objects.create(
            classroom=classroom or self.classroom,
            first_name=first_name,
            last_name=last_name,
            gender=gender,
        )


class SchoolListCreateTests(BaseAPITestCase):

    def test_create_school(self):
        data = {'name': 'New School', 'short_name': 'NS', 'address': '2 Side St'}
        response = self.client.post('/api/v1/schools/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(School.objects.count(), 2)

    def test_list_schools(self):
        response = self.client.get('/api/v1/schools/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_by_name_exact(self):
        self.make_school(name='Other School')
        response = self.client.get('/api/v1/schools/?name=Central School')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Central School')

    def test_filter_by_name_exact_no_match(self):
        response = self.client.get('/api/v1/schools/?name=Nonexistent')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_filter_by_name_icontains(self):
        self.make_school(name='Other School')
        response = self.client.get('/api/v1/schools/?name__icontains=central')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Central School')


class SchoolDetailTests(BaseAPITestCase):

    def test_detail_counts_with_no_teachers_or_students(self):
        response = self.client.get(f'/api/v1/schools/{self.school.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['classroom_count'], 1)
        self.assertEqual(response.data['teacher_count'], 0)
        self.assertEqual(response.data['student_count'], 0)

    def test_detail_counts_reflect_related_objects(self):
        extra_classroom = self.make_classroom()
        self.make_teacher(classrooms=[self.classroom, extra_classroom])
        self.make_teacher(classrooms=[self.classroom], first_name='Carol', gender='female')
        self.make_student()
        self.make_student(first_name='Eve', gender='female')
        self.make_student(classroom=extra_classroom, first_name='Frank', gender='male')

        response = self.client.get(f'/api/v1/schools/{self.school.id}/')
        self.assertEqual(response.data['classroom_count'], 2)
        self.assertEqual(response.data['teacher_count'], 2)
        self.assertEqual(response.data['student_count'], 3)

    def test_detail_counts_exclude_other_school(self):
        other_school = self.make_school()
        other_classroom = self.make_classroom(school=other_school)
        self.make_teacher(classrooms=[other_classroom], first_name='Bob', gender='male')
        self.make_student(classroom=other_classroom, first_name='Eve', gender='female')

        response = self.client.get(f'/api/v1/schools/{self.school.id}/')
        self.assertEqual(response.data['teacher_count'], 0)
        self.assertEqual(response.data['student_count'], 0)

    def test_update_school(self):
        data = {'name': 'Updated', 'short_name': 'UP', 'address': 'New Addr'}
        response = self.client.put(
            f'/api/v1/schools/{self.school.id}/', data, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.school.refresh_from_db()
        self.assertEqual(self.school.name, 'Updated')

    def test_delete_school(self):
        school = self.make_school()
        response = self.client.delete(f'/api/v1/schools/{school.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(School.objects.filter(id=school.id).exists())


class ClassroomListCreateTests(BaseAPITestCase):

    def test_create_classroom(self):
        data = {'school': self.school.id, 'grade': 2, 'room': 1}
        response = self.client.post('/api/v1/classrooms/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_filter_by_school(self):
        other_school = self.make_school()
        self.make_classroom(school=other_school, grade=3)

        response = self.client.get(f'/api/v1/classrooms/?school={self.school.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['school'], self.school.id)


class ClassroomDetailTests(BaseAPITestCase):

    def test_detail_lists_teachers_and_students(self):
        self.make_teacher(first_name='Alice')
        self.make_teacher(first_name='Carol')
        self.make_student(first_name='Bob')
        self.make_student(first_name='Dave')

        response = self.client.get(f'/api/v1/classrooms/{self.classroom.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        teacher_names = {t['first_name'] for t in response.data['teachers']}
        student_names = {s['first_name'] for s in response.data['students']}
        self.assertEqual(teacher_names, {'Alice', 'Carol'})
        self.assertEqual(student_names, {'Bob', 'Dave'})

    def test_detail_excludes_other_classroom_members(self):
        other_classroom = self.make_classroom(grade=2)
        self.make_teacher(classrooms=[other_classroom], first_name='Bob', gender='male')
        self.make_student(classroom=other_classroom, first_name='Eve', gender='female')

        response = self.client.get(f'/api/v1/classrooms/{self.classroom.id}/')
        self.assertEqual(len(response.data['teachers']), 0)
        self.assertEqual(len(response.data['students']), 0)

    def test_update_classroom(self):
        data = {'school': self.school.id, 'grade': 5, 'room': 3}
        response = self.client.put(
            f'/api/v1/classrooms/{self.classroom.id}/', data, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.classroom.refresh_from_db()
        self.assertEqual(self.classroom.grade, 5)
        self.assertEqual(self.classroom.room, 3)

    def test_delete_classroom(self):
        classroom = self.make_classroom(grade=3)
        response = self.client.delete(f'/api/v1/classrooms/{classroom.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Classroom.objects.filter(id=classroom.id).exists())


class TeacherListCreateTests(BaseAPITestCase):

    def test_create_teacher(self):
        data = {
            'classrooms': [self.classroom.id],
            'first_name': 'Alice',
            'last_name': 'Smith',
            'gender': 'female',
        }
        response = self.client.post('/api/v1/teachers/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['classrooms'], [self.classroom.id])

    def test_filter_by_school(self):
        # Alice is in TWO classrooms that both belong to self.school.
        # Without distinct() on the M2M JOIN, she would appear twice in results.
        extra_classroom = self.make_classroom(grade=2)
        self.make_teacher(
            first_name='Alice', classrooms=[self.classroom, extra_classroom]
        )
        other_school = self.make_school()
        other_classroom = self.make_classroom(school=other_school)
        self.make_teacher(classrooms=[other_classroom], first_name='Bob', gender='male')

        response = self.client.get(f'/api/v1/teachers/?school={self.school.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Alice')

    def test_filter_by_classroom(self):
        other_classroom = self.make_classroom(grade=2)
        self.make_teacher(first_name='Alice')
        self.make_teacher(classrooms=[other_classroom], first_name='Bob', gender='male')

        response = self.client.get(f'/api/v1/teachers/?classroom={self.classroom.id}')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Alice')

    def test_filter_by_first_name_exact(self):
        self.make_teacher(first_name='Alice')
        self.make_teacher(first_name='Bob', gender='male')

        response = self.client.get('/api/v1/teachers/?first_name=Alice')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Alice')

    def test_filter_by_first_name_icontains(self):
        self.make_teacher(first_name='Alice')
        self.make_teacher(first_name='Bob', gender='male')

        response = self.client.get('/api/v1/teachers/?first_name__icontains=ali')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Alice')

    def test_filter_by_last_name_exact(self):
        self.make_teacher(first_name='Alice', last_name='Smith')
        self.make_teacher(first_name='Bob', last_name='Jones', gender='male')

        response = self.client.get('/api/v1/teachers/?last_name=Smith')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['last_name'], 'Smith')

    def test_filter_by_last_name_icontains(self):
        self.make_teacher(first_name='Alice', last_name='Smith')
        self.make_teacher(first_name='Bob', last_name='Jones', gender='male')

        response = self.client.get('/api/v1/teachers/?last_name__icontains=smi')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['last_name'], 'Smith')

    def test_filter_by_gender(self):
        self.make_teacher(first_name='Alice', gender='female')
        self.make_teacher(first_name='Bob', gender='male')

        response = self.client.get('/api/v1/teachers/?gender=female')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Alice')


class TeacherDetailTests(BaseAPITestCase):

    def test_detail_lists_classrooms(self):
        extra_classroom = self.make_classroom(grade=2)
        teacher = self.make_teacher(classrooms=[self.classroom, extra_classroom])

        response = self.client.get(f'/api/v1/teachers/{teacher.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        classroom_ids = {c['id'] for c in response.data['classrooms']}
        self.assertEqual(classroom_ids, {self.classroom.id, extra_classroom.id})

    def test_update_teacher(self):
        extra_classroom = self.make_classroom(grade=2)
        teacher = self.make_teacher()
        data = {
            'classrooms': [self.classroom.id, extra_classroom.id],
            'first_name': 'Updated',
            'last_name': 'Name',
            'gender': 'male',
        }
        response = self.client.put(
            f'/api/v1/teachers/{teacher.id}/', data, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        teacher.refresh_from_db()
        self.assertEqual(teacher.first_name, 'Updated')
        self.assertEqual(set(teacher.classroom.values_list('id', flat=True)),
                         {self.classroom.id, extra_classroom.id})

    def test_delete_teacher(self):
        teacher = self.make_teacher()
        response = self.client.delete(f'/api/v1/teachers/{teacher.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Teacher.objects.filter(id=teacher.id).exists())


class StudentListCreateTests(BaseAPITestCase):

    def test_create_student(self):
        data = {
            'classroom': self.classroom.id,
            'first_name': 'Bob',
            'last_name': 'Jones',
            'gender': 'male',
        }
        response = self.client.post('/api/v1/students/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_filter_by_school(self):
        self.make_student(first_name='Bob')
        other_school = self.make_school()
        other_classroom = self.make_classroom(school=other_school)
        self.make_student(classroom=other_classroom, first_name='Eve', gender='female')

        response = self.client.get(f'/api/v1/students/?school={self.school.id}')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Bob')

    def test_filter_by_classroom(self):
        other_classroom = self.make_classroom(grade=2)
        self.make_student(first_name='Bob')
        self.make_student(classroom=other_classroom, first_name='Eve', gender='female')

        response = self.client.get(f'/api/v1/students/?classroom={self.classroom.id}')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Bob')

    def test_filter_by_first_name_exact(self):
        self.make_student(first_name='Bob')
        self.make_student(first_name='Eve', gender='female')

        response = self.client.get('/api/v1/students/?first_name=Bob')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Bob')

    def test_filter_by_first_name_icontains(self):
        self.make_student(first_name='Bob')
        self.make_student(first_name='Eve', gender='female')

        response = self.client.get('/api/v1/students/?first_name__icontains=bo')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Bob')

    def test_filter_by_last_name_exact(self):
        self.make_student(first_name='Bob', last_name='Jones')
        self.make_student(first_name='Eve', last_name='Doe', gender='female')

        response = self.client.get('/api/v1/students/?last_name=Jones')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['last_name'], 'Jones')

    def test_filter_by_last_name_icontains(self):
        self.make_student(first_name='Bob', last_name='Jones')
        self.make_student(first_name='Eve', last_name='Doe', gender='female')

        response = self.client.get('/api/v1/students/?last_name__icontains=jon')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['last_name'], 'Jones')

    def test_filter_by_gender(self):
        self.make_student(first_name='Bob', gender='male')
        self.make_student(first_name='Eve', gender='female')

        response = self.client.get('/api/v1/students/?gender=male')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['first_name'], 'Bob')


class StudentDetailTests(BaseAPITestCase):

    def test_detail_shows_classroom(self):
        student = self.make_student()

        response = self.client.get(f'/api/v1/students/{student.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['classroom']['id'], self.classroom.id)
        self.assertEqual(response.data['classroom']['grade'], self.classroom.grade)

    def test_update_student(self):
        other_classroom = self.make_classroom(grade=2)
        student = self.make_student()
        data = {
            'classroom': other_classroom.id,
            'first_name': 'Updated',
            'last_name': 'Name',
            'gender': 'female',
        }
        response = self.client.put(
            f'/api/v1/students/{student.id}/', data, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        student.refresh_from_db()
        self.assertEqual(student.first_name, 'Updated')
        self.assertEqual(student.classroom_id, other_classroom.id)

    def test_delete_student(self):
        student = self.make_student()
        response = self.client.delete(f'/api/v1/students/{student.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Student.objects.filter(id=student.id).exists())


class BoundaryTests(BaseAPITestCase):
    NONEXISTENT_ID = 99999

    # Missing required fields

    def test_create_school_missing_fields_returns_400(self):
        response = self.client.post('/api/v1/schools/', {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('name', response.data)

    def test_create_classroom_missing_fields_returns_400(self):
        response = self.client.post('/api/v1/classrooms/', {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('school', response.data)

    def test_create_teacher_missing_fields_returns_400(self):
        response = self.client.post('/api/v1/teachers/', {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('first_name', response.data)

    def test_create_student_missing_fields_returns_400(self):
        response = self.client.post('/api/v1/students/', {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('classroom', response.data)

    # Field value constraints

    def test_create_school_short_name_too_long_returns_400(self):
        data = {'name': 'Test', 'short_name': 'X' * 21, 'address': '1 St'}
        response = self.client.post('/api/v1/schools/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('short_name', response.data)

    def test_create_teacher_invalid_gender_returns_400(self):
        data = {
            'classrooms': [self.classroom.id],
            'first_name': 'Alice',
            'last_name': 'Smith',
            'gender': 'invalid_value',
        }
        response = self.client.post('/api/v1/teachers/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('gender', response.data)

    def test_create_student_invalid_gender_returns_400(self):
        data = {
            'classroom': self.classroom.id,
            'first_name': 'Bob',
            'last_name': 'Jones',
            'gender': 'invalid_value',
        }
        response = self.client.post('/api/v1/students/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('gender', response.data)

    # Non-existent related object references

    def test_create_classroom_with_nonexistent_school_returns_400(self):
        data = {'school': self.NONEXISTENT_ID, 'grade': 1, 'room': 1}
        response = self.client.post('/api/v1/classrooms/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('school', response.data)

    def test_create_teacher_with_nonexistent_classroom_returns_400(self):
        data = {
            'classrooms': [self.NONEXISTENT_ID],
            'first_name': 'Alice',
            'last_name': 'Smith',
            'gender': 'female',
        }
        response = self.client.post('/api/v1/teachers/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('classrooms', response.data)

    def test_create_student_with_nonexistent_classroom_returns_400(self):
        data = {
            'classroom': self.NONEXISTENT_ID,
            'first_name': 'Bob',
            'last_name': 'Jones',
            'gender': 'male',
        }
        response = self.client.post('/api/v1/students/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('classroom', response.data)

    # Non-existent resource

    def test_retrieve_nonexistent_school_returns_404(self):
        response = self.client.get(f'/api/v1/schools/{self.NONEXISTENT_ID}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_nonexistent_classroom_returns_404(self):
        response = self.client.get(f'/api/v1/classrooms/{self.NONEXISTENT_ID}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_nonexistent_teacher_returns_404(self):
        response = self.client.get(f'/api/v1/teachers/{self.NONEXISTENT_ID}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_nonexistent_student_returns_404(self):
        response = self.client.get(f'/api/v1/students/{self.NONEXISTENT_ID}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_nonexistent_resource_returns_404(self):
        response = self.client.delete(f'/api/v1/schools/{self.NONEXISTENT_ID}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # Filters with no matches

    def test_filter_by_nonexistent_school_returns_empty_list(self):
        response = self.client.get(f'/api/v1/students/?school={self.NONEXISTENT_ID}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_filter_by_nonexistent_classroom_returns_400(self):
        # classroom uses ModelChoiceFilter (auto-generated), which validates the ID
        # exists — unlike the school NumberFilter which silently returns an empty list.
        response = self.client.get(f'/api/v1/teachers/?classroom={self.NONEXISTENT_ID}')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_name_icontains_no_match_returns_empty_list(self):
        response = self.client.get('/api/v1/schools/?name__icontains=zzznomatch')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
