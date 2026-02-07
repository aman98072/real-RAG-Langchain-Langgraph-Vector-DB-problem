from pydantic import BaseModel

class ChatRequestValidate(BaseModel):
    message: str

class UploadFileToVectorDBValidate(BaseModel):
    file_path: str
    collection_name: str