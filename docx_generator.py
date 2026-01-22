from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.shared import OxmlElement, qn
from docx.oxml.ns import nsdecls
from docx.oxml import parse_xml
import tempfile
import os
from typing import List, Dict, Any
import logging
import cv2
from PIL import Image
import io

logger = logging.getLogger(__name__)

class DocxGenerator:
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def generate_document(self, pages: List[Dict]) -> str:
        """Generate a Word document from processed pages"""
        try:
            # Create new document
            doc = Document()
            
            # Set document properties
            doc.core_properties.title = "OCR Extracted Document"
            doc.core_properties.author = "OCR Application"
            
            # Process each page
            for page_idx, page in enumerate(pages):
                if page_idx > 0:
                    # Add page break between pages
                    doc.add_page_break()
                
                # Add page header
                if len(pages) > 1:
                    heading = doc.add_heading(f'Page {page["page_number"]}', level=1)
                    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                # Process content in reading order
                self._add_page_content(doc, page)
            
            # Save document
            output_path = os.path.join(self.temp_dir, 'ocr_result.docx')
            doc.save(output_path)
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating Word document: {str(e)}")
            raise
    
    def _add_page_content(self, doc: Document, page: Dict):
        """Add content from a single page to the document"""
        try:
            layout_info = page['layout']
            text_results = page['text_results']
            equations = page['equations']
            figures = page['figures']
            
            # Get reading order
            reading_order = layout_info.get('reading_order', [])
            classified_regions = layout_info.get('classified_regions', [])
            
            # Process regions in reading order
            for region_idx in reading_order:
                if region_idx < len(classified_regions):
                    region = classified_regions[region_idx]
                    self._add_text_region(doc, region, page)
            
            # Add tables
            tables = layout_info.get('tables', [])
            for table in tables:
                self._add_table(doc, table, page)
            
            # Add equations
            for equation in equations:
                self._add_equation(doc, equation)
            
            # Add figures
            for figure in figures:
                self._add_figure(doc, figure)
                
        except Exception as e:
            logger.warning(f"Error adding page content: {str(e)}")
    
    def _add_text_region(self, doc: Document, region: Dict, page: Dict):
        """Add a text region to the document"""
        try:
            region_type = region.get('type', 'paragraph')
            
            # Extract text from the region using OCR results
            text = self._extract_region_text(region, page['text_results'])
            
            if not text.strip():
                return
            
            # Add content based on region type
            if region_type == 'heading':
                paragraph = doc.add_heading(text, level=2)
            elif region_type == 'caption':
                paragraph = doc.add_paragraph(text)
                paragraph.style = 'Caption'
            elif region_type == 'list_item':
                paragraph = doc.add_paragraph(text, style='List Bullet')
            else:  # paragraph, line, block
                paragraph = doc.add_paragraph(text)
            
            # Apply formatting based on region characteristics
            self._apply_text_formatting(paragraph, region)
            
        except Exception as e:
            logger.warning(f"Error adding text region: {str(e)}")
    
    def _extract_region_text(self, region: Dict, text_results: Dict) -> str:
        """Extract text for a specific region from OCR results"""
        try:
            x, y, w, h = region['bbox']
            
            # Try to get text from different OCR engines
            combined_text = text_results.get('combined_text', '')
            
            # For now, return the combined text
            # In a more sophisticated implementation, you would:
            # 1. Map OCR word/line coordinates to regions
            # 2. Extract only text that falls within the region bounds
            # 3. Preserve formatting and structure
            
            return combined_text
            
        except Exception as e:
            logger.warning(f"Error extracting region text: {str(e)}")
            return ""
    
    def _apply_text_formatting(self, paragraph, region: Dict):
        """Apply formatting to text based on region characteristics"""
        try:
            region_type = region.get('type', 'paragraph')
            
            # Set alignment
            if region_type == 'heading':
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Adjust font size based on region height
            bbox = region['bbox']
            height = bbox[3]
            
            for run in paragraph.runs:
                if region_type == 'heading' and height > 30:
                    run.font.size = Pt(16)
                    run.font.bold = True
                elif region_type == 'caption':
                    run.font.size = Pt(9)
                    run.font.italic = True
                else:
                    run.font.size = Pt(11)
                    
        except Exception as e:
            logger.warning(f"Error applying text formatting: {str(e)}")
    
    def _add_table(self, doc: Document, table_info: Dict, page: Dict):
        """Add a table to the document"""
        try:
            # For now, add a placeholder table
            # In a full implementation, you would:
            # 1. Detect table structure (rows, columns)
            # 2. Extract cell contents using OCR
            # 3. Recreate the table structure in Word
            
            x, y, w, h = table_info['bbox']
            
            # Create a simple 2x2 table as placeholder
            table = doc.add_table(rows=2, cols=2)
            table.style = 'Table Grid'
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            
            # Add placeholder content
            table.cell(0, 0).text = "Header 1"
            table.cell(0, 1).text = "Header 2"
            table.cell(1, 0).text = "Data 1"
            table.cell(1, 1).text = "Data 2"
            
            # Add caption
            doc.add_paragraph("Table extracted from document", style='Caption')
            
        except Exception as e:
            logger.warning(f"Error adding table: {str(e)}")
    
    def _add_equation(self, doc: Document, equation: Dict):
        """Add an equation to the document"""
        try:
            latex = equation.get('latex', '')
            mathml = equation.get('mathml', '')
            
            if mathml:
                # Try to add MathML equation
                try:
                    self._insert_mathml(doc, mathml)
                except:
                    # Fallback to text representation
                    paragraph = doc.add_paragraph()
                    run = paragraph.add_run(f"Equation: {latex}")
                    run.font.italic = True
            elif latex:
                # Add LaTeX as formatted text
                paragraph = doc.add_paragraph()
                run = paragraph.add_run(f"Equation: {latex}")
                run.font.italic = True
            else:
                # Add equation as image
                if 'image_region' in equation:
                    self._add_equation_image(doc, equation)
                    
        except Exception as e:
            logger.warning(f"Error adding equation: {str(e)}")
    
    def _insert_mathml(self, doc: Document, mathml: str):
        """Insert MathML equation into document"""
        try:
            # This is a simplified approach
            # Full MathML support in Word requires more complex XML manipulation
            
            paragraph = doc.add_paragraph()
            
            # Create OMML (Office Math Markup Language) element
            # This is a placeholder - full implementation would convert MathML to OMML
            math_element = f'<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">{mathml}</m:oMath>'
            
            # Add as text for now
            run = paragraph.add_run("Mathematical equation (MathML)")
            run.font.italic = True
            
        except Exception as e:
            logger.warning(f"Error inserting MathML: {str(e)}")
    
    def _add_equation_image(self, doc: Document, equation: Dict):
        """Add equation as an image"""
        try:
            image_region = equation['image_region']
            
            # Save image region to temporary file
            temp_image_path = os.path.join(self.temp_dir, f'equation_{id(equation)}.png')
            cv2.imwrite(temp_image_path, image_region)
            
            # Add image to document
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
            run.add_picture(temp_image_path, width=Inches(3))
            
        except Exception as e:
            logger.warning(f"Error adding equation image: {str(e)}")
    
    def _add_figure(self, doc: Document, figure: Dict):
        """Add a figure/diagram to the document"""
        try:
            image_path = figure.get('image_path')
            if not image_path or not os.path.exists(image_path):
                return
            
            # Add figure
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Determine appropriate size
            bbox = figure['bbox']
            width_inches = min(6, bbox[2] / 100)  # Convert pixels to approximate inches
            
            run = paragraph.add_run()
            run.add_picture(image_path, width=Inches(width_inches))
            
            # Add caption
            caption_paragraph = doc.add_paragraph("Figure: Diagram extracted from document")
            caption_paragraph.style = 'Caption'
            caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
        except Exception as e:
            logger.warning(f"Error adding figure: {str(e)}")
    
    def __del__(self):
        """Clean up temporary files"""
        try:
            import shutil
            if hasattr(self, 'temp_dir') and os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
        except:
            pass