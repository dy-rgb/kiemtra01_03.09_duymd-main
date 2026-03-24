from rest_framework import generics
from .models import Mobile
from .serializers import MobileSerializer


class MobileListCreateView(generics.ListCreateAPIView):
    queryset = Mobile.objects.all()
    serializer_class = MobileSerializer
