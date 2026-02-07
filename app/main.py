from fastapi import FastAPI
from app.config.constant import APP_NAME
from app.routers.routes import router

app = FastAPI(
    title = APP_NAME
)

app.include_router(router) # it will attach all routes
