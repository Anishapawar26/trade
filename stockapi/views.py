# # from rest_framework.views import APIView
# # from rest_framework.response import Response
# # from rest_framework import status
# # from rest_framework.permissions import AllowAny

# # from stockapi.scripts import (
# #     stock_data_with_signals,
# #     signals_recommendation as signal_script,
# #     stocks_olhcv_100_days as olhcv_script,
# #     stock_data_with_indicators
# # )


# # class RunStockSignalsView(APIView):
# #     def get(self, request):
# #         result = stock_data_with_signals.stock_data_with_signals()
# #         return Response(result, status=status.HTTP_200_OK)


# # class RunSignalAPI(APIView):
# #     permission_classes = [AllowAny]

# #     def get(self, request):
# #         symbol = request.query_params.get('symbol', 'TCS.NS')
# #         result = signal_script.stock_signal(symbol)
# #         return Response({"status": "success", "symbol": symbol}, status=status.HTTP_200_OK)


# # class RunOLHCVAPI(APIView):
# #     def get(self, request):
# #         result = olhcv_script.run_olhcv_fetch()
# #         return Response(result, status=status.HTTP_200_OK)


# # class RunStockIndicatorsView(APIView):
# #     def get(self, request):
# #         symbol = request.query_params.get("symbol", "HDFC.NS")
# #         result = stock_data_with_indicators.run_stock_data_with_indicators(symbol=symbol)
# #         return Response(result, status=status.HTTP_200_OK)




# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from rest_framework.permissions import AllowAny

# from stockapi.scripts import (
#     stock_data_with_signals,
#     signals_recommendation as signal_script,
#     stocks_olhcv_100_days as olhcv_script,
#     stock_data_with_indicators
# )


# class RunStockSignalsView(APIView):
#     def get(self, request):
#         result = stock_data_with_signals.stock_data_with_signals()
#         return Response(result, status=status.HTTP_200_OK)


# class RunSignalAPI(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request):
#         # Define the list of symbols directly within the API endpoint
#         # Or, if signal_script.stock_signal could accept a list, you might pass it differently.
#         # For this setup, we'll hardcode the list here or import it if it's defined in signal_script.
#         # Assuming the symbols_to_analyze list is now internal to how 'signal_script' handles multiple calls,
#         # or you define it here. For simplicity, let's assume it's defined directly in the script for now.
        
#         # If you want to process a specific symbol, you can still use the query param:
#         specific_symbol = request.query_params.get('symbol')
        
#         if specific_symbol:
#             # Process only the specified symbol
#             print(f"--- Processing specific symbol: {specific_symbol} ---")
#             signal_script.stock_signal(symbol=specific_symbol, intervals=["1d", "15m"])
#             return Response({"status": "success", "message": f"Analysis initiated for {specific_symbol}"}, status=status.HTTP_200_OK)
#         else:
#             # Process all predefined symbols
#             symbols_to_analyze = [
#                 "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
#                 "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
#                 "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
#             ]
#             intervals_to_analyze = ["1d", "15m"] 

#             print(f"Starting analysis for {len(symbols_to_analyze)} symbols across intervals: {intervals_to_analyze}\n")
            
#             all_results_summary = []
#             for symbol in symbols_to_analyze:
#                 print(f"--- Processing {symbol} ---")
#                 try:
#                     # The stock_signal function performs the data fetching, calculation, and Supabase upload.
#                     # It returns None as per its current implementation, so we capture the status.
#                     signal_script.stock_signal(symbol=symbol, intervals=intervals_to_analyze)
#                     all_results_summary.append({"symbol": symbol, "status": "success"})
#                     print(f"--- Finished processing {symbol} ---\n")
#                 except Exception as e:
#                     all_results_summary.append({"symbol": symbol, "status": "failed", "error": str(e)})
#                     print(f"--- Failed to process {symbol}: {e} ---\n")
            
#             print("All symbol analysis complete!")
#             return Response({"status": "success", "message": "Analysis initiated for all predefined symbols.", "details": all_results_summary}, status=status.HTTP_200_OK)


