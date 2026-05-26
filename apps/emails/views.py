from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Email
from .serializers import EmailSerializer, EmailCreateSerializer, SendEmailSerializer
from .tasks import send_email_task

class EmailViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing emails and sending them with automatic confirmation.
    
    Endpoints:
    - GET /emails/ - List all emails for the current user
    - POST /emails/ - Create a new email draft
    - GET /emails/{id}/ - Retrieve email details
    - PUT /emails/{id}/ - Update email
    - DELETE /emails/{id}/ - Delete email
    - POST /emails/{id}/send/ - Send email and trigger confirmation
    - GET /emails/{id}/confirmations/ - List confirmation emails
    """
    
    serializer_class = EmailSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'recipient_email']
    search_fields = ['subject', 'recipient_email', 'recipient_name']
    ordering_fields = ['created_at', 'sent_at', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        """Only show emails belonging to the current user"""
        return Email.objects.filter(sender=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return EmailCreateSerializer
        elif self.action == 'send_email':
            return SendEmailSerializer
        return EmailSerializer

    def perform_create(self, serializer):
        """Create email with current user as sender"""
        serializer.save(sender=self.request.user, status='draft')

    @action(detail=True, methods=['post'])
    def send_email(self, request, pk=None):
        """
        Send an email and automatically trigger confirmation.
        
        Usage:
        POST /emails/{id}/send/
        """
        email = self.get_object()
        
        if email.status not in ['draft', 'pending']:
            return Response(
                {'error': f'Email is {email.status}, cannot send.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Update status to pending
            email.status = 'pending'
            email.save(update_fields=['status'])
            
            # Queue email send task
            send_email_task.delay(email.id)
            
            return Response(
                {
                    'message': 'Email queued for sending',
                    'email_id': email.id,
                    'status': 'pending'
                },
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {'error': f'Failed to queue email: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['get'])
    def confirmations(self, request, pk=None):
        """
        List all confirmation emails sent for this email.
        
        Usage:
        GET /emails/{id}/confirmations/
        """
        email = self.get_object()
        confirmations = email.confirmations.filter(is_confirmation=True)
        serializer = self.get_serializer(confirmations, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Get email statistics for the current user.
        
        Usage:
        GET /emails/stats/
        """
        queryset = self.get_queryset()
        stats = {
            'total': queryset.count(),
            'draft': queryset.filter(status='draft').count(),
            'pending': queryset.filter(status='pending').count(),
            'sent': queryset.filter(status='sent').count(),
            'confirmed': queryset.filter(status='confirmed').count(),
            'failed': queryset.filter(status='failed').count(),
        }
        return Response(stats)
