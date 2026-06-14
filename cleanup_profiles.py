import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'cameradoc.settings'
import django
django.setup()
from django.db import connection
with connection.cursor() as cur:
    cur.execute("DELETE FROM doctor_profiles WHERE first_name = '' AND last_name = ''")
    cur.execute("DELETE FROM patient_profiles WHERE first_name = '' AND last_name = ''")
    cur.execute('COMMIT')
print('ok')
