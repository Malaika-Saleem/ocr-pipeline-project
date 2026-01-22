import cv2
import numpy as np
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class LayoutAnalyzer:
    def __init__(self):
        self.min_text_height = 10
        self.min_text_width = 20
        self.line_spacing_threshold = 1.5
    
    def analyze_layout(self, image: np.ndarray) -> Dict:
        """Analyze document layout and identify different regions"""
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Detect text regions
            text_regions = self._detect_text_regions(gray)
            
            # Classify regions
            classified_regions = self._classify_regions(gray, text_regions)
            
            # Detect reading order
            reading_order = self._determine_reading_order(classified_regions)
            
            # Detect tables
            tables = self._detect_tables(gray)
            
            return {
                'text_regions': text_regions,
                'classified_regions': classified_regions,
                'reading_order': reading_order,
                'tables': tables,
                'image_dimensions': gray.shape
            }
            
        except Exception as e:
            logger.error(f"Error in layout analysis: {str(e)}")
            return {
                'text_regions': [],
                'classified_regions': [],
                'reading_order': [],
                'tables': [],
                'image_dimensions': image.shape[:2]
            }
    
    def _detect_text_regions(self, image: np.ndarray) -> List[Dict]:
        """Detect text regions using morphological operations"""
        text_regions = []
        
        try:
            # Apply morphological operations to connect text
            kernel_horizontal = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 1))
            kernel_vertical = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 25))
            
            # Detect horizontal text lines
            horizontal = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel_horizontal)
            
            # Detect vertical text structures
            vertical = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel_vertical)
            
            # Combine horizontal and vertical
            combined = cv2.addWeighted(horizontal, 0.5, vertical, 0.5, 0.0)
            
            # Find contours
            contours, _ = cv2.findContours(combined, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size
                if w >= self.min_text_width and h >= self.min_text_height:
                    area = cv2.contourArea(contour)
                    aspect_ratio = w / h
                    
                    text_regions.append({
                        'bbox': (x, y, w, h),
                        'area': area,
                        'aspect_ratio': aspect_ratio,
                        'contour': contour
                    })
            
            # Sort by position (top to bottom, left to right)
            text_regions.sort(key=lambda r: (r['bbox'][1], r['bbox'][0]))
            
            return text_regions
            
        except Exception as e:
            logger.warning(f"Text region detection failed: {str(e)}")
            return []
    
    def _classify_regions(self, image: np.ndarray, text_regions: List[Dict]) -> List[Dict]:
        """Classify text regions into different types (heading, paragraph, etc.)"""
        classified = []
        
        if not text_regions:
            return classified
        
        # Calculate average text height for classification
        heights = [region['bbox'][3] for region in text_regions]
        avg_height = np.mean(heights)
        std_height = np.std(heights)
        
        for region in text_regions:
            x, y, w, h = region['bbox']
            
            # Extract region for analysis
            roi = image[y:y+h, x:x+w]
            
            # Classify based on characteristics
            region_type = self._classify_region_type(region, avg_height, std_height, roi)
            
            classified.append({
                **region,
                'type': region_type,
                'confidence': self._calculate_type_confidence(region, region_type)
            })
        
        return classified
    
    def _classify_region_type(self, region: Dict, avg_height: float, std_height: float, roi: np.ndarray) -> str:
        """Classify a single region type"""
        x, y, w, h = region['bbox']
        
        # Height-based classification
        if h > avg_height + std_height:
            return 'heading'
        elif h < avg_height - std_height * 0.5:
            return 'caption'
        
        # Width-based classification
        if w < avg_height * 3:  # Very narrow
            return 'list_item'
        
        # Aspect ratio classification
        if region['aspect_ratio'] > 10:  # Very wide
            return 'line'
        elif region['aspect_ratio'] < 2:  # More square
            return 'block'
        
        # Default classification
        return 'paragraph'
    
    def _calculate_type_confidence(self, region: Dict, region_type: str) -> float:
        """Calculate confidence score for region type classification"""
        # Simple confidence based on region characteristics
        base_confidence = 0.7
        
        if region_type == 'heading' and region['aspect_ratio'] > 5:
            return min(0.9, base_confidence + 0.2)
        elif region_type == 'paragraph' and 3 <= region['aspect_ratio'] <= 8:
            return min(0.9, base_confidence + 0.1)
        
        return base_confidence
    
    def _determine_reading_order(self, regions: List[Dict]) -> List[int]:
        """Determine the reading order of regions"""
        if not regions:
            return []
        
        # Simple top-to-bottom, left-to-right ordering
        # For more complex layouts, this could be enhanced with column detection
        
        # Group regions by approximate vertical position
        y_positions = [region['bbox'][1] for region in regions]
        y_threshold = np.std(y_positions) if len(y_positions) > 1 else 50
        
        groups = []
        current_group = []
        current_y = None
        
        for i, region in enumerate(regions):
            y = region['bbox'][1]
            
            if current_y is None or abs(y - current_y) <= y_threshold:
                current_group.append(i)
                current_y = y if current_y is None else (current_y + y) / 2
            else:
                if current_group:
                    groups.append(current_group)
                current_group = [i]
                current_y = y
        
        if current_group:
            groups.append(current_group)
        
        # Sort within each group by x position
        reading_order = []
        for group in groups:
            group_sorted = sorted(group, key=lambda i: regions[i]['bbox'][0])
            reading_order.extend(group_sorted)
        
        return reading_order
    
    def _detect_tables(self, image: np.ndarray) -> List[Dict]:
        """Detect table structures in the image"""
        tables = []
        
        try:
            # Detect horizontal and vertical lines
            horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
            vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40))
            
            # Detect horizontal lines
            horizontal_lines = cv2.morphologyEx(image, cv2.MORPH_OPEN, horizontal_kernel)
            
            # Detect vertical lines
            vertical_lines = cv2.morphologyEx(image, cv2.MORPH_OPEN, vertical_kernel)
            
            # Combine lines
            table_mask = cv2.addWeighted(horizontal_lines, 0.5, vertical_lines, 0.5, 0.0)
            
            # Find contours of potential tables
            contours, _ = cv2.findContours(table_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 1000:  # Minimum table size
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Verify it's actually a table by checking line density
                    roi = table_mask[y:y+h, x:x+w]
                    line_density = np.sum(roi > 0) / (w * h)
                    
                    if line_density > 0.1:  # Sufficient line density
                        tables.append({
                            'bbox': (x, y, w, h),
                            'area': area,
                            'line_density': line_density
                        })
            
            return tables
            
        except Exception as e:
            logger.warning(f"Table detection failed: {str(e)}")
            return []