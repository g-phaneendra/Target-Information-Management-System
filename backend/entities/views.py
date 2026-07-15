from rest_framework.generics import ListAPIView

from .models import Entity
from .serializers import EntitySerializer


class EntityListView(ListAPIView):
    queryset = Entity.objects.all()
    serializer_class = EntitySerializer
    pagination_class = None
