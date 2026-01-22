#!/usr/bin/env python3
"""
Create demo images for testing the OCR application
"""

import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_demo_images():
    """Create sample images for testing OCR functionality"""
    
    # Create demo directory
    demo_dir = "demo_images"
    if not os.path.exists(demo_dir):
        os.makedirs(demo_dir)
        logger.info(f"Created directory: {demo_dir}")
    
    # Demo 1: Simple text document
    create_simple_text_document(demo_dir)
    
    # Demo 2: Document with equations
    create_equation_document(demo_dir)
    
    # Demo 3: Document with table
    create_table_document(demo_dir)
    
    logger.info(f"Demo images created in '{demo_dir}' directory")
    logger.info("You can use these images to test the OCR application")

def create_simple_text_document(output_dir):
    """Create a simple text document image"""
    
    # Create image
    width, height = 800, 600
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    try:
        # Try to load a better font
        font_title = ImageFont.load_default()
        font_text = ImageFont.load_default()
    except:
        font_title = None
        font_text = None
    
    # Add title
    title = "Sample Document"
    draw.text((50, 50), title, fill='black', font=font_title)
    
    # Add paragraphs
    paragraphs = [
        "This is a sample document created for testing the OCR application.",
        "The application should be able to extract this text and convert it",
        "into an editable Word document while preserving the structure.",
        "",
        "Key Features:",
        "• High accuracy text recognition",
        "• Layout preservation",
        "• Multiple format support",
        "• Mathematical equation detection",
        "",
        "This paragraph demonstrates the ability to handle multiple lines",
        "of text with proper spacing and formatting. The OCR system",
        "should maintain the original document structure."
    ]
    
    y_position = 120
    for paragraph in paragraphs:
        if paragraph.startswith("•"):
            # Bullet point
            draw.text((70, y_position), paragraph, fill='black', font=font_text)
        elif paragraph == "Key Features:":
            # Subheading
            draw.text((50, y_position), paragraph, fill='black', font=font_title)
        else:
            # Regular text
            draw.text((50, y_position), paragraph, fill='black', font=font_text)
        y_position += 30
    
    # Save image
    output_path = os.path.join(output_dir, "demo_text_document.png")
    img.save(output_path)
    logger.info(f"Created: {output_path}")

def create_equation_document(output_dir):
    """Create a document with mathematical equations"""
    
    # Create image
    width, height = 800, 600
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.load_default()
    except:
        font = None
    
    # Add title
    draw.text((50, 50), "Mathematical Equations", fill='black', font=font)
    
    # Add text with equations (simplified representation)
    equations = [
        "The quadratic formula is:",
        "x = (-b ± √(b² - 4ac)) / 2a",
        "",
        "Einstein's mass-energy equivalence:",
        "E = mc²",
        "",
        "The area of a circle:",
        "A = πr²",
        "",
        "Pythagorean theorem:",
        "a² + b² = c²",
        "",
        "Integration example:",
        "∫ x dx = x²/2 + C"
    ]
    
    y_position = 120
    for equation in equations:
        if any(symbol in equation for symbol in ['=', '±', '√', '²', '∫', 'π']):
            # This looks like an equation - center it
            text_width = len(equation) * 8  # Rough estimate
            x_position = (width - text_width) // 2
            draw.text((x_position, y_position), equation, fill='black', font=font)
        else:
            # Regular text
            draw.text((50, y_position), equation, fill='black', font=font)
        y_position += 35
    
    # Draw some simple fraction lines to simulate equations
    # Fraction line for quadratic formula
    draw.line([(300, 180), (500, 180)], fill='black', width=2)
    
    # Save image
    output_path = os.path.join(output_dir, "demo_equations.png")
    img.save(output_path)
    logger.info(f"Created: {output_path}")

