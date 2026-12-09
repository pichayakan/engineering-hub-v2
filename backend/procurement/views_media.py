import os
from django.conf import settings
from django.http import FileResponse, Http404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def protected_media_serve(request, path):
    """Serve protected media files only to authenticated users."""
    document_root = os.path.join(settings.MEDIA_ROOT, 'protected')
    fullpath = os.path.join(document_root, path)

    if not os.path.exists(fullpath):
        raise Http404("File not found")

    return FileResponse(open(fullpath, 'rb'), as_attachment=False)
