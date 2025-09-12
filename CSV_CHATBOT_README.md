# 📊 CSV Data Analyst Integration

## Overview
The KMRL Document Management System now includes an AI-powered CSV data analyst that allows users to upload CSV files and ask natural language questions about their data using local Ollama models.

## 🚀 Features

### **CSV Upload & Analysis**
- Upload CSV files up to 10MB
- Automatic data structure analysis
- Column type detection (numerical, categorical)
- Sample data preview
- Data statistics overview

### **AI-Powered Chat Interface**
- Natural language queries about your data
- Real-time data analysis using Ollama
- Generated pandas code display
- Interactive data tables
- Export results functionality

### **Local AI Processing**
- Uses Ollama for local AI processing
- No API keys required
- Privacy-focused data analysis
- Llama3:8b model integration

## 🛠️ Setup Instructions

### **1. Install Python Dependencies**
```bash
# Install required Python packages
pip install -r requirements.txt

# Or run the setup script
python setup_csv_chatbot.py
```

### **2. Install and Setup Ollama**
```bash
# Download Ollama from https://ollama.ai/
# Install Ollama on your system

# Pull the Llama3 model
ollama pull llama3:8b

# Start Ollama service
ollama serve
```

### **3. Start the KMRL System**
```bash
# Start the Node.js server
npm start

# Open http://localhost:3000
# Login with your credentials
# Navigate to "CSV Data Analyst" in the sidebar
```

## 📋 How to Use

### **1. Upload CSV File**
1. Click "BROWSE CSV FILE" or drag & drop a CSV file
2. The system will automatically analyze the data structure
3. View data statistics, column information, and sample data

### **2. Ask Questions**
Use natural language to query your data:
- "Show me all employees in the IT department"
- "What's the average performance score?"
- "Find employees with salary greater than 50000"
- "Show me the top 10 performers"
- "How many people are in each department?"

### **3. View Results**
- Results are displayed as interactive tables
- Generated pandas code is shown for transparency
- Export results as CSV files
- Scroll through large result sets

## 🔧 Technical Architecture

### **Backend Components**
- **Node.js API**: Handles CSV upload and processing requests
- **Python Service**: `csv_chatbot_service.py` processes data using Ollama
- **Ollama Integration**: Local AI model for natural language processing

### **Frontend Components**
- **CSV Upload Interface**: File upload with validation
- **Data Analysis Display**: Statistics and column information
- **Chat Interface**: Real-time Q&A with AI
- **Results Table**: Interactive data display

### **API Endpoints**
- `POST /api/csv/analyze` - Analyze CSV structure
- `POST /api/csv/query` - Process natural language queries

## 📊 Example Queries

### **Data Filtering**
- "Show employees with performance score > 90"
- "Find all managers in the Finance department"
- "Display records from the last quarter"

### **Aggregations**
- "What's the average salary by department?"
- "Count employees in each role"
- "Show the highest and lowest scores"

### **Data Exploration**
- "What are the unique values in the department column?"
- "Show me the data types of all columns"
- "Display the first 10 rows"

## 🔒 Security Features

- **Role-based Access**: CSV analysis respects user roles
- **Local Processing**: Data never leaves your system
- **File Validation**: CSV format and size validation
- **Authentication Required**: All endpoints require valid JWT tokens

## 🐛 Troubleshooting

### **Common Issues**

1. **"Ollama is not running" Error**
   - Make sure Ollama is installed and running
   - Run `ollama serve` in terminal
   - Check if llama3:8b model is pulled

2. **"Python service error"**
   - Install required packages: `pip install -r requirements.txt`
   - Check Python path in server.js
   - Verify csv_chatbot_service.py is executable

3. **CSV Upload Fails**
   - Check file size (must be < 10MB)
   - Ensure file is valid CSV format
   - Verify file is not corrupted

4. **Slow Response Times**
   - Ollama models can be slow on first run
   - Consider using a more powerful model
   - Check system resources

### **Debug Steps**
1. Check server console for errors
2. Verify Ollama is running: `ollama list`
3. Test Python service directly
4. Check browser console for frontend errors

## 📈 Performance Tips

- **Model Selection**: Use llama3:8b for good balance of speed and accuracy
- **File Size**: Keep CSV files under 10MB for optimal performance
- **Query Complexity**: Simple queries process faster than complex ones
- **System Resources**: Ensure adequate RAM for Ollama models

## 🔄 Integration with Existing Features

The CSV Data Analyst integrates seamlessly with:
- **Role-based Access Control**: Respects user permissions
- **Document Management**: CSV files can be uploaded as documents
- **Database Viewer**: CSV analysis results can be viewed in database
- **Activity Logging**: All CSV operations are logged

## 📝 Example Use Cases

### **HR Department**
- Analyze employee performance data
- Generate reports on attendance and productivity
- Filter employees by department or role

### **Finance Department**
- Process financial transaction data
- Calculate totals and averages
- Identify trends and patterns

### **Operations Department**
- Analyze operational metrics
- Track performance indicators
- Generate operational reports

## 🚀 Future Enhancements

- **Multiple Model Support**: Support for different Ollama models
- **Data Visualization**: Charts and graphs for results
- **Export Options**: PDF, Excel, and other formats
- **Batch Processing**: Process multiple CSV files
- **Advanced Analytics**: Statistical analysis and machine learning

The CSV Data Analyst provides powerful, privacy-focused data analysis capabilities directly within your KMRL Document Management System! 🎉