def create_table_document(output_dir):
    """Create a document with a table"""
    
    # Create image
    width, height = 800, 600
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.load_default()
    except:
        font = None
    
    # Add title
    draw.text((50, 50), "Sample Table Document", fill='black', font=font)
    
    # Add description
    draw.text((50, 100), "The following table shows sample data:", fill='black', font=font)
    
    # Draw table
    table_x = 100
    table_y = 150
    cell_width = 150
    cell_height = 40
    rows = 4
    cols = 3
    
    # Table data
    table_data = [
        ["Product", "Price", "Quantity"],
        ["Laptop", "$999", "5"],
        ["Mouse", "$25", "20"],
        ["Keyboard", "$75", "15"]
    ]
    
    # Draw table grid
    for row in range(rows + 1):
        y = table_y + row * cell_height
        draw.line([(table_x, y), (table_x + cols * cell_width, y)], fill='black', width=1)
    
    for col in range(cols + 1):
        x = table_x + col * cell_width
        draw.line([(x, table_y), (x, table_y + rows * cell_height)], fill='black', width=1)
    
    # Add table content
    for row in range(rows):
        for col in range(cols):
            text = table_data[row][col]
            x = table_x + col * cell_width + 10
            y = table_y + row * cell_height + 10
            
            # Make header row bold (simulate with darker text)
            if row == 0:
                draw.text((x, y), text, fill='black', font=font)
                # Add underline for header
                text_width = len(text) * 8
                draw.line([(x, y + 20), (x + text_width, y + 20)], fill='black', width=1)
            else:
                draw.text((x, y), text, fill='black', font=font)
    
    # Add footer text
    draw.text((50, 350), "Table Caption: Sample product inventory data", fill='gray', font=font)
    
    # Save image
    output_path = os.path.join(output_dir, "demo_table.png")
    img.save(output_path)
    logger.info(f"Created: {output_path}")

def create_mixed_content_document(output_dir):
    """Create a document with mixed content (text, equations, and diagrams)"""
    
    # Create image
    width, height = 1000, 800
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    try:
        font_title = ImageFont.load_default()
        font_text = ImageFont.load_default()
    except:
        font_title = None
        font_text = None
    
    # Title
    draw.text((50, 30), "Complex Document Example", fill='black', font=font_title)
    
    # Introduction paragraph
    intro_text = [
        "This document demonstrates the OCR application's ability to handle",
        "complex documents with mixed content including text, equations,",
        "and simple diagrams."
    ]
    
    y_pos = 80
    for line in intro_text:
        draw.text((50, y_pos), line, fill='black', font=font_text)
        y_pos += 25
    
    # Section 1: Mathematical Content
    y_pos += 20
    draw.text((50, y_pos), "1. Mathematical Equations", fill='black', font=font_title)
    y_pos += 30
    
    draw.text((70, y_pos), "The fundamental theorem of calculus:", fill='black', font=font_text)
    y_pos += 25
    draw.text((100, y_pos), "∫[a,b] f'(x)dx = f(b) - f(a)", fill='black', font=font_text)
    y_pos += 40
    
    # Section 2: Simple Diagram
    draw.text((50, y_pos), "2. Geometric Diagram", fill='black', font=font_title)
    y_pos += 30
    
    # Draw a simple triangle
    triangle_points = [(150, y_pos + 50), (250, y_pos + 50), (200, y_pos)]
    draw.polygon(triangle_points, outline='black', width=2)
    
    # Label the triangle
    draw.text((180, y_pos + 60), "Triangle ABC", fill='black', font=font_text)
    
    y_pos += 100
    
    # Section 3: Conclusion
    draw.text((50, y_pos), "3. Conclusion", fill='black', font=font_title)
    y_pos += 30
    
    conclusion_text = [
        "This example shows how the OCR system should preserve:",
        "• Document structure and headings",
        "• Mathematical notation",
        "• Simple geometric figures",
        "• Text formatting and layout"
    ]
    
    for line in conclusion_text:
        draw.text((50, y_pos), line, fill='black', font=font_text)
        y_pos += 25
    
    # Save image
    output_path = os.path.join(output_dir, "demo_mixed_content.png")
    img.save(output_path)
    logger.info(f"Created: {output_path}")

def main():
    """Create all demo images"""
    logger.info("Creating demo images for OCR testing...")
    
    try:
        create_demo_images()
        create_mixed_content_document("demo_images")
        
        logger.info("\n" + "="*50)
        logger.info("Demo images created successfully!")
        logger.info("="*50)
        logger.info("Files created:")
        logger.info("• demo_images/demo_text_document.png - Simple text document")
        logger.info("• demo_images/demo_equations.png - Document with equations")
        logger.info("• demo_images/demo_table.png - Document with table")
        logger.info("• demo_images/demo_mixed_content.png - Complex mixed content")
        logger.info("\nYou can now test the OCR application with these images!")
        
    except Exception as e:
        logger.error(f"Error creating demo images: {str(e)}")
        return False
    
    return True

if __name__ == '__main__':
    main()