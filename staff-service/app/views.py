from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Staff, ImportLog
from .serializers import (
    StaffSerializer, 
    ImportLogSerializer, 
    InventoryImportSerializer
)
from .services import (
    update_product_stock,
    verify_staff_permission,
    InterServiceCommunicationError
)
import logging

logger = logging.getLogger(__name__)


class StaffListCreateView(generics.ListCreateAPIView):
    """List and create staff members"""
    queryset = Staff.objects.all()
    serializer_class = StaffSerializer


class ImportLogListView(generics.ListAPIView):
    """List all inventory import logs"""
    queryset = ImportLog.objects.all()
    serializer_class = ImportLogSerializer


class StaffImportLogsView(generics.ListAPIView):
    """List import logs for a specific staff member"""
    serializer_class = ImportLogSerializer
    
    def get_queryset(self):
        staff_id = self.kwargs.get('staff_id')
        return ImportLog.objects.filter(staff_id=staff_id)


@api_view(['POST'])
def import_inventory(request):
    """
    Import inventory and update stock in Laptop or Mobile service
    
    Expected payload:
    {
        "staff_id": 1,
        "service_type": "laptop",  # or "mobile"
        "product_id": 1,
        "product_name": "Dell XPS 13",
        "quantity": 10,
        "notes": "New shipment received"
    }
    """
    serializer = InventoryImportSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {
                'success': False,
                'errors': serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Extract validated data
        staff_id = serializer.validated_data.get('staff_id')
        service_type = serializer.validated_data.get('service_type')
        product_id = serializer.validated_data.get('product_id')
        product_name = serializer.validated_data.get('product_name')
        quantity = serializer.validated_data.get('quantity')
        notes = serializer.validated_data.get('notes', '')
        
        # Check staff exists and has permission
        staff = get_object_or_404(Staff, id=staff_id)
        
        is_authorized, auth_message = verify_staff_permission(staff)
        if not is_authorized:
            logger.warning(f"Unauthorized import attempt by staff {staff_id}: {auth_message}")
            return Response(
                {
                    'success': False,
                    'message': auth_message
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Create import log with pending status
        import_log = ImportLog.objects.create(
            staff=staff,
            service_type=service_type,
            product_id=product_id,
            product_name=product_name,
            quantity=quantity,
            notes=notes,
            status='pending'
        )
        
        # Try to update stock in the target service
        try:
            api_response = update_product_stock(service_type, product_id, quantity)
            
            # Update log to success and store response
            import_log.status = 'success'
            import_log.api_response = api_response
            import_log.save()
            
            logger.info(
                f"Inventory import successful. Staff: {staff.full_name}, "
                f"Service: {service_type}, Product: {product_name}, Qty: {quantity}"
            )
            
            return Response(
                {
                    'success': True,
                    'message': 'Inventory import successful',
                    'import_log': ImportLogSerializer(import_log).data
                },
                status=status.HTTP_200_OK
            )
            
        except InterServiceCommunicationError as e:
            # Update log to failed and store error message
            error_message = str(e)
            import_log.status = 'failed'
            import_log.api_response = {'error': error_message}
            import_log.notes = f"{notes}\n[Error: {error_message}]" if notes else f"[Error: {error_message}]"
            import_log.save()
            
            logger.error(
                f"Inventory import failed. Staff: {staff.full_name}, "
                f"Service: {service_type}, Error: {error_message}"
            )
            
            return Response(
                {
                    'success': False,
                    'message': f'Failed to update stock: {error_message}',
                    'import_log': ImportLogSerializer(import_log).data
                },
                status=status.HTTP_424_FAILED_DEPENDENCY
            )
    
    except Exception as e:
        logger.exception(f"Unexpected error during inventory import: {str(e)}")
        return Response(
            {
                'success': False,
                'message': f'Unexpected error: {str(e)}'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
