"""
Quick launcher for the US Market Valuation Dashboard
Run this file to start the dashboard with proper configuration
"""

import subprocess
import sys
import os

def check_requirements():
    """Check if required packages are installed"""
    required_packages = [
        'streamlit',
        'pandas',
        'numpy',
        'plotly',
        'yfinance'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n📦 Please install requirements:")
        print("   pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed!")
    return True

def run_dashboard():
    """Run the Streamlit dashboard"""
    if not check_requirements():
        return
    
    print("🚀 Starting US Market Valuation Dashboard...")
    print("📊 Dashboard will open in your browser at: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the dashboard")
    print("-" * 60)
    
    try:
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "us_market_valuation_dashboard.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n⏹️  Dashboard stopped by user")
    except Exception as e:
        print(f"❌ Error running dashboard: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("🎯 US MARKET VALUATION DASHBOARD LAUNCHER")
    print("=" * 60)
    
    # Check if main dashboard file exists
    if not os.path.exists("us_market_valuation_dashboard.py"):
        print("❌ Dashboard file not found!")
        print("   Make sure 'us_market_valuation_dashboard.py' is in the current directory")
        sys.exit(1)
    
    run_dashboard()