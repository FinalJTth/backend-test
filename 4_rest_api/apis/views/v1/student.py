from rest_framework.viewsets import ModelViewSet
from ...models import Student
from ...serializers import StudentSerializer, StudentDetailSerializer
from ...filters import StudentFilter


class StudentViewSet(ModelViewSet):
    queryset = Student.objects.all()
    filterset_class = StudentFilter

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return StudentDetailSerializer
        return StudentSerializer