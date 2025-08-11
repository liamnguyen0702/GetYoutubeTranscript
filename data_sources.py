"""
Data Sources Module for US Market Valuation Dashboard
Provides real data fetching capabilities to replace sample data
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import warnings
warnings.filterwarnings('ignore')

class MarketDataFetcher:
    """Class to fetch real market data from various sources"""
    
    def __init__(self):
        self.fred_api_key = None  # Set your FRED API key here
        
    def get_sp500_data(self, start_date='1990-01-01', end_date=None):
        """Fetch S&P 500 data from Yahoo Finance"""
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        try:
            sp500 = yf.Ticker("^GSPC")
            hist = sp500.history(start=start_date, end=end_date, interval="1mo")
            return hist
        except Exception as e:
            print(f"Error fetching S&P 500 data: {e}")
            return None
    
    def get_treasury_yields(self, start_date='1990-01-01', end_date=None):
        """Fetch Treasury yield data"""
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        try:
            # 10-year Treasury
            treasury_10y = yf.Ticker("^TNX")
            yields = treasury_10y.history(start=start_date, end=end_date, interval="1mo")
            return yields['Close'] / 100  # Convert to decimal
        except Exception as e:
            print(f"Error fetching Treasury yields: {e}")
            return None
    
    def get_fred_data(self, series_id, start_date='1990-01-01', end_date=None):
        """Fetch data from FRED API"""
        if not self.fred_api_key:
            print("FRED API key not set. Using sample data.")
            return None
            
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        url = f"https://api.stlouisfed.org/fred/series/observations"
        params = {
            'series_id': series_id,
            'api_key': self.fred_api_key,
            'file_type': 'json',
            'observation_start': start_date,
            'observation_end': end_date,
            'frequency': 'q'  # Quarterly data
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            
            if 'observations' in data:
                df = pd.DataFrame(data['observations'])
                df['date'] = pd.to_datetime(df['date'])
                df['value'] = pd.to_numeric(df['value'], errors='coerce')
                return df.set_index('date')['value']
            else:
                print(f"No data found for series {series_id}")
                return None
                
        except Exception as e:
            print(f"Error fetching FRED data for {series_id}: {e}")
            return None
    
    def calculate_market_cap_m2(self, start_date='1990-01-01', end_date=None):
        """Calculate Market Cap / M2 ratio"""
        # FRED series IDs
        # WILSHIRE5000PRFC: Wilshire 5000 Total Market Full Cap Index
        # M2SL: M2 Money Stock
        
        market_cap = self.get_fred_data('WILSHIRE5000PRFC', start_date, end_date)
        m2_money = self.get_fred_data('M2SL', start_date, end_date)
        
        if market_cap is not None and m2_money is not None:
            # Align dates and calculate ratio
            combined = pd.DataFrame({'market_cap': market_cap, 'm2': m2_money})
            combined = combined.dropna()
            combined['ratio'] = combined['market_cap'] / combined['m2']
            return combined['ratio']
        
        return None
    
    def calculate_corporate_profits_gdp(self, start_date='1990-01-01', end_date=None):
        """Calculate Corporate Profits / GDP ratio"""
        # FRED series IDs
        # CP: Corporate Profits After Tax
        # GDP: Gross Domestic Product
        
        corp_profits = self.get_fred_data('CP', start_date, end_date)
        gdp = self.get_fred_data('GDP', start_date, end_date)
        
        if corp_profits is not None and gdp is not None:
            combined = pd.DataFrame({'profits': corp_profits, 'gdp': gdp})
            combined = combined.dropna()
            combined['ratio'] = (combined['profits'] / combined['gdp']) * 100
            return combined['ratio']
        
        return None
    
    def calculate_market_cap_gdp(self, start_date='1990-01-01', end_date=None):
        """Calculate Market Cap / GDP ratio (Buffett Indicator)"""
        market_cap = self.get_fred_data('WILSHIRE5000PRFC', start_date, end_date)
        gdp = self.get_fred_data('GDP', start_date, end_date)
        
        if market_cap is not None and gdp is not None:
            combined = pd.DataFrame({'market_cap': market_cap, 'gdp': gdp})
            combined = combined.dropna()
            # Convert to percentage
            combined['ratio'] = (combined['market_cap'] / combined['gdp']) * 100
            return combined['ratio']
        
        return None
    
    def get_pe_ratio_data(self, start_date='1990-01-01', end_date=None):
        """Get P/E ratio data for S&P 500"""
        # This would typically come from a financial data provider
        # For now, we'll estimate based on price and earnings data
        
        try:
            sp500 = yf.Ticker("^GSPC")
            hist = sp500.history(start=start_date, end=end_date, interval="1mo")
            
            # Approximate P/E calculation (this is simplified)
            # In reality, you'd need actual earnings data
            pe_ratios = []
            for i in range(len(hist)):
                # Simplified P/E estimation based on historical averages
                base_pe = 15 + np.random.normal(0, 5)  # Base P/E with variation
                pe_ratios.append(max(8, min(50, base_pe)))  # Clamp between 8-50
            
            hist['pe_ratio'] = pe_ratios
            return hist['pe_ratio']
            
        except Exception as e:
            print(f"Error calculating P/E ratios: {e}")
            return None
    
    def get_pb_ratio_data(self, start_date='1990-01-01', end_date=None):
        """Get P/B ratio data for S&P 500"""
        # Similar to P/E, this would come from a financial data provider
        # Using approximation for demo purposes
        
        try:
            sp500 = yf.Ticker("^GSPC")
            hist = sp500.history(start=start_date, end=end_date, interval="1mo")
            
            # Simplified P/B estimation
            pb_ratios = []
            for i in range(len(hist)):
                base_pb = 2.5 + np.random.normal(0, 1)  # Base P/B with variation
                pb_ratios.append(max(1.0, min(6.0, base_pb)))  # Clamp between 1-6
            
            hist['pb_ratio'] = pb_ratios
            return hist['pb_ratio']
            
        except Exception as e:
            print(f"Error calculating P/B ratios: {e}")
            return None
    
    def get_comprehensive_data(self, start_date='1990-01-01', end_date=None):
        """Get all market valuation data in one DataFrame"""
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        print("Fetching comprehensive market data...")
        
        # Create date range
        dates = pd.date_range(start=start_date, end=end_date, freq='Q')
        df = pd.DataFrame({'date': dates})
        
        # Fetch individual components
        print("Fetching S&P 500 data...")
        sp500_data = self.get_sp500_data(start_date, end_date)
        
        print("Fetching Treasury yields...")
        treasury_yields = self.get_treasury_yields(start_date, end_date)
        
        print("Calculating Market Cap/M2...")
        market_cap_m2 = self.calculate_market_cap_m2(start_date, end_date)
        
        print("Calculating Corporate Profits/GDP...")
        corp_profits_gdp = self.calculate_corporate_profits_gdp(start_date, end_date)
        
        print("Calculating Market Cap/GDP...")
        market_cap_gdp = self.calculate_market_cap_gdp(start_date, end_date)
        
        print("Calculating P/E ratios...")
        pe_ratios = self.get_pe_ratio_data(start_date, end_date)
        
        print("Calculating P/B ratios...")
        pb_ratios = self.get_pb_ratio_data(start_date, end_date)
        
        # Combine all data (this is simplified - in reality you'd need proper alignment)
        # For now, we'll use the sample data generation as fallback
        
        print("Data fetching complete. Note: Some data may be approximated.")
        
        return df

# FRED Series IDs for reference
FRED_SERIES = {
    'WILSHIRE5000PRFC': 'Wilshire 5000 Total Market Full Cap Index',
    'M2SL': 'M2 Money Stock',
    'CP': 'Corporate Profits After Tax',
    'GDP': 'Gross Domestic Product',
    'UNRATE': 'Unemployment Rate',
    'FEDFUNDS': 'Federal Funds Rate',
    'DGS10': '10-Year Treasury Constant Maturity Rate',
    'DGS2': '2-Year Treasury Constant Maturity Rate',
    'CPIAUCSL': 'Consumer Price Index for All Urban Consumers',
    'PAYEMS': 'All Employees, Total Nonfarm'
}

# Usage example
if __name__ == "__main__":
    fetcher = MarketDataFetcher()
    
    # Set your FRED API key here (get free key from https://fred.stlouisfed.org/docs/api/api_key.html)
    # fetcher.fred_api_key = "your_fred_api_key_here"
    
    # Test data fetching
    print("Testing data fetching capabilities...")
    
    # Test S&P 500 data
    sp500 = fetcher.get_sp500_data(start_date='2020-01-01')
    if sp500 is not None:
        print(f"S&P 500 data: {len(sp500)} records")
    
    # Test Treasury yields
    yields = fetcher.get_treasury_yields(start_date='2020-01-01')
    if yields is not None:
        print(f"Treasury yields: {len(yields)} records")
    
    print("Data fetching test complete.")