from rest_framework.viewsets import ModelViewSet
from ...models import School
from ...serializers import SchoolSerializer, SchoolDetailSerializer
from ...filters import SchoolFilter


class SchoolViewSet(ModelViewSet):
    queryset = School.objects.all()
    filterset_class = SchoolFilter

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return SchoolDetailSerializer
        return SchoolSerializer