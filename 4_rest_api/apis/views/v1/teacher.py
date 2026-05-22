from rest_framework.viewsets import ModelViewSet
from ...models import Teacher
from ...serializers import TeacherSerializer, TeacherDetailSerializer
from ...filters import TeacherFilter


class TeacherViewSet(ModelViewSet):
    queryset = Teacher.objects.all()
    filterset_class = TeacherFilter

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return TeacherDetailSerializer
        return TeacherSerializer