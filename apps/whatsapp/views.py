import json

from django.conf import settings
from django.http import HttpRequest, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .services.cloud_api import send_document_message, send_image_message, send_text_message, upload_media


@ensure_csrf_cookie
def sender_page(request: HttpRequest):
    return render(request, "whatsapp/sender.html")


@require_POST
def send_message_api(request: HttpRequest):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except ValueError:
        return JsonResponse({"ok": False, "error": "JSON inválido"}, status=400)

    to = (payload.get("to") or "").strip()
    body = (payload.get("body") or "").strip()

    result = send_text_message(
        access_token=getattr(settings, "WHATSAPP_ACCESS_TOKEN", ""),
        phone_number_id=getattr(settings, "WHATSAPP_PHONE_NUMBER_ID", ""),
        api_version=getattr(settings, "WHATSAPP_API_VERSION", "v25.0"),
        to=to,
        body=body,
    )

    return JsonResponse(
        {"ok": result.ok, "status_code": result.status_code, "data": result.data},
        status=200 if result.ok else result.status_code,
    )


@require_POST
def send_media_api(request: HttpRequest):
    media_type = (request.POST.get("type") or "").strip().lower()
    to = (request.POST.get("to") or "").strip()
    caption = (request.POST.get("caption") or "").strip()
    filename = (request.POST.get("filename") or "").strip()

    uploaded = request.FILES.get("file")
    if uploaded is None:
        return JsonResponse({"ok": False, "error": "Falta el archivo"}, status=400)

    content_type = (getattr(uploaded, "content_type", "") or "").lower()
    if media_type == "image":
        if not content_type.startswith("image/"):
            return JsonResponse({"ok": False, "error": "El archivo debe ser una imagen"}, status=400)
    elif media_type in {"pdf", "document"}:
        media_type = "document"
        if content_type != "application/pdf":
            return JsonResponse({"ok": False, "error": "El archivo debe ser un PDF"}, status=400)
    else:
        return JsonResponse({"ok": False, "error": "type inválido (usa image o pdf)"}, status=400)

    access_token = getattr(settings, "WHATSAPP_ACCESS_TOKEN", "")
    phone_number_id = getattr(settings, "WHATSAPP_PHONE_NUMBER_ID", "")
    api_version = getattr(settings, "WHATSAPP_API_VERSION", "v25.0")

    upload_result = upload_media(
        access_token=access_token,
        phone_number_id=phone_number_id,
        api_version=api_version,
        file_name=getattr(uploaded, "name", "file"),
        file_obj=uploaded,
        content_type=content_type or "application/octet-stream",
    )
    if not upload_result.ok:
        return JsonResponse(
            {"ok": False, "stage": "upload", "status_code": upload_result.status_code, "data": upload_result.data},
            status=upload_result.status_code,
        )

    media_id = (upload_result.data.get("id") or "").strip()
    if not media_id:
        return JsonResponse(
            {"ok": False, "stage": "upload", "error": "La API no devolvió media id", "data": upload_result.data},
            status=502,
        )

    if media_type == "image":
        result = send_image_message(
            access_token=access_token,
            phone_number_id=phone_number_id,
            api_version=api_version,
            to=to,
            media_id=media_id,
            caption=caption,
        )
    else:
        result = send_document_message(
            access_token=access_token,
            phone_number_id=phone_number_id,
            api_version=api_version,
            to=to,
            media_id=media_id,
            caption=caption,
            filename=filename or getattr(uploaded, "name", ""),
        )

    return JsonResponse(
        {
            "ok": result.ok,
            "status_code": result.status_code,
            "data": result.data,
            "media": {"id": media_id},
        },
        status=200 if result.ok else result.status_code,
    )
