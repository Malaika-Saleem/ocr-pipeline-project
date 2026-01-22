#!/usr/bin/env python3
"""
Test script to verify OCR application installation and basic functionality
"""

import sys
import os
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_imports():
    """Test if all required modules can be imported"""
    logger.info("Testing module imports...")
    
    modules_to_test = [
        ('flask', 'Flask web framework'),
        ('PIL', 'Pillow image processing'),
        ('cv2', 'OpenCV computer vision'),
        ('pytesseract', 'Tesseract OCR wrapper'),
        ('easyocr', 'EasyOCR engine'),
        ('paddleocr', 'PaddleOCR engine'),
        ('docx', 'python-docx Word document generation'),
        ('numpy', 'NumPy numerical computing'),
        ('scipy', 'SciPy scientific computing'),
        ('skimage', 'scikit-image image processing'),
        ('matplotlib', 'Matplotlib plotting'),
        ('sympy', 'SymPy symbolic mathematics')
    ]
    
    failed_imports = []
    
    for module_name, description in modules_to_test:
        try:
            if module_name == 'skimage':
                import skimage
            elif module_name == 'docx':
                import docx
            else:
                __import__(module_name)
            logger.info(f"✓ {module_name} - {description}")
        except ImportError as e:
            logger.error(f"✗ {module_name} - {description}: {str(e)}")
            failed_imports.append(module_name)
    
    return len(failed_imports) == 0

def test_tesseract():
    """Test Tesseract OCR functionality"""
    logger.info("Testing Tesseract OCR...")
    
    try:
        import pytesseract
        
        # Create a simple test image with text
        img = Image.new('RGB', (300, 100), color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            # Try to use a default font
            font = ImageFont.load_default()
        except:
            font = None
        
        draw.text((10, 30), "Hello World Test", fill='black', font=font)
        
        # Test OCR
        text = pytesseract.image_to_string(img).strip()
        
        if "Hello" in text or "World" in text:
            logger.info("✓ Tesseract OCR is working")
            return True
        else:
            logger.warning(f"✗ Tesseract OCR returned unexpected result: '{text}'")
            return False
            
    except Exception as e:
        logger.error(f"✗ Tesseract OCR test failed: {str(e)}")
        return False

def test_ocr_pipeline():
    """Test the OCR pipeline components"""
    logger.info("Testing OCR pipeline components...")
    
    try:
        # Test image preprocessor
        from image_preprocessor import ImagePreprocessor
        preprocessor = ImagePreprocessor()
        
        # Create test image
        test_image = np.ones((100, 200, 3), dtype=np.uint8) * 255
        processed = preprocessor.preprocess(test_image)
        
        if processed is not None:
            logger.info("✓ Image preprocessor working")
        else:
            logger.error("✗ Image preprocessor failed")
            return False
        
        # Test layout analyzer
        from layout_analyzer import LayoutAnalyzer
        analyzer = LayoutAnalyzer()
        layout_info = analyzer.analyze_layout(processed)
        
        if isinstance(layout_info, dict):
            logger.info("✓ Layout analyzer working")
        else:
            logger.error("✗ Layout analyzer failed")
            return False
        
        # Test equation detector
        from equation_detector import EquationDetector
        eq_detector = EquationDetector()
        equations = eq_detector.detect_equations(processed, layout_info)
        
        if isinstance(equations, list):
            logger.info("✓ Equation detector working")
        else:
            logger.error("✗ Equation detector failed")
            return False
        
        # Test document generator
        from docx_generator import DocxGenerator
        doc_gen = DocxGenerator()
        
        # Create minimal test data
        test_pages = [{
            'page_number': 1,
            'layout': layout_info,
            'text_results': {'combined_text': 'Test text', 'confidence': 85.0},
            'equations': [],
            'figures': []
        }]
        
        docx_path = doc_gen.generate_document(test_pages)
        
        if docx_path and os.path.exists(docx_path):
            logger.info("✓ Document generator working")
            # Clean up test file
            try:
                os.remove(docx_path)
            except:
                pass
            return True
        else:
            logger.error("✗ Document generator failed")
            return False
            
    except Exception as e:
        logger.error(f"✗ OCR pipeline test failed: {str(e)}")
        return False

def test_flask_app():
    """Test Flask application startup"""
    logger.info("Testing Flask application...")
    
    try:
        from app import app
        
        # Test app creation
        if app is not None:
            logger.info("✓ Flask application created successfully")
            
            # Test routes exist
            with app.test_client() as client:
                response = client.get('/')
                if response.status_code == 200:
                    logger.info("✓ Main route accessible")
                    return True
                else:
                    logger.error(f"✗ Main route returned status {response.status_code}")
                    return False
        else:
            logger.error("✗ Flask application creation failed")
            return False
            
    except Exception as e:
        logger.error(f"✗ Flask application test failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    logger.info("=" * 50)
    logger.info("OCR Document Converter - Installation Test")
    logger.info("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Tesseract OCR", test_tesseract),
        ("OCR Pipeline", test_ocr_pipeline),
        ("Flask Application", test_flask_app)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        logger.info(f"\n--- Testing {test_name} ---")
        try:
            if test_func():
                passed_tests += 1
                logger.info(f"✓ {test_name} PASSED")
            else:
                logger.error(f"✗ {test_name} FAILED")
        except Exception as e:
            logger.error(f"✗ {test_name} FAILED with exception: {str(e)}")
    
    logger.info("\n" + "=" * 50)
    logger.info(f"Test Results: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        logger.info("🎉 All tests passed! The application is ready to use.")
        logger.info("Run 'python run.py' to start the application.")
        return True
    else:
        logger.error("❌ Some tests failed. Please check the installation.")
        logger.error("Make sure all dependencies are installed: pip install -r requirements.txt")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)