from django.urls import path
from . import views

urlpatterns = [
    path('symptom-check/',      views.SymptomCheckView.as_view(),       name='ai-symptom-check'),
    path('malaria-detection/',  views.MalariaDetectionView.as_view(),   name='ai-malaria'),
    path('skin-analysis/',      views.SkinAnalysisView.as_view(),       name='ai-skin'),
    path('ocr-prescription/',   views.OCRPrescriptionView.as_view(),    name='ai-ocr'),
    path('lab-result/',         views.LabResultAnalysisView.as_view(),  name='ai-lab'),
    path('history/',            views.DiagnosisHistoryView.as_view(),   name='ai-history'),
]
