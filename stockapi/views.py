from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from stockapi.scripts import (
    stock_data_with_signals,
    stock_signals as signal_script,
    stocks_olhcv_100_days as olhcv_script,
    stock_data_with_indicators
)


class RunStockSignalsView(APIView):
    def get(self, request):
        result = stock_data_with_signals.stock_data_with_signals()
        return Response(result, status=status.HTTP_200_OK)


class RunSignalAPI(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        symbol = request.query_params.get('symbol', 'TCS.NS')
        result = signal_script.stock_signal(symbol)
        return Response({"status": "success", "symbol": symbol}, status=status.HTTP_200_OK)


class RunOLHCVAPI(APIView):
    def get(self, request):
        result = olhcv_script.run_olhcv_fetch()
        return Response(result, status=status.HTTP_200_OK)


class RunStockIndicatorsView(APIView):
    def get(self, request):
        symbol = request.query_params.get("symbol", "HDFC.NS")
        result = stock_data_with_indicators.run_stock_data_with_indicators(symbol=symbol)
        return Response(result, status=status.HTTP_200_OK)
