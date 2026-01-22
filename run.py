#!/usr/bin/env python3
"""
OCR Document Converter - Startup Script
"""

import sys
import os
import subprocess
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_tesseract():
    """Check if Tesseract is installed and accessible"""
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            logger.info("Tesseract OCR found")
            return True
        else:
            logger.error("Tesseract OCR not working properly")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        logger.error("Tesseract OCR not found. Please install Tesseract OCR.")
        logger.error("Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
        logger.error("macOS: brew install tesseract")
        logger.error("Linux: sudo apt-get install tesseract-ocr")
        return False

def check_dependencies():
    """Check if all required Python packages are installed"""
    required_packages = [
        'flask', 'pillow', 'opencv-python', 'pytesseract', 
        'easyocr', 'paddlepaddle', 'paddleocr', 'python-docx',
        'numpy', 'scipy', 'scikit-image', 'matplotlib', 'sympy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing packages: {', '.join(missing_packages)}")
        logger.error("Please install missing packages with: pip install -r requirements.txt")
        return False
    
    logger.info("All required packages are installed")
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['uploads', 'templates', 'static']
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            logger.info(f"Created directory: {directory}")

def main():
    """Main startup function"""
    logger.info("Starting OCR Document Converter...")
    
    # Check system requirements
    if not check_tesseract():
        sys.exit(1)
    
    if not check_dependencies():
        logger.error("Please install missing dependencies and try again.")
        sys.exit(1)
    
    # Create necessary directories
    create_directories()
    
    # Start the Flask application
    try:
        from app import app
        logger.info("Starting Flask application on http://localhost:5000")
        logger.info("Press Ctrl+C to stop the server")
        app.run(debug=False, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Error starting application: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()