# class RunOLHCVAPI(APIView):
#     def get(self, request):
#         result = olhcv_script.run_olhcv_fetch()
#         return Response(result, status=status.HTTP_200_OK)


# class RunStockIndicatorsView(APIView):
#     def get(self, request):
#         symbol = request.query_params.get("symbol", "HDFC.NS")
#         result = stock_data_with_indicators.run_stock_data_with_indicators(symbol=symbol)
#         return Response(result, status=status.HTTP_200_OK)




from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from stockapi.scripts import (
    stock_data_with_signals,
    signals_recommendation as signal_script,
    stocks_olhcv_100_days as olhcv_script,
    stock_data_with_indicators
)


class RunStockSignalsView(APIView):
    permission_classes = [AllowAny] # Added permission class for consistency

    def get(self, request):
        specific_symbol = request.query_params.get('symbol')
        intervals_to_use = ["1d", "15m"] # Define intervals here or get from request

        if specific_symbol:
            # Process only the specified symbol
            print(f"--- Processing specific symbol: {specific_symbol} for stock_data_with_signals ---")
            result = stock_data_with_signals.stock_data_with_signals(symbol=specific_symbol, intervals=intervals_to_use)
            return Response(result, status=status.HTTP_200_OK)
        else:
            # Process all predefined symbols
            symbols_to_process = [
                "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
                "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
                "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
            ]
            
            print(f"Starting stock_data_with_signals for {len(symbols_to_process)} symbols across intervals: {intervals_to_use}\n")
            
            all_results_summary = []
            for symbol in symbols_to_process:
                print(f"--- Processing {symbol} ---")
                try:
                    result = stock_data_with_signals.stock_data_with_signals(symbol=symbol, intervals=intervals_to_use)
                    all_results_summary.append({"symbol": symbol, "status": "success", "message": result.get('message', 'Processed successfully')})
                    print(f"--- Finished processing {symbol} ---\n")
                except Exception as e:
                    all_results_summary.append({"symbol": symbol, "status": "failed", "error": str(e)})
                    print(f"--- Failed to process {symbol}: {e} ---\n")
            
            print("All symbol stock_data_with_signals complete!")
            return Response({"status": "success", "message": "Stock data with signals initiated for all predefined symbols.", "details": all_results_summary}, status=status.HTTP_200_OK)


class RunSignalRecommendationAPI(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        specific_symbol = request.query_params.get('symbol')
        
        if specific_symbol:
            print(f"--- Processing specific symbol: {specific_symbol} ---")
            # Assuming signal_script.stock_signal can take intervals
            signal_script.stock_signal(symbol=specific_symbol, intervals=["1d", "15m"]) 
            return Response({"status": "success", "message": f"Analysis initiated for {specific_symbol}"}, status=status.HTTP_200_OK)
        else:
            symbols_to_analyze = [
                "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
                "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
                "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
            ]
            intervals_to_analyze = ["1d", "15m"] 

            print(f"Starting analysis for {len(symbols_to_analyze)} symbols across intervals: {intervals_to_analyze}\n")
            
            all_results_summary = []
            for symbol in symbols_to_analyze:
                print(f"--- Processing {symbol} ---")
                try:
                    signal_script.stock_signal(symbol=symbol, intervals=intervals_to_analyze)
                    all_results_summary.append({"symbol": symbol, "status": "success"})
                    print(f"--- Finished processing {symbol} ---\n")
                except Exception as e:
                    all_results_summary.append({"symbol": symbol, "status": "failed", "error": str(e)})
                    print(f"--- Failed to process {symbol}: {e} ---\n")
            
            print("All symbol analysis complete!")
            return Response({"status": "success", "message": "Analysis initiated for all predefined symbols.", "details": all_results_summary}, status=status.HTTP_200_OK)


class RunOLHCVAPI(APIView):
    def get(self, request):
        result = olhcv_script.run_olhcv_fetch()
        return Response(result, status=status.HTTP_200_OK)


class RunStockIndicatorsView(APIView):
    def get(self, request):
        symbol = request.query_params.get("symbol", "HDFC.NS")
        result = stock_data_with_indicators.run_stock_data_with_indicators(symbol=symbol)
        return Response(result, status=status.HTTP_200_OK)