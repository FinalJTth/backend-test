from rest_framework.viewsets import ModelViewSet
from ...models import Classroom
from ...serializers import ClassroomSerializer, ClassroomDetailSerializer
from ...filters import ClassroomFilter


class ClassroomViewSet(ModelViewSet):
    queryset = Classroom.objects.all()
    filterset_class = ClassroomFilter

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ClassroomDetailSerializer
        return ClassroomSerializer