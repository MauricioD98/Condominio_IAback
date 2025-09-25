"""
Servicio simplificado de reconocimiento facial sin dependencias externas problemáticas.
"""
import json
import base64
import numpy as np
from io import BytesIO
from PIL import Image
import logging
from .models import Visitor, VisitorFaceEncoding, VisitorAttendance
from django.utils import timezone

logger = logging.getLogger(__name__)

class SimpleFaceRecognitionService:
    """
    Servicio simplificado de reconocimiento facial que usa características básicas de imagen.
    """
    
    def __init__(self):
        self.logger = logger
    
    def _image_data_to_numpy(self, image_data):
        """Convierte datos de imagen (base64) a un array NumPy."""
        try:
            if isinstance(image_data, str) and 'base64,' in image_data:
                image_data = image_data.split('base64,')[1]
            
            img_bytes = base64.b64decode(image_data)
            img_buffer = BytesIO(img_bytes)
            img_pil = Image.open(img_buffer)
            img_np = np.array(img_pil)
            
            return img_np
        except Exception as e:
            self.logger.error(f"Error convirtiendo imagen: {str(e)}")
            return None
    
    def _extract_basic_features(self, image_np):
        """Extrae características básicas de la imagen."""
        try:
            if len(image_np.shape) == 3:
                height, width, channels = image_np.shape
            else:
                height, width = image_np.shape
                channels = 1
            
            # Características básicas de la imagen
            features = {
                'image_shape': [height, width, channels],
                'aspect_ratio': width / height if height > 0 else 1.0,
                'total_pixels': height * width,
                'brightness': np.mean(image_np) if len(image_np.shape) == 3 else float(np.mean(image_np)),
                'contrast': np.std(image_np) if len(image_np.shape) == 3 else float(np.std(image_np)),
                'center_region': self._get_center_region_features(image_np),
                'edge_density': self._calculate_edge_density(image_np),
                'color_distribution': self._get_color_distribution(image_np)
            }
            
            return features
        except Exception as e:
            self.logger.error(f"Error extrayendo características: {str(e)}")
            return None
    
    def _get_center_region_features(self, image_np):
        """Obtiene características de la región central de la imagen."""
        try:
            height, width = image_np.shape[:2]
            center_h = height // 2
            center_w = width // 2
            
            # Región central (25% del área total)
            region_size_h = height // 4
            region_size_w = width // 4
            
            start_h = center_h - region_size_h
            end_h = center_h + region_size_h
            start_w = center_w - region_size_w
            end_w = center_w + region_size_w
            
            # Asegurar que los índices estén dentro de los límites
            start_h = max(0, start_h)
            end_h = min(height, end_h)
            start_w = max(0, start_w)
            end_w = min(width, end_w)
            
            center_region = image_np[start_h:end_h, start_w:end_w]
            
            return {
                'mean_brightness': float(np.mean(center_region)),
                'std_brightness': float(np.std(center_region)),
                'region_size': center_region.size
            }
        except Exception as e:
            self.logger.error(f"Error calculando región central: {str(e)}")
            return {'mean_brightness': 0, 'std_brightness': 0, 'region_size': 0}
    
    def _calculate_edge_density(self, image_np):
        """Calcula la densidad de bordes usando diferencias simples."""
        try:
            if len(image_np.shape) == 3:
                gray = np.mean(image_np, axis=2)
            else:
                gray = image_np
            
            # Calcular gradientes simples
            grad_x = np.abs(np.diff(gray, axis=1))
            grad_y = np.abs(np.diff(gray, axis=0))
            
            edge_density = (np.mean(grad_x) + np.mean(grad_y)) / 2
            return float(edge_density)
        except Exception as e:
            self.logger.error(f"Error calculando densidad de bordes: {str(e)}")
            return 0.0
    
    def _get_color_distribution(self, image_np):
        """Obtiene la distribución de colores de la imagen."""
        try:
            if len(image_np.shape) == 3:
                # Imagen a color
                r_mean = float(np.mean(image_np[:, :, 0]))
                g_mean = float(np.mean(image_np[:, :, 1]))
                b_mean = float(np.mean(image_np[:, :, 2]))
                
                return {
                    'r_mean': r_mean,
                    'g_mean': g_mean,
                    'b_mean': b_mean,
                    'dominant_color': 'r' if r_mean > g_mean and r_mean > b_mean else 'g' if g_mean > b_mean else 'b'
                }
            else:
                # Imagen en escala de grises
                return {
                    'r_mean': float(np.mean(image_np)),
                    'g_mean': float(np.mean(image_np)),
                    'b_mean': float(np.mean(image_np)),
                    'dominant_color': 'gray'
                }
        except Exception as e:
            self.logger.error(f"Error calculando distribución de colores: {str(e)}")
            return {'r_mean': 0, 'g_mean': 0, 'b_mean': 0, 'dominant_color': 'unknown'}
    
    def extract_face_encoding(self, image_data):
        """Extrae codificación facial simplificada."""
        try:
            image_np = self._image_data_to_numpy(image_data)
            if image_np is None:
                self.logger.error("No se pudo procesar la imagen")
                return None
            
            features = self._extract_basic_features(image_np)
            if features is None:
                self.logger.error("No se pudieron extraer características")
                return None
            
            # Agregar timestamp y metadatos
            features['timestamp'] = timezone.now().isoformat()
            features['encoding_type'] = 'simple'
            
            self.logger.info(f"Codificación extraída: {len(features)} características")
            return features
            
        except Exception as e:
            self.logger.error(f"Error extrayendo codificación facial: {str(e)}")
            return None
    
    def compare_faces(self, encoding1, encoding2, threshold=0.3):
        """
        Compara dos codificaciones faciales usando características básicas.
        """
        try:
            if not encoding1 or not encoding2:
                self.logger.warning("Una o ambas codificaciones están vacías")
                return False, 0.0
            
            similarity_score = 0.0
            total_features = 0
            
            # Comparar forma de imagen
            if 'image_shape' in encoding1 and 'image_shape' in encoding2:
                shape1 = encoding1['image_shape']
                shape2 = encoding2['image_shape']
                
                if len(shape1) == len(shape2):
                    shape_diff = sum(abs(a - b) for a, b in zip(shape1, shape2))
                    max_shape = max(sum(shape1), sum(shape2))
                    shape_similarity = max(0, 1 - (shape_diff / max_shape))
                    similarity_score += shape_similarity * 0.2
                    total_features += 0.2
                    self.logger.info(f"Similitud forma: {shape_similarity:.3f}")
            
            # Comparar relación de aspecto
            if 'aspect_ratio' in encoding1 and 'aspect_ratio' in encoding2:
                ratio_diff = abs(encoding1['aspect_ratio'] - encoding2['aspect_ratio'])
                ratio_similarity = max(0, 1 - ratio_diff)
                similarity_score += ratio_similarity * 0.15
                total_features += 0.15
                self.logger.info(f"Similitud aspecto: {ratio_similarity:.3f}")
            
            # Comparar brillo
            if 'brightness' in encoding1 and 'brightness' in encoding2:
                brightness_diff = abs(encoding1['brightness'] - encoding2['brightness'])
                max_brightness = max(encoding1['brightness'], encoding2['brightness'])
                if max_brightness > 0:
                    brightness_similarity = max(0, 1 - (brightness_diff / max_brightness))
                    similarity_score += brightness_similarity * 0.15
                    total_features += 0.15
                    self.logger.info(f"Similitud brillo: {brightness_similarity:.3f}")
            
            # Comparar contraste
            if 'contrast' in encoding1 and 'contrast' in encoding2:
                contrast_diff = abs(encoding1['contrast'] - encoding2['contrast'])
                max_contrast = max(encoding1['contrast'], encoding2['contrast'])
                if max_contrast > 0:
                    contrast_similarity = max(0, 1 - (contrast_diff / max_contrast))
                    similarity_score += contrast_similarity * 0.15
                    total_features += 0.15
                    self.logger.info(f"Similitud contraste: {contrast_similarity:.3f}")
            
            # Comparar región central
            if 'center_region' in encoding1 and 'center_region' in encoding2:
                center1 = encoding1['center_region']
                center2 = encoding2['center_region']
                
                if 'mean_brightness' in center1 and 'mean_brightness' in center2:
                    center_diff = abs(center1['mean_brightness'] - center2['mean_brightness'])
                    max_center = max(center1['mean_brightness'], center2['mean_brightness'])
                    if max_center > 0:
                        center_similarity = max(0, 1 - (center_diff / max_center))
                        similarity_score += center_similarity * 0.2
                        total_features += 0.2
                        self.logger.info(f"Similitud centro: {center_similarity:.3f}")
            
            # Comparar distribución de colores
            if 'color_distribution' in encoding1 and 'color_distribution' in encoding2:
                color1 = encoding1['color_distribution']
                color2 = encoding2['color_distribution']
                
                if 'dominant_color' in color1 and 'dominant_color' in color2:
                    color_similarity = 1.0 if color1['dominant_color'] == color2['dominant_color'] else 0.5
                    similarity_score += color_similarity * 0.15
                    total_features += 0.15
                    self.logger.info(f"Similitud color: {color_similarity:.3f}")
            
            # Normalizar puntuación
            if total_features > 0:
                final_score = similarity_score / total_features
            else:
                final_score = 0.0
            
            is_match = final_score >= threshold
            
            self.logger.info(f"Comparación final: {final_score:.3f} (threshold: {threshold}) - Match: {is_match}")
            return is_match, final_score
            
        except Exception as e:
            self.logger.error(f"Error comparando caras: {str(e)}")
            return False, 0.0
    
    def register_visitor_face(self, visitor, image_data):
        """Registra la codificación facial de un visitante."""
        try:
            face_encoding = self.extract_face_encoding(image_data)
            if not face_encoding:
                self.logger.error("No se pudo extraer codificación facial")
                return False
            
            # Guardar o actualizar codificación
            face_enc, created = VisitorFaceEncoding.objects.get_or_create(
                visitor=visitor,
                defaults={
                    'face_encoding': json.dumps(face_encoding),
                    'confidence_threshold': 0.3  # Umbral muy sensible
                }
            )
            
            if not created:
                face_enc.face_encoding = json.dumps(face_encoding)
                face_enc.save()
            
            self.logger.info(f"Codificación facial registrada para {visitor}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error registrando codificación facial: {str(e)}")
            return False
    
    def recognize_visitor(self, image_data, threshold=0.3):
        """Reconoce un visitante a partir de una imagen."""
        try:
            current_encoding = self.extract_face_encoding(image_data)
            if not current_encoding:
                return None, 0.0
            
            # Buscar visitantes con codificaciones faciales
            face_encodings = VisitorFaceEncoding.objects.all()
            best_match = None
            best_score = 0.0
            
            self.logger.info(f"Comparando con {face_encodings.count()} codificaciones faciales registradas")
            
            for face_enc in face_encodings:
                try:
                    stored_encoding = json.loads(face_enc.face_encoding)
                    is_match, score = self.compare_faces(
                        current_encoding, 
                        stored_encoding, 
                        face_enc.confidence_threshold
                    )
                    
                    self.logger.info(f"Visitante {face_enc.visitor}: score={score:.3f}, threshold={face_enc.confidence_threshold:.3f}, match={is_match}")
                    
                    if is_match and score > best_score:
                        best_match = face_enc.visitor
                        best_score = score
                        self.logger.info(f"Nuevo mejor match: {best_match} con score {best_score:.3f}")
                        
                except Exception as e:
                    self.logger.error(f"Error comparando con visitante {face_enc.visitor.id}: {str(e)}")
                    continue
            
            if best_match and best_score >= threshold:
                self.logger.info(f"Visitante reconocido: {best_match} (confianza: {best_score:.3f})")
                return best_match, best_score
            else:
                self.logger.info(f"No se reconoció ningún visitante (mejor puntuación: {best_score:.3f})")
                return None, 0.0
                
        except Exception as e:
            self.logger.error(f"Error reconociendo visitante: {str(e)}")
            return None, 0.0
    
    def record_attendance(self, visitor, attendance_type, image_data, camera_location="", notes=""):
        """Registra la asistencia de un visitante."""
        try:
            # Verificar que el visitante tenga codificación facial
            try:
                face_encoding_obj = VisitorFaceEncoding.objects.get(visitor=visitor)
                threshold = face_encoding_obj.confidence_threshold
                self.logger.info(f"Usando umbral de confianza: {threshold} para {visitor}")
            except VisitorFaceEncoding.DoesNotExist:
                self.logger.error(f"No se encontró codificación facial para {visitor}")
                return None, 0.0
            
            # Extraer codificación facial de la imagen actual
            current_encoding = self.extract_face_encoding(image_data)
            if not current_encoding:
                self.logger.error("No se pudo extraer codificación facial de la imagen actual")
                return None, 0.0
            
            # Obtener codificación almacenada del visitante
            stored_encoding = json.loads(face_encoding_obj.face_encoding)
            
            # Comparar directamente
            is_match, confidence = self.compare_faces(current_encoding, stored_encoding, threshold)
            
            self.logger.info(f"Comparación directa: match={is_match}, confidence={confidence:.3f}, threshold={threshold}")
            
            if not is_match:
                self.logger.warning(f"No se pudo reconocer al visitante (confianza: {confidence:.3f}, umbral: {threshold})")
                return None, 0.0
            
            # Crear registro de asistencia
            attendance = VisitorAttendance.objects.create(
                visitor=visitor,
                attendance_type=attendance_type,
                confidence_score=confidence,
                camera_location=camera_location,
                notes=notes
            )
            
            self.logger.info(f"Asistencia registrada: {visitor} - {attendance_type} (confianza: {confidence:.3f})")
            return attendance, confidence
            
        except Exception as e:
            self.logger.error(f"Error registrando asistencia: {str(e)}")
            return None, 0.0
