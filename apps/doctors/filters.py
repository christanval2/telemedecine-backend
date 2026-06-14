import django_filters
from .models import DoctorProfile


class DoctorFilter(django_filters.FilterSet):
    city             = django_filters.CharFilter(lookup_expr="icontains")
    specialty        = django_filters.NumberFilter(field_name="specialty__id")
    min_fee          = django_filters.NumberFilter(field_name="consultation_fee", lookup_expr="gte")
    max_fee          = django_filters.NumberFilter(field_name="consultation_fee", lookup_expr="lte")
    is_available     = django_filters.BooleanFilter()
    min_rating       = django_filters.NumberFilter(field_name="average_rating", lookup_expr="gte")
    language         = django_filters.CharFilter(field_name="languages__language", lookup_expr="icontains")

    class Meta:
        model  = DoctorProfile
        fields = ["city","specialty","is_available"]
