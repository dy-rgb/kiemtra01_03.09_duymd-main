from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.shortcuts import get_object_or_404
from .models import Customer, SearchHistory
from .serializers import (
    CustomerRegistrationSerializer,
    CustomerLoginSerializer,
    CustomerSerializer,
    ProductSearchResultSerializer,
    SearchHistorySerializer
)
from .services import (
    initialize_customer_cart,
    search_products,
    get_product_details,
    ServiceCommunicationError
)
import logging

logger = logging.getLogger(__name__)


class CustomerRegistrationView(generics.CreateAPIView):
    """
    Register a new customer account
    Automatically initializes an empty cart in cart-service
    """
    queryset = Customer.objects.all()
    serializer_class = CustomerRegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Create customer
        customer = serializer.save()
        
        # Try to initialize cart in cart-service
        cart_initialization_error = None
        try:
            cart_response = initialize_customer_cart(customer)
            customer.cart_initialized = True
            
            # Extract cart ID from response
            if 'data' in cart_response and 'cart_id' in cart_response['data']:
                customer.cart_service_id = cart_response['data'].get('cart_id')
            
            customer.save()
            logger.info(f"Cart initialized for customer {customer.email}")
            
        except ServiceCommunicationError as e:
            cart_initialization_error = str(e)
            logger.warning(f"Failed to initialize cart for customer {customer.email}: {cart_initialization_error}")
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(customer)
        
        response_data = {
            'success': True,
            'customer': CustomerSerializer(customer).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'cart_initialized': customer.cart_initialized
        }
        
        if cart_initialization_error:
            response_data['cart_error'] = cart_initialization_error
        
        return Response(response_data, status=status.HTTP_201_CREATED)


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom login endpoint using JWT
    Returns tokens and customer information
    """
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            return Response(
                {
                    'success': False,
                    'errors': serializer.errors
                },
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        customer = serializer.validated_data.get('user')
        
        refresh = RefreshToken.for_user(customer)
        
        return Response(
            {
                'success': True,
                'customer': CustomerSerializer(customer).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            },
            status=status.HTTP_200_OK
        )


class CustomerProfileView(generics.RetrieveUpdateAPIView):
    """Get or update customer profile"""
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_products_view(request):
    """
    Search for products across Laptop and Mobile services
    
    Query parameters:
    - q: Search query (required)
    - service_type: 'laptop', 'mobile', or None for both (optional)
    
    Returns:
    - Aggregated search results from both services
    - Saves search history for authenticated user
    """
    query = request.query_params.get('q', '')
    service_type = request.query_params.get('service_type')
    
    if not query or len(query.strip()) < 2:
        return Response(
            {
                'success': False,
                'message': 'Search query must be at least 2 characters'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Validate service_type if provided
        if service_type and service_type not in ['laptop', 'mobile']:
            return Response(
                {
                    'success': False,
                    'message': "service_type must be 'laptop', 'mobile', or omitted"
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Perform search
        results = search_products(query, service_type)
        
        # Save search history
        SearchHistory.objects.create(
            customer=request.user,
            query=query,
            results_count=results['total_results']
        )
        
        logger.info(
            f"Customer {request.user.email} searched for '{query}'. "
            f"Found: {results['total_results']} results"
        )
        
        return Response(
            {
                'success': True,
                'data': results
            },
            status=status.HTTP_200_OK
        )
        
    except ServiceCommunicationError as e:
        error_msg = str(e)
        logger.error(f"Product search failed for query '{query}': {error_msg}")
        
        return Response(
            {
                'success': False,
                'message': f'Search service error: {error_msg}'
            },
            status=status.HTTP_424_FAILED_DEPENDENCY
        )
    except Exception as e:
        error_msg = str(e)
        logger.exception(f"Unexpected error in product search: {error_msg}")
        
        return Response(
            {
                'success': False,
                'message': f'Unexpected error: {error_msg}'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def product_details_view(request):
    """
    Get detailed information about a specific product
    
    Query parameters:
    - service_type: 'laptop' or 'mobile' (required)
    - product_id: Product ID (required)
    
    Returns:
    - Detailed product information from the target service
    """
    service_type = request.query_params.get('service_type')
    product_id = request.query_params.get('product_id')
    
    if not service_type or not product_id:
        return Response(
            {
                'success': False,
                'message': 'service_type and product_id are required'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        product_data = get_product_details(service_type, product_id)
        
        logger.info(
            f"Customer {request.user.email} viewed "
            f"{service_type} product {product_id}"
        )
        
        return Response(
            {
                'success': True,
                'data': product_data
            },
            status=status.HTTP_200_OK
        )
        
    except ServiceCommunicationError as e:
        error_msg = str(e)
        logger.error(
            f"Failed to get {service_type} product {product_id}: {error_msg}"
        )
        
        return Response(
            {
                'success': False,
                'message': f'Product not found: {error_msg}'
            },
            status=status.HTTP_424_FAILED_DEPENDENCY
        )
    except Exception as e:
        error_msg = str(e)
        logger.exception(f"Unexpected error fetching product details: {error_msg}")
        
        return Response(
            {
                'success': False,
                'message': f'Unexpected error: {error_msg}'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_history_view(request):
    """
    Get customer's search history
    
    Optional query parameters:
    - limit: Number of records to return (default: 20, max: 100)
    """
    limit = min(int(request.query_params.get('limit', 20)), 100)
    
    search_history = SearchHistory.objects.filter(
        customer=request.user
    ).order_by('-created_at')[:limit]
    
    serializer = SearchHistorySerializer(search_history, many=True)
    
    return Response(
        {
            'success': True,
            'count': len(serializer.data),
            'data': serializer.data
        },
        status=status.HTTP_200_OK
    )
