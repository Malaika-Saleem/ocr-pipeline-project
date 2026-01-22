import cv2
import numpy as np
from PIL import Image
import pytesseract
import easyocr
from paddleocr import PaddleOCR
import tempfile
import os
from typing import List, Dict, Tuple, Any
import logging
from image_preprocessor import ImagePreprocessor
from layout_analyzer import LayoutAnalyzer
from equation_detector import EquationDetector
from docx_generator import DocxGenerator

logger = logging.getLogger(__name__)

class OCRPipeline:
    def __init__(self):
        self.preprocessor = ImagePreprocessor()
        self.layout_analyzer = LayoutAnalyzer()
        self.equation_detector = EquationDetector()
        self.docx_generator = DocxGenerator()
        
        # Initialize OCR engines
        self.easyocr_reader = easyocr.Reader(['en'])
        self.paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
        
    def process_images(self, image_paths: List[str]) -> Dict[str, Any]:
        """Main pipeline to process images and generate Word document"""
        try:
            all_pages = []
            total_confidence = 0.0
            
            for i, image_path in enumerate(image_paths):
                logger.info(f"Processing image {i+1}/{len(image_paths)}: {image_path}")
                
                # Load and preprocess image
                image = cv2.imread(image_path)
                if image is None:
                    raise ValueError(f"Could not load image: {image_path}")
                
                processed_image = self.preprocessor.preprocess(image)
                
                # Analyze layout
                layout_info = self.layout_analyzer.analyze_layout(processed_image)
                
                # Extract text with multiple OCR engines
                text_results = self._extract_text_multi_engine(processed_image, layout_info)
                
                # Detect and process equations
                equations = self.equation_detector.detect_equations(processed_image, layout_info)
                
                # Detect diagrams and figures
                figures = self._detect_figures(processed_image, layout_info)
                
                page_data = {
                    'page_number': i + 1,
                    'layout': layout_info,
                    'text_results': text_results,
                    'equations': equations,
                    'figures': figures,
                    'original_image': image_path,
                    'processed_image': processed_image
                }
                
                all_pages.append(page_data)
                total_confidence += text_results.get('confidence', 0.0)
            
            avg_confidence = total_confidence / len(image_paths) if image_paths else 0.0
            
            # Generate Word document
            docx_path = self.docx_generator.generate_document(all_pages)
            
            # Generate preview text
            preview = self._generate_preview(all_pages)
            
            return {
                'preview': preview,
                'docx_path': docx_path,
                'confidence': avg_confidence,
                'pages_processed': len(image_paths)
            }
            
        except Exception as e:
            logger.error(f"Error in OCR pipeline: {str(e)}")
            raise
    
    def _extract_text_multi_engine(self, image: np.ndarray, layout_info: Dict) -> Dict[str, Any]:
        """Extract text using multiple OCR engines and combine results"""
        results = {}
        
        # Tesseract OCR
        try:
            pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            tesseract_text = pytesseract.image_to_string(pil_image, config='--psm 6')
            tesseract_data = pytesseract.image_to_data(pil_image, output_type=pytesseract.Output.DICT)
            results['tesseract'] = {
                'text': tesseract_text,
                'data': tesseract_data
            }
        except Exception as e:
            logger.warning(f"Tesseract OCR failed: {str(e)}")
            results['tesseract'] = {'text': '', 'data': {}}
        
        # EasyOCR
        try:
            easyocr_results = self.easyocr_reader.readtext(image)
            easyocr_text = '\n'.join([result[1] for result in easyocr_results])
            results['easyocr'] = {
                'text': easyocr_text,
                'results': easyocr_results
            }
        except Exception as e:
            logger.warning(f"EasyOCR failed: {str(e)}")
            results['easyocr'] = {'text': '', 'results': []}
        
        # PaddleOCR
        try:
            paddle_results = self.paddle_ocr.ocr(image, cls=True)
            if paddle_results and paddle_results[0]:
                paddle_text = '\n'.join([line[1][0] for line in paddle_results[0]])
                results['paddleocr'] = {
                    'text': paddle_text,
                    'results': paddle_results[0]
                }
            else:
                results['paddleocr'] = {'text': '', 'results': []}
        except Exception as e:
            logger.warning(f"PaddleOCR failed: {str(e)}")
            results['paddleocr'] = {'text': '', 'results': []}
        
        # Combine results (use the longest text as primary)
        texts = [results[engine]['text'] for engine in results if results[engine]['text']]
        if texts:
            primary_text = max(texts, key=len)
            confidence = self._calculate_confidence(results)
        else:
            primary_text = ""
            confidence = 0.0
        
        return {
            'combined_text': primary_text,
            'confidence': confidence,
            'engine_results': results
        }
    
    def _detect_figures(self, image: np.ndarray, layout_info: Dict) -> List[Dict]:
        """Detect diagrams, charts, and figures in the image"""
        figures = []
        
        # Simple figure detection based on contours and non-text regions
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Find contours
        contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            if area > 1000:  # Minimum area threshold
                x, y, w, h = cv2.boundingRect(contour)
                
                # Extract the region
                figure_region = image[y:y+h, x:x+w]
                
                # Save as temporary image
                temp_path = tempfile.mktemp(suffix='.png')
                cv2.imwrite(temp_path, figure_region)
                
                figures.append({
                    'bbox': (x, y, w, h),
                    'area': area,
                    'image_path': temp_path,
                    'type': 'figure'
                })
        
        return figures
    
    def _calculate_confidence(self, results: Dict) -> float:
        """Calculate overall confidence from multiple OCR engines"""
        confidences = []
        
        # Extract confidence from Tesseract
        if 'tesseract' in results and 'data' in results['tesseract']:
            tesseract_conf = results['tesseract']['data'].get('conf', [])
            if tesseract_conf:
                avg_conf = np.mean([c for c in tesseract_conf if c > 0])
                confidences.append(avg_conf)
        
        # Extract confidence from EasyOCR
        if 'easyocr' in results and 'results' in results['easyocr']:
            easyocr_conf = [result[2] for result in results['easyocr']['results']]
            if easyocr_conf:
                confidences.append(np.mean(easyocr_conf) * 100)  # Convert to percentage
        
        # Extract confidence from PaddleOCR
        if 'paddleocr' in results and 'results' in results['paddleocr']:
            paddle_conf = [line[1][1] for line in results['paddleocr']['results']]
            if paddle_conf:
                confidences.append(np.mean(paddle_conf) * 100)  # Convert to percentage
        
        return np.mean(confidences) if confidences else 0.0
    
    def _generate_preview(self, pages: List[Dict]) -> str:
        """Generate a text preview of the extracted content"""
        preview_lines = []
        
        for page in pages:
            preview_lines.append(f"=== Page {page['page_number']} ===")
            
            # Add main text
            text = page['text_results']['combined_text']
            if text.strip():
                preview_lines.append(text.strip())
            
            # Add equation info
            if page['equations']:
                preview_lines.append(f"\n[{len(page['equations'])} mathematical equations detected]")
            
            # Add figure info
            if page['figures']:
                preview_lines.append(f"[{len(page['figures'])} figures/diagrams detected]")
            
            preview_lines.append("")  # Empty line between pages
        
        return '\n'.join(preview_lines)