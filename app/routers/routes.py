from fastapi import APIRouter
from app.models.tech_support_schema import UploadFileToVectorDBValidate, ChatRequestValidate
from app.services.tech_support import chat_query_stream, save_doc_to_db
from fastapi.responses import StreamingResponse

router = APIRouter()

@router.get("/")
def health():
    return {"status": "ok"}


@router.post('/process_pdf_files_to_db')
def putFilesToDB(body: UploadFileToVectorDBValidate):
    return save_doc_to_db(body.file_path, body.collection_name)


@router.post('/chat')
def userChat(body: ChatRequestValidate):
    """Streaming response for faster UX"""
    # response = chat_query(body.message)
    # return {
    #     "response": response
    # }

    return StreamingResponse(
        chat_query_stream(body.message),
        media_type="text/event-stream"
    )