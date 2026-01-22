import cv2
import numpy as np
import re
from typing import List, Dict, Tuple
import logging
import sympy as sp
from sympy.parsing.latex import parse_latex
import tempfile

logger = logging.getLogger(__name__)

class EquationDetector:
    def __init__(self):
        # Mathematical symbols and patterns
        self.math_symbols = ['∫', '∑', '∏', '√', '∞', '±', '≤', '≥', '≠', '≈', '∝', 'α', 'β', 'γ', 'δ', 'θ', 'λ', 'μ', 'π', 'σ', 'φ', 'ψ', 'ω']
        self.math_patterns = [
            r'[a-zA-Z]\s*[=]\s*[a-zA-Z0-9\+\-\*/\^\(\)]+',  # Basic equations
            r'\d+\s*[+\-*/]\s*\d+\s*[=]\s*\d+',  # Arithmetic
            r'[a-zA-Z]\^\d+',  # Exponents
            r'\([^)]+\)\s*[+\-*/]\s*\([^)]+\)',  # Parenthetical expressions
            r'\\frac\{[^}]+\}\{[^}]+\}',  # LaTeX fractions
            r'\\sqrt\{[^}]+\}',  # LaTeX square roots
            r'\\int[^\\]*\\,?d[a-zA-Z]',  # LaTeX integrals
            r'\\sum[^\\]*',  # LaTeX summations
        ]
    
    def detect_equations(self, image: np.ndarray, layout_info: Dict) -> List[Dict]:
        """Detect mathematical equations in the image"""
        equations = []
        
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Method 1: Detect equations based on visual characteristics
            visual_equations = self._detect_visual_equations(gray)
            
            # Method 2: Detect equations from text regions using OCR
            text_equations = self._detect_text_equations(image, layout_info)
            
            # Combine and deduplicate results
            all_equations = visual_equations + text_equations
            equations = self._deduplicate_equations(all_equations)
            
            # Process each equation
            for eq in equations:
                eq['latex'] = self._convert_to_latex(eq)
                eq['mathml'] = self._convert_to_mathml(eq)
                eq['type'] = self._classify_equation_type(eq)
            
            return equations
            
        except Exception as e:
            logger.error(f"Error in equation detection: {str(e)}")
            return []
    
    def _detect_visual_equations(self, image: np.ndarray) -> List[Dict]:
        """Detect equations based on visual characteristics"""
        equations = []
        
        try:
            # Look for mathematical symbols and structures
            # This is a simplified approach - in practice, you might use specialized libraries
            
            # Detect horizontal lines (fraction bars)
            horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (20, 1))
            horizontal_lines = cv2.morphologyEx(image, cv2.MORPH_OPEN, horizontal_kernel)
            
            # Detect potential fraction structures
            contours, _ = cv2.findContours(horizontal_lines, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Look for text above and below the line
                if w > 30 and h < 5:  # Horizontal line characteristics
                    # Expand region to include numerator and denominator
                    expanded_y = max(0, y - 30)
                    expanded_h = min(image.shape[0] - expanded_y, h + 60)
                    expanded_x = max(0, x - 10)
                    expanded_w = min(image.shape[1] - expanded_x, w + 20)
                    
                    equation_region = image[expanded_y:expanded_y+expanded_h, expanded_x:expanded_x+expanded_w]
                    
                    equations.append({
                        'bbox': (expanded_x, expanded_y, expanded_w, expanded_h),
                        'type': 'fraction',
                        'confidence': 0.7,
                        'image_region': equation_region,
                        'detection_method': 'visual'
                    })
            
            return equations
            
        except Exception as e:
            logger.warning(f"Visual equation detection failed: {str(e)}")
            return []
    
    def _detect_text_equations(self, image: np.ndarray, layout_info: Dict) -> List[Dict]:
        """Detect equations from OCR text using pattern matching"""
        equations = []
        
        try:
            # This would typically use OCR results from the main pipeline
            # For now, we'll simulate with a simple approach
            
            # Look for regions that might contain equations
            text_regions = layout_info.get('text_regions', [])
            
            for region in text_regions:
                x, y, w, h = region['bbox']
                
                # Extract region
                roi = image[y:y+h, x:x+w]
                
                # Simple heuristic: look for mathematical characteristics
                if self._has_math_characteristics(roi):
                    equations.append({
                        'bbox': (x, y, w, h),
                        'type': 'equation',
                        'confidence': 0.6,
                        'image_region': roi,
                        'detection_method': 'text_pattern'
                    })
            
            return equations
            
        except Exception as e:
            logger.warning(f"Text equation detection failed: {str(e)}")
            return []
    
    def _has_math_characteristics(self, roi: np.ndarray) -> bool:
        """Check if a region has mathematical characteristics"""
        try:
            # Simple heuristics for mathematical content
            height, width = roi.shape[:2]
            
            # Look for varied heights (superscripts, subscripts)
            if height > 30:  # Minimum height for complex equations
                # Analyze vertical distribution of content
                vertical_profile = np.sum(roi < 128, axis=1)  # Assuming dark text on light background
                
                # Look for multiple peaks (indicating super/subscripts)
                peaks = []
                for i in range(1, len(vertical_profile) - 1):
                    if vertical_profile[i] > vertical_profile[i-1] and vertical_profile[i] > vertical_profile[i+1]:
                        if vertical_profile[i] > np.max(vertical_profile) * 0.3:
                            peaks.append(i)
                
                # If we have multiple significant peaks, it might be an equation
                if len(peaks) >= 2:
                    return True
            
            # Look for horizontal lines (fraction bars)
            horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (10, 1))
            horizontal_lines = cv2.morphologyEx(roi, cv2.MORPH_OPEN, horizontal_kernel)
            
            if np.sum(horizontal_lines > 0) > width * 0.3:  # Significant horizontal content
                return True
            
            return False
            
        except Exception as e:
            logger.warning(f"Math characteristics check failed: {str(e)}")
            return False
    
    def _deduplicate_equations(self, equations: List[Dict]) -> List[Dict]:
        """Remove duplicate equation detections"""
        if not equations:
            return []
        
        # Simple deduplication based on bounding box overlap
        deduplicated = []
        
        for eq in equations:
            is_duplicate = False
            x1, y1, w1, h1 = eq['bbox']
            
            for existing in deduplicated:
                x2, y2, w2, h2 = existing['bbox']
                
                # Calculate overlap
                overlap_x = max(0, min(x1 + w1, x2 + w2) - max(x1, x2))
                overlap_y = max(0, min(y1 + h1, y2 + h2) - max(y1, y2))
                overlap_area = overlap_x * overlap_y
                
                area1 = w1 * h1
                area2 = w2 * h2
                
                # If overlap is significant, consider it a duplicate
                if overlap_area > 0.5 * min(area1, area2):
                    is_duplicate = True
                    # Keep the one with higher confidence
                    if eq['confidence'] > existing['confidence']:
                        deduplicated.remove(existing)
                        deduplicated.append(eq)
                    break
            
            if not is_duplicate:
                deduplicated.append(eq)
        
        return deduplicated
    
    def _convert_to_latex(self, equation: Dict) -> str:
        """Convert equation to LaTeX format"""
        try:
            # This is a simplified conversion
            # In practice, you'd use specialized OCR for mathematical expressions
            
            # For now, return a placeholder LaTeX
            eq_type = equation.get('type', 'equation')
            
            if eq_type == 'fraction':
                return r'\frac{a}{b}'
            else:
                return r'x = y + z'  # Placeholder
                
        except Exception as e:
            logger.warning(f"LaTeX conversion failed: {str(e)}")
            return ''
    
    def _convert_to_mathml(self, equation: Dict) -> str:
        """Convert equation to MathML format"""
        try:
            latex = equation.get('latex', '')
            if not latex:
                return ''
            
            # Convert LaTeX to MathML using sympy
            try:
                expr = parse_latex(latex)
                # This is a simplified approach - full MathML conversion is complex
                return f'<math><mi>{str(expr)}</mi></math>'
            except:
                return ''
                
        except Exception as e:
            logger.warning(f"MathML conversion failed: {str(e)}")
            return ''
    
    def _classify_equation_type(self, equation: Dict) -> str:
        """Classify the type of equation"""
        latex = equation.get('latex', '')
        
        if 'frac' in latex:
            return 'fraction'
        elif 'int' in latex:
            return 'integral'
        elif 'sum' in latex:
            return 'summation'
        elif '=' in latex:
            return 'equation'
        else:
            return 'expression'