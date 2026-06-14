import django_filters
from .models import HealthFacility


class FacilityFilter(django_filters.FilterSet):
    city          = django_filters.CharFilter(lookup_expr="icontains")
    type          = django_filters.ChoiceFilter(choices=HealthFacility.TYPES)
    has_emergency = django_filters.BooleanFilter()
    is_open_24h   = django_filters.BooleanFilter()
    region        = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model  = HealthFacility
        fields = ["city","type","has_emergency","is_open_24h","region"]
