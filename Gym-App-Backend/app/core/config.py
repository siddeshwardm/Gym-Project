from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "gym_management"
    jwt_secret_key: str = "your-secret-key-here"
    jwt_algorithm: str = "HS256"
    return_dev_tokens: bool = False
    # Token expires after 365 days (525600 minutes) - effectively persistent login
    # Users stay logged in unless they explicitly logout
    jwt_access_token_expire_minutes: int = 525600  # 365 days
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""

    class Config:
        env_file = ".env"


settings = Settings()

