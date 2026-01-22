# Quick Start Guide

Get your OCR Document Converter up and running in minutes!

## Prerequisites

### 1. Install Tesseract OCR

**Windows:**
1. Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install and add to your system PATH
3. Verify installation: `tesseract --version`

**macOS:**
```bash
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

## Quick Setup

### 1. Test Your Installation
```bash
python test_installation.py
```

This will verify that all components are working correctly.

### 2. Create Demo Images (Optional)
```bash
python create_demo.py
```

This creates sample images in the `demo_images/` folder for testing.

### 3. Start the Application
```bash
python run.py
```

Or use the Flask app directly:
```bash
python app.py
```

### 4. Open Your Browser
Navigate to: `http://localhost:5000`

## Using the Application

### Step 1: Upload Images
- Drag and drop image files onto the upload area, or
- Click "Choose Files" to browse and select images
- Supported formats: PNG, JPG, JPEG, TIFF, BMP

### Step 2: Process Documents
- Click "Process Documents" to start OCR
- Wait for processing to complete (may take a few minutes)

### Step 3: Review and Download
- Preview the extracted text
- Check the confidence score
- Click "Download Word Document" to get your .docx file

## Troubleshooting

### Common Issues

**"Tesseract not found" error:**
- Make sure Tesseract is installed and in your PATH
- On Windows, you may need to restart your command prompt after installation

**Import errors:**
- Run: `pip install -r requirements.txt`
- Make sure you're using Python 3.8 or higher

**Low OCR accuracy:**
- Ensure images are clear and high resolution
- Check that text is not heavily skewed
- Try images with good contrast between text and background

**Slow processing:**
- Large images take longer to process
- Try resizing very large images before upload
- Processing time depends on image complexity and size

### Getting Help

1. Check the full README.md for detailed documentation
2. Run the test script to identify specific issues: `python test_installation.py`
3. Check the console output for error messages

## What's Included

Your OCR application can handle:

✅ **Text Recognition**: High-accuracy OCR with multiple engines  
✅ **Layout Preservation**: Maintains document structure  
✅ **Mathematical Equations**: Detects and converts equations  
✅ **Tables**: Converts tables to Word format  
✅ **Figures**: Embeds diagrams and images  
✅ **Multi-page Documents**: Processes multiple images  

## Next Steps

- Try the demo images to see the application in action
- Upload your own documents to test OCR accuracy
- Explore the code to customize OCR settings
- Check out the full documentation in README.md

## Performance Tips

- **Image Quality**: Higher resolution images generally produce better results
- **File Size**: Very large images are automatically resized for processing
- **Batch Processing**: You can upload multiple images at once
- **Supported Languages**: Currently optimized for English text

---

**Ready to convert your documents? Start the application and visit http://localhost:5000!**