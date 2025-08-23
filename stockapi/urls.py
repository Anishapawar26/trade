from django.urls import path
from .views import RunStockSignalsView, RunOLHCVAPI, RunStockIndicatorsView, RunSignalRecommendationAPI

urlpatterns = [
    path('stock-signals/', RunStockSignalsView.as_view(), name='stock-signals'),
    path('signal-logic/', RunSignalRecommendationAPI.as_view(), name='signal-logic'),
    path('ohlcv/', RunOLHCVAPI.as_view(), name='ohlcv'),
    path('indicators/', RunStockIndicatorsView.as_view(), name='indicators'),
    
]
