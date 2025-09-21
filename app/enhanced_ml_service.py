"""
Enhanced ML Service - Comprehensive Image Analysis
Multiple AI models: object detection, classification, text recognition
"""

from transformers import pipeline, AutoTokenizer, AutoModel
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import io
import logging
import torch
import easyocr
from typing import List, Dict, Any, Tuple
import time

logger = logging.getLogger(__name__)

class EnhancedMLService:
    """Comprehensive AI image analysis service"""
    
    def __init__(self):
        self.models_loaded = False
        self.object_detector = None
        self.image_classifier = None
        self.ocr_reader = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"ML Service initialized on device: {self.device}")
    
    async def load_models(self):
        """Load all AI models on startup"""
        if self.models_loaded:
            return
        
        try:
            logger.info("Loading AI models...")
            start_time = time.time()
            
            # 1. Object Detection Model (DETR - Detection Transformer)
            logger.info("Loading object detection model...")
            self.object_detector = pipeline(
                "object-detection",
                model="facebook/detr-resnet-50",
                device=0 if self.device == "cuda" else -1
            )
            
            # 2. Image Classification Model (ViT - Vision Transformer)
            logger.info("Loading image classification model...")
            self.image_classifier = pipeline(
                "image-classification",
                model="google/vit-base-patch16-224",
                device=0 if self.device == "cuda" else -1
            )
            
            # 3. OCR Model (EasyOCR for text detection)
            logger.info("Loading OCR model...")
            self.ocr_reader = easyocr.Reader(['en'], gpu=(self.device == "cuda"))
            
            load_time = time.time() - start_time
            logger.info(f"All AI models loaded successfully in {load_time:.2f}s")
            self.models_loaded = True
            
        except Exception as e:
            logger.error(f"Failed to load AI models: {e}")
            raise
    
    async def comprehensive_image_analysis(self, image: Image.Image) -> Dict[str, Any]:
        """
        Run comprehensive analysis on uploaded image:
        1. Object detection with bounding boxes
        2. Image classification 
        3. Text detection (OCR)
        4. Scene analysis
        """
        if not self.models_loaded:
            await self.load_models()
        
        results = {
            "detections": [],
            "classifications": [],
            "text_regions": [],
            "scene_analysis": {},
            "processing_times": {}
        }
        
        try:
            # 1. Object Detection
            start_time = time.time()
            object_results = self.run_object_detection(image)
            results["detections"] = object_results
            results["processing_times"]["object_detection"] = time.time() - start_time
            
            # 2. Image Classification
            start_time = time.time()
            classification_results = self.run_image_classification(image)
            results["classifications"] = classification_results
            results["processing_times"]["classification"] = time.time() - start_time
            
            # 3. Text Detection (OCR)
            start_time = time.time()
            text_results = self.run_text_detection(image)
            results["text_regions"] = text_results
            results["processing_times"]["text_detection"] = time.time() - start_time
            
            # 4. Scene Analysis
            start_time = time.time()
            scene_results = self.analyze_scene(image, object_results, classification_results)
            results["scene_analysis"] = scene_results
            results["processing_times"]["scene_analysis"] = time.time() - start_time
            
            logger.info(f"Comprehensive analysis completed: {len(object_results)} objects, "
                       f"{len(text_results)} text regions, {len(classification_results)} classifications")
            
        except Exception as e:
            logger.error(f"Error in comprehensive analysis: {e}")
            raise
        
        return results
    
    def run_object_detection(self, image: Image.Image) -> List[Dict[str, Any]]:
        """Run object detection with DETR model"""
        try:
            # Run detection
            detections = self.object_detector(image)
            
            # Process results
            objects = []
            color_map = self._get_color_map()
            
            for detection in detections:
                if detection['score'] > 0.5:  # Confidence threshold
                    bbox = detection['box']
                    class_name = detection['label']
                    confidence = detection['score']
                    category = self._categorize_object(class_name)
                    color = color_map.get(category, "#808080")
                    
                    objects.append({
                        "type": "object",
                        "class_name": class_name,
                        "confidence": float(confidence),
                        "bounding_box": {
                            "x": float(bbox['xmin']),
                            "y": float(bbox['ymin']),
                            "width": float(bbox['xmax'] - bbox['xmin']),
                            "height": float(bbox['ymax'] - bbox['ymin'])
                        },
                        "color": color,
                        "category": category,
                        "model": "DETR-ResNet50"
                    })
            
            return objects
            
        except Exception as e:
            logger.error(f"Object detection failed: {e}")
            return []
    
    def run_image_classification(self, image: Image.Image) -> List[Dict[str, Any]]:
        """Run image classification with Vision Transformer"""
        try:
            # Run classification
            results = self.image_classifier(image)
            
            # Process top 5 predictions
            classifications = []
            for result in results[:5]:
                classifications.append({
                    "class_name": result['label'],
                    "confidence": float(result['score']),
                    "model": "ViT-Base-Patch16"
                })
            
            return classifications
            
        except Exception as e:
            logger.error(f"Image classification failed: {e}")
            return []
    
    def run_text_detection(self, image: Image.Image) -> List[Dict[str, Any]]:
        """Run OCR text detection with EasyOCR"""
        try:
            # Convert PIL to numpy array
            img_array = np.array(image)
            
            # Run OCR
            results = self.ocr_reader.readtext(img_array)
            
            # Process results
            text_regions = []
            for result in results:
                bbox_points, text, confidence = result
                
                if confidence > 0.5:  # Text confidence threshold
                    # Convert bbox points to rectangle
                    x_coords = [point[0] for point in bbox_points]
                    y_coords = [point[1] for point in bbox_points]
                    
                    x_min, x_max = min(x_coords), max(x_coords)
                    y_min, y_max = min(y_coords), max(y_coords)
                    
                    text_regions.append({
                        "type": "text",
                        "text": text,
                        "confidence": float(confidence),
                        "bounding_box": {
                            "x": float(x_min),
                            "y": float(y_min),
                            "width": float(x_max - x_min),
                            "height": float(y_max - y_min)
                        },
                        "color": "#FF69B4",  # Hot pink for text
                        "category": "text",
                        "model": "EasyOCR"
                    })
            
            return text_regions
            
        except Exception as e:
            logger.error(f"Text detection failed: {e}")
            return []
    
    def analyze_scene(self, image: Image.Image, objects: List[Dict], 
                     classifications: List[Dict]) -> Dict[str, Any]:
        """Analyze overall scene composition and context"""
        try:
            scene_analysis = {
                "object_count": len(objects),
                "primary_scene": classifications[0]['class_name'] if classifications else "unknown",
                "scene_confidence": classifications[0]['confidence'] if classifications else 0.0,
                "dominant_categories": self._get_dominant_categories(objects),
                "image_properties": {
                    "width": image.width,
                    "height": image.height,
                    "aspect_ratio": round(image.width / image.height, 2),
                    "mode": image.mode
                },
                "complexity_score": self._calculate_complexity_score(objects, classifications)
            }
            
            return scene_analysis
            
        except Exception as e:
            logger.error(f"Scene analysis failed: {e}")
            return {}
    
    def draw_comprehensive_annotations(self, image: Image.Image, 
                                     analysis_results: Dict[str, Any]) -> Image.Image:
        """Draw all annotations: objects, text, and classifications"""
        try:
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convert to OpenCV format
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Draw object detections
            for obj in analysis_results.get("detections", []):
                self._draw_detection(img_cv, obj, "OBJECT")
            
            # Draw text regions
            for text_region in analysis_results.get("text_regions", []):
                self._draw_text_region(img_cv, text_region)
            
            # Add scene information overlay
            self._draw_scene_overlay(img_cv, analysis_results.get("scene_analysis", {}))
            
            # Convert back to PIL
            img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
            return Image.fromarray(img_rgb)
            
        except Exception as e:
            logger.error(f"Failed to draw annotations: {e}")
            return image
    
    def _draw_detection(self, img_cv: np.ndarray, detection: Dict, detection_type: str):
        """Draw bounding box and label for object detection"""
        bbox = detection["bounding_box"]
        x, y, w, h = int(bbox["x"]), int(bbox["y"]), int(bbox["width"]), int(bbox["height"])
        
        # Color
        color_hex = detection["color"]
        color_bgr = self._hex_to_bgr(color_hex)
        
        # Draw bounding box
        cv2.rectangle(img_cv, (x, y), (x + w, y + h), color_bgr, 2)
        
        # Prepare label
        label = f"{detection['class_name']}: {detection['confidence']:.2f}"
        if detection_type == "TEXT":
            label = f"TEXT: {detection.get('text', '')[:20]}"
        
        # Draw label background
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        cv2.rectangle(img_cv, (x, y - label_size[1] - 10), 
                     (x + label_size[0], y), color_bgr, -1)
        
        # Draw label text
        cv2.putText(img_cv, label, (x, y - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    def _draw_text_region(self, img_cv: np.ndarray, text_region: Dict):
        """Draw text detection with special styling"""
        bbox = text_region["bounding_box"]
        x, y, w, h = int(bbox["x"]), int(bbox["y"]), int(bbox["width"]), int(bbox["height"])
        
        # Pink color for text
        color_bgr = (180, 105, 255)  # Hot pink in BGR
        
        # Draw dashed rectangle for text
        self._draw_dashed_rectangle(img_cv, (x, y), (x + w, y + h), color_bgr, 2)
        
        # Label
        text = text_region.get('text', '')[:30]  # Limit text length
        label = f"TEXT: {text}"
        
        # Draw label
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
        cv2.rectangle(img_cv, (x, y - label_size[1] - 8), 
                     (x + label_size[0], y), color_bgr, -1)
        cv2.putText(img_cv, label, (x, y - 3), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    def _draw_scene_overlay(self, img_cv: np.ndarray, scene_analysis: Dict):
        """Draw scene information overlay"""
        if not scene_analysis:
            return
        
        height, width = img_cv.shape[:2]
        
        # Scene info text
        scene_text = f"Scene: {scene_analysis.get('primary_scene', 'unknown')}"
        object_text = f"Objects: {scene_analysis.get('object_count', 0)}"
        
        # Draw semi-transparent overlay
        overlay = img_cv.copy()
        cv2.rectangle(overlay, (10, 10), (400, 70), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, img_cv, 0.3, 0, img_cv)
        
        # Draw text
        cv2.putText(img_cv, scene_text, (15, 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(img_cv, object_text, (15, 55), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    def _draw_dashed_rectangle(self, img: np.ndarray, pt1: Tuple, pt2: Tuple, color, thickness):
        """Draw a dashed rectangle"""
        x1, y1 = pt1
        x2, y2 = pt2
        
        # Draw dashed lines
        dash_length = 10
        for i in range(x1, x2, dash_length * 2):
            cv2.line(img, (i, y1), (min(i + dash_length, x2), y1), color, thickness)
            cv2.line(img, (i, y2), (min(i + dash_length, x2), y2), color, thickness)
        
        for i in range(y1, y2, dash_length * 2):
            cv2.line(img, (x1, i), (x1, min(i + dash_length, y2)), color, thickness)
            cv2.line(img, (x2, i), (x2, min(i + dash_length, y2)), color, thickness)
    
    def _get_color_map(self) -> Dict[str, str]:
        """Get color mapping for different object categories"""
        return {
            "person": "#FF6B6B",      # Red
            "animal": "#4ECDC4",      # Teal
            "vehicle": "#45B7D1",     # Blue
            "furniture": "#96CEB4",   # Green
            "electronics": "#FFEAA7", # Yellow
            "food": "#DDA0DD",        # Plum
            "sports": "#F7DC6F",      # Light Yellow
            "household": "#BB8FCE",   # Light Purple
            "clothing": "#85C1E9",    # Light Blue
            "tools": "#F8C471",       # Orange
            "text": "#FF69B4"         # Hot Pink
        }
    
    def _categorize_object(self, class_name: str) -> str:
        """Categorize detected objects"""
        categories = {
            # People
            "person": "person",
            
            # Animals
            "bird": "animal", "cat": "animal", "dog": "animal", "horse": "animal",
            "sheep": "animal", "cow": "animal", "elephant": "animal", "bear": "animal",
            "zebra": "animal", "giraffe": "animal",
            
            # Vehicles
            "bicycle": "vehicle", "car": "vehicle", "motorcycle": "vehicle", "airplane": "vehicle",
            "bus": "vehicle", "train": "vehicle", "truck": "vehicle", "boat": "vehicle",
            
            # Furniture
            "chair": "furniture", "couch": "furniture", "potted plant": "furniture",
            "bed": "furniture", "dining table": "furniture", "toilet": "furniture",
            
            # Electronics
            "tv": "electronics", "laptop": "electronics", "mouse": "electronics",
            "remote": "electronics", "keyboard": "electronics", "cell phone": "electronics",
            "microwave": "electronics", "oven": "electronics", "toaster": "electronics",
            "sink": "electronics", "refrigerator": "electronics",
            
            # Food items
            "banana": "food", "apple": "food", "sandwich": "food", "orange": "food",
            "broccoli": "food", "carrot": "food", "hot dog": "food", "pizza": "food",
            "donut": "food", "cake": "food",
            
            # Sports
            "frisbee": "sports", "skis": "sports", "snowboard": "sports",
            "sports ball": "sports", "kite": "sports", "baseball bat": "sports",
            "baseball glove": "sports", "skateboard": "sports", "surfboard": "sports",
            "tennis racket": "sports",
            
            # Household items
            "bottle": "household", "wine glass": "household", "cup": "household",
            "fork": "household", "knife": "household", "spoon": "household",
            "bowl": "household", "umbrella": "household", "handbag": "household",
            "tie": "clothing", "suitcase": "household", "clock": "household",
            "vase": "household", "scissors": "tools", "teddy bear": "household",
            "hair drier": "tools", "toothbrush": "household"
        }
        
        return categories.get(class_name.lower(), "household")
    
    def _get_dominant_categories(self, objects: List[Dict]) -> List[str]:
        """Get the most common object categories"""
        if not objects:
            return []
        
        category_counts = {}
        for obj in objects:
            category = obj.get("category", "unknown")
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Sort by count and return top 3
        sorted_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        return [cat for cat, count in sorted_categories[:3]]
    
    def _calculate_complexity_score(self, objects: List[Dict], 
                                   classifications: List[Dict]) -> float:
        """Calculate scene complexity score (0-1)"""
        # Base score from number of objects
        object_score = min(len(objects) / 10.0, 1.0)  # Max at 10 objects
        
        # Diversity score from categories
        categories = set(obj.get("category", "unknown") for obj in objects)
        diversity_score = min(len(categories) / 5.0, 1.0)  # Max at 5 different categories
        
        # Classification confidence score
        conf_score = classifications[0]['confidence'] if classifications else 0.5
        
        # Combined complexity score
        complexity = (object_score * 0.4 + diversity_score * 0.4 + conf_score * 0.2)
        return round(complexity, 2)
    
    def _hex_to_bgr(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to BGR tuple for OpenCV"""
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return (rgb[2], rgb[1], rgb[0])  # Convert RGB to BGR

# Global ML service instance
ml_service = EnhancedMLService()
