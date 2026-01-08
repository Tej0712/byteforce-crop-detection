import torchvision.transforms as transforms
from PIL import Image, ImageOps, ImageEnhance
import numpy as np
import cv2
import io
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def transform_image(image):
    """
    Apply standard transformation for model input.
    
    Args:
        image (PIL.Image): Input image
        
    Returns:
        torch.Tensor: Transformed image tensor with batch dimension
    """
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    return transform(image).unsqueeze(0)  # Add batch dimension

def preprocess_image(image_bytes):
    """
    Convert image bytes to PIL Image.
    
    Args:
        image_bytes (bytes): Raw image bytes
        
    Returns:
        PIL.Image: Processed image
    """
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        return image
    except Exception as e:
        logger.error(f"Error preprocessing image: {e}")
        raise ValueError(f"Could not process image: {str(e)}")

def enhance_image(image):
    """
    Apply various enhancements to improve image quality.
    
    Args:
        image (PIL.Image): Input image
        
    Returns:
        PIL.Image: Enhanced image
    """
    # Auto-contrast to improve visibility
    image = ImageOps.autocontrast(image, cutoff=0.5)
    
    # Increase sharpness slightly
    enhancer = ImageEnhance.Sharpness(image)
    image = enhancer.enhance(1.5)
    
    # Boost color slightly
    enhancer = ImageEnhance.Color(image)
    image = enhancer.enhance(1.2)
    
    return image

def detect_leaves(image):
    """
    Detect and highlight leaf areas in the image using color thresholding.
    
    Args:
        image (PIL.Image): Input image
        
    Returns:
        PIL.Image: Image with leaf areas highlighted
        float: Percentage of image that contains leaves
    """
    # Convert PIL to OpenCV format
    open_cv_image = np.array(image)
    open_cv_image = open_cv_image[:, :, ::-1].copy()  # RGB to BGR
    
    # Convert to HSV color space
    hsv = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2HSV)
    
    # Define range of green color in HSV
    lower_green = np.array([25, 40, 40])
    upper_green = np.array([85, 255, 255])
    
    # Threshold the HSV image to get only green colors
    mask = cv2.inRange(hsv, lower_green, upper_green)
    
    # Calculate percentage of green (leaf) area
    leaf_percentage = (np.sum(mask > 0) / (mask.shape[0] * mask.shape[1])) * 100
    
    # Create a highlighted image
    highlighted = open_cv_image.copy()
    highlighted[mask > 0] = [0, 255, 0]  # Highlight leaf areas in bright green
    
    # Convert back to PIL
    highlighted_pil = Image.fromarray(cv2.cvtColor(highlighted, cv2.COLOR_BGR2RGB))
    
    return highlighted_pil, leaf_percentage

def extract_disease_features(image):
    """
    Extract features that might be helpful for disease detection.
    
    Args:
        image (PIL.Image): Input image
        
    Returns:
        dict: Dictionary of extracted features
    """
    # Convert to numpy array
    img_array = np.array(image)
    
    # Convert to HSV for better color analysis
    hsv_img = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
    
    # Extract color histograms
    h_hist = cv2.calcHist([hsv_img], [0], None, [32], [0, 180])
    s_hist = cv2.calcHist([hsv_img], [1], None, [32], [0, 256])
    v_hist = cv2.calcHist([hsv_img], [2], None, [32], [0, 256])
    
    # Normalize histograms
    h_hist = cv2.normalize(h_hist, h_hist, 0, 1, cv2.NORM_MINMAX)
    s_hist = cv2.normalize(s_hist, s_hist, 0, 1, cv2.NORM_MINMAX)
    v_hist = cv2.normalize(v_hist, v_hist, 0, 1, cv2.NORM_MINMAX)
    
    # Calculate texture features (GLCM)
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    
    # Calculate basic image statistics
    mean_val = gray.mean()
    std_val = gray.std()
    
    # Detect edges - can help identify leaf spots, lesions, etc.
    edges = cv2.Canny(gray, 100, 200)
    edge_percentage = (np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])) * 100
    
    # Detect potential disease spots (dark areas on leaves)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    spot_percentage = (np.sum(thresh > 0) / (thresh.shape[0] * thresh.shape[1])) * 100
    
    # Calculate color ratios
    red_mean = img_array[:,:,0].mean()
    green_mean = img_array[:,:,1].mean()
    blue_mean = img_array[:,:,2].mean()
    
    r_g_ratio = red_mean / max(green_mean, 1)  # Avoid division by zero
    
    # Pack features into dictionary
    features = {
        'brightness_mean': mean_val,
        'brightness_std': std_val,
        'edge_percentage': edge_percentage,
        'spot_percentage': spot_percentage,
        'red_green_ratio': r_g_ratio,
        'red_mean': red_mean,
        'green_mean': green_mean,
        'blue_mean': blue_mean
    }
    
    return features

def create_diagnostic_image(image):
    """
    Create a diagnostic version of the image with various analyses.
    
    Args:
        image (PIL.Image): Input image
        
    Returns:
        PIL.Image: Diagnostic image
    """
    # Get image dimensions
    width, height = image.size
    
    # Create a larger canvas for the diagnostic image
    diagnostic = Image.new('RGB', (width * 2, height * 2), (255, 255, 255))
    
    # Original image in top-left
    diagnostic.paste(image, (0, 0))
    
    # Enhanced image in top-right
    enhanced = enhance_image(image)
    diagnostic.paste(enhanced, (width, 0))
    
    # Leaf detection in bottom-left
    leaf_highlight, _ = detect_leaves(image)
    diagnostic.paste(leaf_highlight, (0, height))
    
    # Edge detection in bottom-right
    img_array = np.array(image)
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    # Convert edges to RGB for display
    edges_rgb = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
    edges_pil = Image.fromarray(edges_rgb)
    diagnostic.paste(edges_pil, (width, height))
    
    return diagnostic