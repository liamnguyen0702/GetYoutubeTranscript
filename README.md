# US Market Valuation Dashboard

Dashboard phân tích định giá thị trường chứng khoán Mỹ dựa trên 9 chỉ số quan trọng, được xây dựng theo phân tích từ chương trình "Bàn tròn kinh tế cuối tuần".

## 🎯 Tính năng chính

### 📊 9 Biểu đồ phân tích:
1. **Market Cap/M2** - Tỷ lệ vốn hóa trên cung tiền
2. **US Global Market Share** - Tỷ trọng thị trường Mỹ trong toàn cầu  
3. **Earnings Yield vs Bond Yield** - So sánh lợi suất cổ phiếu và trái phiếu
4. **S&P 500 P/E Ratio** - Chỉ số P/E của S&P 500
5. **Corporate Profits/GDP** - Lợi nhuận doanh nghiệp trên GDP
6. **Market Cap/GDP (Buffett Indicator)** - Chỉ số Buffett
7. **P/B Ratio** - Chỉ số giá trên giá trị sổ sách
8. **CAPE Ratio** - Chỉ số P/E điều chỉnh lạm phát của Shiller
9. **Risk Assessment Summary** - Tổng hợp đánh giá rủi ro

### 🎛️ Tính năng điều khiển:
- **Date Range Selector** - Chọn khoảng thời gian phân tích
- **Real-time Risk Assessment** - Đánh giá rủi ro theo thời gian thực
- **Data Export** - Xuất dữ liệu CSV
- **Interactive Charts** - Biểu đồ tương tác với Plotly

## 🚀 Cài đặt và chạy

### Yêu cầu hệ thống:
- Python 3.8+
- pip

### Cài đặt:

```bash
# Clone repository hoặc tải file
git clone <repository-url>
cd us-market-valuation-dashboard

# Cài đặt dependencies
pip install -r requirements.txt

# Chạy dashboard
streamlit run us_market_valuation_dashboard.py
```

### Chạy trực tiếp:
```bash
streamlit run us_market_valuation_dashboard.py
```

Dashboard sẽ mở tại: `http://localhost:8501`

## 📈 Cách sử dụng

### 1. Overview Panel
- Xem tổng quan các chỉ số hiện tại
- Đánh giá mức độ rủi ro (Low/Medium/High)
- Theo dõi trạng thái thị trường

### 2. Portfolio Allocation
- **Market Cap/M2**: Đo lường mức độ phân bổ vào cổ phiếu
- **US Global Share**: Theo dõi sự tập trung dòng tiền toàn cầu
- **Yield Comparison**: So sánh lợi suất các kênh đầu tư

### 3. Earnings-Based Metrics  
- **P/E Ratio**: Định giá dựa trên lợi nhuận
- **Corporate Profits/GDP**: Sức khỏe lợi nhuận doanh nghiệp
- **Buffett Indicator**: Chỉ số định giá yêu thích của Warren Buffett

### 4. Book Value & Risk Assessment
- **P/B Ratio**: Định giá dựa trên giá trị sổ sách
- **CAPE Ratio**: P/E điều chỉnh chu kỳ kinh tế
- **Risk Summary**: Tổng hợp đánh giá rủi ro

### 5. Controls (Sidebar)
- **Date Range**: Chọn khoảng thời gian phân tích
- **Export Data**: Tải dữ liệu dưới dạng CSV

## 📊 Giải thích các chỉ số

### Nhóm 1: Portfolio Allocation
- **Market Cap/M2 > 3.0**: Nguy hiểm (Dot-com bubble level)
- **US Global Share > 65%**: Tập trung quá mức
- **Earnings Yield < Bond Yield**: Bất thường, rủi ro cao

### Nhóm 2: Earnings-Based  
- **P/E > 35x**: Định giá quá cao
- **Corporate Profits/GDP > 12%**: Lợi nhuận bất bình thường
- **Market Cap/GDP > 180%**: Thị trường tách rời nền kinh tế

### Nhóm 3: Book Value & Additional
- **P/B > 4.5x**: Định giá cực cao
- **CAPE > 35x**: Rủi ro điều chỉnh mạnh

## ⚠️ Mức độ rủi ro

### 🟢 LOW RISK
- Hầu hết chỉ số ở mức hợp lý
- Thị trường có thể tiếp tục tăng

### 🟡 MEDIUM RISK  
- Một số chỉ số ở mức cao
- Cần thận trọng, có thể điều chỉnh

### 🔴 HIGH RISK
- Nhiều chỉ số ở mức nguy hiểm
- Nên giảm tỷ trọng, chốt lời

## 🔧 Tùy chỉnh

### Thêm nguồn dữ liệu thực:
```python
# Thay thế hàm generate_sample_data() bằng:
import yfinance as yf
import pandas_datareader as pdr

def get_real_data():
    # Lấy dữ liệu từ Yahoo Finance, FRED, etc.
    pass
```

### Thêm chỉ số mới:
```python
# Trong hàm create_chart(), thêm:
def create_new_metric_chart(df):
    # Logic tính toán chỉ số mới
    pass
```

## 📚 Nguồn tham khảo

- **Chương trình**: "Bàn tròn kinh tế cuối tuần" 
- **Chuyên gia**: Anh Thành, Anh Báu, Em Trường
- **Phương pháp**: 7 chỉ số định giá thị trường chứng khoán Mỹ
- **Benchmark**: So sánh với đỉnh Dot-com bubble năm 2000

## 🛠️ Công nghệ sử dụng

- **Frontend**: Streamlit
- **Visualization**: Plotly
- **Data Processing**: Pandas, NumPy  
- **Data Sources**: yfinance (có thể mở rộng với FRED API)

## 📝 Lưu ý

- Dashboard sử dụng dữ liệu mẫu để demo
- Để sử dụng thực tế, cần kết nối với nguồn dữ liệu thật
- Không phải lời khuyên đầu tư, chỉ mang tính giáo dục

## 🤝 Đóng góp

Mọi đóng góp và cải tiến đều được hoan nghênh:
- Thêm nguồn dữ liệu thực
- Cải thiện UI/UX
- Thêm chỉ số phân tích mới
- Tối ưu hóa performance

## 📄 License

MIT License - Sử dụng tự do cho mục đích giáo dục và nghiên cứu.