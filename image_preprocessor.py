import cv2
import numpy as np
from skimage import filters, morphology, measure
from scipy import ndimage
import logging

logger = logging.getLogger(__name__)

class ImagePreprocessor:
    def __init__(self):
        self.min_size = 800  # Minimum dimension for processing
        self.max_size = 2000  # Maximum dimension to prevent memory issues
    
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """Apply comprehensive preprocessing to improve OCR accuracy"""
        try:
            # Resize image if needed
            image = self._resize_image(image)
            
            # Convert to grayscale for processing
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Deskew the image
            deskewed = self._deskew_image(gray)
            
            # Denoise
            denoised = self._denoise_image(deskewed)
            
            # Enhance contrast
            enhanced = self._enhance_contrast(denoised)
            
            # Binarize
            binary = self._binarize_image(enhanced)
            
            # Convert back to BGR for consistency
            if len(image.shape) == 3:
                result = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
            else:
                result = binary
            
            return result
            
        except Exception as e:
            logger.error(f"Error in image preprocessing: {str(e)}")
            return image  # Return original if preprocessing fails
    
    def _resize_image(self, image: np.ndarray) -> np.ndarray:
        """Resize image to optimal dimensions for OCR"""
        height, width = image.shape[:2]
        
        # Calculate scaling factor
        max_dim = max(height, width)
        min_dim = min(height, width)
        
        if max_dim > self.max_size:
            scale = self.max_size / max_dim
        elif min_dim < self.min_size:
            scale = self.min_size / min_dim
        else:
            return image  # No resizing needed
        
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
    
    def _deskew_image(self, image: np.ndarray) -> np.ndarray:
        """Detect and correct skew in the image"""
        try:
            # Apply morphological operations to find text lines
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (30, 5))
            morph = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
            
            # Find contours
            contours, _ = cv2.findContours(morph, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter contours by area
            min_area = image.shape[0] * image.shape[1] * 0.01
            text_contours = [c for c in contours if cv2.contourArea(c) > min_area]
            
            if not text_contours:
                return image
            
            # Find the minimum area rectangle for the largest contour
            largest_contour = max(text_contours, key=cv2.contourArea)
            rect = cv2.minAreaRect(largest_contour)
            angle = rect[2]
            
            # Correct angle
            if angle < -45:
                angle = 90 + angle
            elif angle > 45:
                angle = angle - 90
            
            # Only correct if angle is significant
            if abs(angle) > 0.5:
                center = (image.shape[1] // 2, image.shape[0] // 2)
                rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
                return cv2.warpAffine(image, rotation_matrix, (image.shape[1], image.shape[0]), 
                                    flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            
            return image
            
        except Exception as e:
            logger.warning(f"Deskewing failed: {str(e)}")
            return image
    
    def _denoise_image(self, image: np.ndarray) -> np.ndarray:
        """Remove noise from the image"""
        try:
            # Apply bilateral filter to reduce noise while preserving edges
            denoised = cv2.bilateralFilter(image, 9, 75, 75)
            
            # Apply morphological opening to remove small noise
            kernel = np.ones((2, 2), np.uint8)
            denoised = cv2.morphologyEx(denoised, cv2.MORPH_OPEN, kernel)
            
            return denoised
            
        except Exception as e:
            logger.warning(f"Denoising failed: {str(e)}")
            return image
    
    def _enhance_contrast(self, image: np.ndarray) -> np.ndarray:
        """Enhance image contrast for better OCR"""
        try:
            # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(image)
            
            # Additional gamma correction if needed
            gamma = self._estimate_gamma(enhanced)
            if gamma != 1.0:
                enhanced = self._adjust_gamma(enhanced, gamma)
            
            return enhanced
            
        except Exception as e:
            logger.warning(f"Contrast enhancement failed: {str(e)}")
            return image
    
    def _estimate_gamma(self, image: np.ndarray) -> float:
        """Estimate optimal gamma value for the image"""
        # Calculate mean brightness
        mean_brightness = np.mean(image)
        
        # Adjust gamma based on brightness
        if mean_brightness < 100:
            return 1.2  # Brighten dark images
        elif mean_brightness > 180:
            return 0.8  # Darken bright images
        else:
            return 1.0  # No adjustment needed
    
    def _adjust_gamma(self, image: np.ndarray, gamma: float) -> np.ndarray:
        """Apply gamma correction to the image"""
        inv_gamma = 1.0 / gamma
        table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
        return cv2.LUT(image, table)
    
    def _binarize_image(self, image: np.ndarray) -> np.ndarray:
        """Convert image to binary using adaptive thresholding"""
        try:
            # Try multiple binarization methods and choose the best
            methods = [
                lambda img: cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                                cv2.THRESH_BINARY, 11, 2),
                lambda img: cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, 
                                                cv2.THRESH_BINARY, 11, 2),
                lambda img: cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
            ]
            
            best_result = None
            best_score = 0
            
            for method in methods:
                try:
                    result = method(image)
                    score = self._evaluate_binarization(result)
                    if score > best_score:
                        best_score = score
                        best_result = result
                except:
                    continue
            
            return best_result if best_result is not None else image
            
        except Exception as e:
            logger.warning(f"Binarization failed: {str(e)}")
            return image
    
    def _evaluate_binarization(self, binary_image: np.ndarray) -> float:
        """Evaluate the quality of binarization"""
        try:
            # Count connected components (text regions)
            num_labels, labels = cv2.connectedComponents(binary_image)
            
            # Calculate the ratio of text pixels to total pixels
            text_ratio = np.sum(binary_image == 0) / binary_image.size
            
            # Prefer moderate text ratios (not too sparse, not too dense)
            if 0.1 <= text_ratio <= 0.3:
                return text_ratio * num_labels
            else:
                return 0.0
                
        except:
            return 0.0