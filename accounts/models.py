import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.files.base import ContentFile
import qrcode
from io import BytesIO

class User(AbstractUser):
    is_profile_complete = models.BooleanField(default=False)
    qr_code_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    def __str__(self):
        return self.username

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    department = models.CharField(max_length=100, blank=True)
    job_title = models.CharField(max_length=100, blank=True)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def save(self, *args, **kwargs):
        if not self.qr_code:
            # Generate QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            # Encode the user's secure uuid instead of pk
            qr.add_data(str(self.user.qr_code_id))
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            
            # Save the image to the ImageField
            filename = f"qr_{self.user.username}_{self.user.qr_code_id}.png"
            self.qr_code.save(filename, ContentFile(buffer.getvalue()), save=False)
            
        super().save(*args, **kwargs)
