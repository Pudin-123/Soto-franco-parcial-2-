from django import forms
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from .models import Alumno

from io import BytesIO
from PIL import Image
import os

# Tamaño máximo de subida (10 MB)
MAX_UPLOAD_SIZE = 10 * 1024 * 1024


class AlumnoForm(forms.ModelForm):
    class Meta:
        model = Alumno
        fields = ['nombre', 'email', 'edad', 'curso', 'project_pdf', 'photo']

    def clean_project_pdf(self):
        f = self.cleaned_data.get('project_pdf')
        if not f:
            return f

        name = f.name.lower()
        # Validar extensión
        if not name.endswith('.pdf'):
            raise ValidationError('Solo se permiten archivos PDF.')

        # Validar tamaño
        if f.size > MAX_UPLOAD_SIZE:
            raise ValidationError(f'El archivo es demasiado grande (máx. {MAX_UPLOAD_SIZE // (1024*1024)} MB).')

        # Intentar validar la cabecera del archivo (comprobar que comienza con %PDF)
        try:
            head = f.read(4)
            f.seek(0)
            if not head.startswith(b'%PDF'):
                raise ValidationError('El archivo no parece ser un PDF válido.')
        except Exception:
            raise ValidationError('No se pudo validar el archivo PDF.')

        return f

    def clean_photo(self):
        f = self.cleaned_data.get('photo')
        if not f:
            return f
        # Validar tipo básico por content_type
        ctype = getattr(f, 'content_type', '')
        if not ctype.startswith('image/'):
            raise ValidationError('El archivo de foto debe ser una imagen.')

        # Validar tamaño
        if f.size > MAX_UPLOAD_SIZE:
            raise ValidationError(f'La imagen es demasiado grande (máx. {MAX_UPLOAD_SIZE // (1024*1024)} MB).')

        # Validar con Pillow: formato y dimensiones mínimas
        try:
            image = Image.open(f)
            image.verify()
            image.close()
            f.seek(0)
            image = Image.open(f)
            min_w, min_h = 64, 64
            if image.width < min_w or image.height < min_h:
                raise ValidationError(f'La imagen debe tener al menos {min_w}x{min_h} píxeles.')
            if image.format not in ('JPEG', 'PNG', 'GIF', 'WEBP'):
                raise ValidationError('Formato de imagen no soportado. Usa JPEG o PNG.')
            f.seek(0)
        except ValidationError:
            raise
        except Exception:
            raise ValidationError('No se pudo procesar la imagen. Asegúrate de subir un archivo de imagen válido.')

        return f

    def save(self, commit=True):
        """Procesar la imagen (redimensionar) antes de guardar el objeto."""
        instance = super().save(commit=False)

        photo = self.cleaned_data.get('photo')
        if photo:
            try:
                img = Image.open(photo)
                fmt = img.format or 'PNG'
                max_size = (512, 512)
                img.thumbnail(max_size, Image.LANCZOS)

                bio = BytesIO()
                save_format = 'PNG' if fmt == 'PNG' else 'JPEG'
                save_kwargs = {'quality': 85} if save_format == 'JPEG' else {}
                if save_format == 'JPEG' and img.mode in ('RGBA', 'LA'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[-1])
                    img = background

                img.save(bio, format=save_format, **save_kwargs)
                bio.seek(0)

                base, ext = os.path.splitext(photo.name)
                new_ext = '.png' if save_format == 'PNG' else '.jpg'
                filename = f"{base}{new_ext}"
                instance.photo.save(filename, ContentFile(bio.read()), save=False)
            except Exception:
                instance.photo = photo

        if commit:
            instance.save()
            self.save_m2m()
        return instance
