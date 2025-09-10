from django.db import models
import uuid

class QRLink(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product_id = models.UUIDField(default=uuid.uuid4, editable=False)
    product_name = models.CharField(null=False, blank=True, max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.product_id} - {self.product_name} -- {self.created_at}"