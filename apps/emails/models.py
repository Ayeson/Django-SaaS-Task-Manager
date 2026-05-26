from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Email(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('pending', 'Pending Send'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('confirmed', 'Confirmed'),
    ]

    id = models.BigAutoField(primary_key=True)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_emails')
    recipient_email = models.EmailField()
    recipient_name = models.CharField(max_length=255, blank=True, null=True)
    subject = models.CharField(max_length=255)
    body = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    confirmed_at = models.DateTimeField(blank=True, null=True)
    
    # Error tracking
    error_message = models.TextField(blank=True, null=True)
    
    # Metadata
    is_confirmation = models.BooleanField(default=False, help_text="Whether this is a confirmation email")
    parent_email = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='confirmations',
        help_text="Parent email this confirmation belongs to"
    )

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['sender', '-created_at']),
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['recipient_email']),
        ]

    def __str__(self):
        return f"{self.subject} -> {self.recipient_email} ({self.status})"

    def mark_sent(self):
        """Mark email as sent"""
        self.status = 'sent'
        self.sent_at = timezone.now()
        self.save(update_fields=['status', 'sent_at'])

    def mark_confirmed(self):
        """Mark email as confirmed"""
        self.status = 'confirmed'
        self.confirmed_at = timezone.now()
        self.save(update_fields=['status', 'confirmed_at'])

    def mark_failed(self, error_msg):
        """Mark email as failed with error message"""
        self.status = 'failed'
        self.error_message = error_msg
        self.save(update_fields=['status', 'error_message'])
