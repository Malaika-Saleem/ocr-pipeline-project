# OCR Document Converter

A comprehensive OCR application that converts uploaded images (photos or scans of documents) into editable Microsoft Word (.docx) files while preserving document structure, diagrams, and mathematical equations.

## Features

### Core Functionality
- **Multi-format Support**: Accepts PNG, JPG, JPEG, TIFF, and BMP images
- **Multi-page Processing**: Handle single images or multi-page document uploads
- **Advanced Preprocessing**: Automatic deskewing, denoising, and contrast enhancement
- **High-accuracy OCR**: Uses multiple OCR engines (Tesseract, EasyOCR, PaddleOCR) for optimal results

### Document Structure Preservation
- **Layout Analysis**: Detects headings, paragraphs, tables, and lists
- **Reading Order**: Maintains logical document flow
- **Text Formatting**: Preserves font hierarchies and alignment
- **Table Detection**: Converts tables to native Word table format

### Advanced Content Recognition
- **Mathematical Equations**: Detects and converts equations to editable Word format (OMML/MathML)
- **Diagrams & Figures**: Identifies and embeds non-text elements as images
- **Caption Detection**: Preserves figure and table captions

### User Experience
- **Intuitive Web Interface**: Simple drag-and-drop file upload
- **Real-time Preview**: Shows extracted content before download
- **Confidence Scoring**: Displays OCR accuracy metrics
- **Error Handling**: Graceful handling of low-quality images

## Installation

### Prerequisites
- Python 3.8 or higher
- Tesseract OCR engine

### Install Tesseract
**Windows:**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Add Tesseract to your PATH

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

### Install Python Dependencies
```bash
pip install -r requirements.txt
```

## Usage

### Start the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

### Using the Web Interface
1. Open your browser and navigate to `http://localhost:5000`
2. Upload one or more image files using drag-and-drop or the file browser
3. Click "Process Documents" to start OCR processing
4. Preview the extracted content
5. Download the generated Word document

### Supported File Formats
- PNG
- JPG/JPEG
- TIFF/TIF
- BMP

## Architecture

The application follows a modular architecture with clear separation of concerns:

### Core Components

#### `ocr_pipeline.py`
Main orchestrator that coordinates the entire OCR process:
- Manages multiple OCR engines
- Combines results for optimal accuracy
- Coordinates preprocessing, layout analysis, and document generation

#### `image_preprocessor.py`
Handles image preprocessing for optimal OCR results:
- **Deskewing**: Corrects document rotation
- **Denoising**: Removes image artifacts
- **Contrast Enhancement**: Improves text visibility
- **Binarization**: Converts to optimal format for OCR

#### `layout_analyzer.py`
Analyzes document structure and layout:
- **Text Region Detection**: Identifies text blocks
- **Region Classification**: Categorizes content (headings, paragraphs, etc.)
- **Reading Order**: Determines logical document flow
- **Table Detection**: Identifies tabular structures

#### `equation_detector.py`
Specialized mathematical content processing:
- **Visual Detection**: Identifies equations by visual characteristics
- **Pattern Matching**: Recognizes mathematical symbols and structures
- **Format Conversion**: Converts to LaTeX and MathML formats

#### `docx_generator.py`
Creates the final Word document:
- **Structure Preservation**: Maintains original layout
- **Content Integration**: Combines text, equations, and figures
- **Formatting Application**: Applies appropriate Word styles
- **Export Generation**: Creates downloadable .docx file

### OCR Engine Integration

The application uses multiple OCR engines for maximum accuracy:

1. **Tesseract OCR**: Google's open-source OCR engine
2. **EasyOCR**: Deep learning-based OCR with good multilingual support
3. **PaddleOCR**: Baidu's OCR system with excellent layout analysis

Results are combined using confidence scoring to select the best text recognition.

## Configuration

### OCR Engine Settings
You can modify OCR engine parameters in `ocr_pipeline.py`:

```python
# Tesseract configuration
pytesseract.image_to_string(image, config='--psm 6')

# EasyOCR language settings
self.easyocr_reader = easyocr.Reader(['en', 'es'])  # Add languages as needed

# PaddleOCR settings
self.paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
```

### Image Processing Parameters
Adjust preprocessing parameters in `image_preprocessor.py`:

```python
self.min_size = 800      # Minimum image dimension
self.max_size = 2000     # Maximum dimension to prevent memory issues
```

## API Endpoints

### `POST /upload`
Upload and process images
- **Input**: Multipart form data with image files
- **Output**: JSON with preview text, confidence score, and document path

### `GET /download/<filename>`
Download the generated Word document
- **Input**: Document filename
- **Output**: .docx file download

## Error Handling

The application includes comprehensive error handling:
- **Invalid file types**: Rejected with clear error messages
- **Processing failures**: Graceful degradation with partial results
- **Memory issues**: Automatic image resizing
- **OCR failures**: Fallback to alternative engines

## Performance Considerations

### Memory Management
- Images are automatically resized to prevent memory issues
- Temporary files are cleaned up after processing
- Background processes are properly managed

### Processing Speed
- Multiple OCR engines run in parallel where possible
- Image preprocessing is optimized for speed vs. quality
- Large documents are processed in chunks

## Limitations and Future Enhancements

### Current Limitations
- Mathematical equation conversion is simplified (placeholder implementation)
- Table structure detection needs refinement
- Language support is primarily English
- Complex multi-column layouts may need manual adjustment

### Planned Enhancements
- **Language Selection**: UI for choosing OCR languages
- **Manual Correction**: Interface for editing results before export
- **Batch Processing**: Handle multiple documents simultaneously
- **Cloud Integration**: Support for cloud storage services
- **Advanced Math**: Full LaTeX to OMML conversion
- **Template Support**: Custom Word document templates

## Troubleshooting

### Common Issues

**Tesseract not found:**
- Ensure Tesseract is installed and in your PATH
- On Windows, you may need to set the tesseract path explicitly

**Low OCR accuracy:**
- Check image quality and resolution
- Ensure text is clearly visible and not skewed
- Try preprocessing the image manually

**Memory errors:**
- Reduce image size before upload
- Close other applications to free memory
- Consider processing fewer images at once

**Slow processing:**
- Large images take longer to process
- Multiple OCR engines increase processing time
- Consider using fewer OCR engines for faster results

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Tesseract OCR team for the excellent OCR engine
- EasyOCR and PaddleOCR teams for their OCR solutions
- python-docx library for Word document generation
- OpenCV and scikit-image for image processing capabilities