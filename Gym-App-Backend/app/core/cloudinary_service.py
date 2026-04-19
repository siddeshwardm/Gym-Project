import cloudinary
import cloudinary.uploader
import cloudinary.api
from app.core.config import settings
from fastapi import UploadFile, File, HTTPException, status
from typing import Optional, Dict, Any
import io
from PIL import Image
import os


cloudinary.config(
    cloud_name=settings.cloudinary_cloud_name,
    api_key=settings.cloudinary_api_key,
    api_secret=settings.cloudinary_api_secret
)


async def upload_media(file: UploadFile, folder: str = "gym_app/exercises") -> Dict[str, str]:
    """
    Upload video/image to Cloudinary, generate thumbnail for video
    """
    if not settings.cloudinary_cloud_name:
        raise HTTPException(status_code=500, detail="Cloudinary not configured")

    content_type = file.content_type or ""
    
    # Validate file type
    if "video" in content_type:
        resource_type = "video"
    elif "image" in content_type:
        resource_type = "image"
    else:
        raise HTTPException(status_code=400, detail="Only images/videos allowed")

    contents = await file.read()
    
    upload_result = cloudinary.uploader.upload(
        contents,
        folder=folder,
        resource_type=resource_type,
        public_id=file.filename,
        overwrite=True
    )

    media_url = upload_result["secure_url"]
    public_id = upload_result["public_id"]
    
    thumbnail_url = None
    if resource_type == "video":
        # Generate thumbnail at 10% of video duration
        thumbnail_result = cloudinary.uploader.upload(
            f"{public_id}.jpg",
            folder=f"{folder}/thumbnails",
            resource_type="image",
            format="jpg",
            quality="auto",
            overwrite=True
        )
        thumbnail_url = thumbnail_result["secure_url"]

    return {
        "media_url": media_url,
        "thumbnail_url": thumbnail_url
    }


async def delete_media(public_id: str):
    """Delete media from Cloudinary"""
    cloudinary.uploader.destroy(public_id)
