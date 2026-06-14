from django.db import models
from apps.users.models import User


class Specialty(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon_url    = models.URLField(blank=True)

    class Meta:
        db_table     = "specialties"
        verbose_name_plural = "Specialties"

    def __str__(self):
        return self.name


class DoctorProfile(models.Model):
    GENDERS = [("male","Homme"),("female","Femme"),("other","Autre")]

    user             = models.OneToOneField(User, on_delete=models.CASCADE,
                                            related_name="doctor_profile")
    first_name       = models.CharField(max_length=50, blank=True)
    last_name        = models.CharField(max_length=50, blank=True)
    date_of_birth    = models.DateField(null=True, blank=True)
    gender           = models.CharField(max_length=10, choices=GENDERS, blank=True)
    avatar           = models.ImageField(upload_to="avatars/doctors/", null=True, blank=True)
    license_number   = models.CharField(max_length=50, unique=True)
    specialty        = models.ForeignKey(Specialty, on_delete=models.SET_NULL,
                                         null=True, blank=True, related_name="doctors")
    years_experience = models.IntegerField(default=0)
    bio              = models.TextField(blank=True)
    hospital_name    = models.CharField(max_length=150, blank=True)
    hospital_address = models.CharField(max_length=255, blank=True)
    city             = models.CharField(max_length=100, blank=True)
    latitude         = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    longitude        = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    urgent_fee       = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    night_fee        = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_available     = models.BooleanField(default=True)
    is_verified      = models.BooleanField(default=False)
    average_rating   = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    total_reviews    = models.IntegerField(default=0)
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    class Meta:
        db_table     = "doctor_profiles"
        verbose_name = "Profil médecin"

    def __str__(self):
        return f"Dr. {self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"Dr. {self.first_name} {self.last_name}".strip()


class DoctorLanguage(models.Model):
    doctor   = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name="languages")
    language = models.CharField(max_length=30)

    class Meta:
        db_table = "doctor_languages"


class DoctorSubSpecialty(models.Model):
    doctor       = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name="subspecialties")
    subspecialty = models.CharField(max_length=100)

    class Meta:
        db_table = "doctor_subspecialties"


class DoctorDiploma(models.Model):
    doctor        = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name="diplomas")
    title         = models.CharField(max_length=150)
    institution   = models.CharField(max_length=150, blank=True)
    year_obtained = models.IntegerField(null=True, blank=True)
    document      = models.FileField(upload_to="documents/diplomas/", null=True, blank=True)

    class Meta:
        db_table = "doctor_diplomas"


class DoctorAvailability(models.Model):
    DAYS = [(0,"Lundi"),(1,"Mardi"),(2,"Mercredi"),(3,"Jeudi"),
            (4,"Vendredi"),(5,"Samedi"),(6,"Dimanche")]

    doctor     = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name="availabilities")
    day_of_week= models.IntegerField(choices=DAYS)
    start_time = models.TimeField()
    end_time   = models.TimeField()
    is_active  = models.BooleanField(default=True)

    class Meta:
        db_table = "doctor_availabilities"
        ordering = ["day_of_week", "start_time"]

    def __str__(self):
        return f"{self.doctor} — {self.get_day_of_week_display()} {self.start_time}-{self.end_time}"
