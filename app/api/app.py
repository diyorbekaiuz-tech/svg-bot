from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.api.routes import admin, stats
from app.config import settings

app = FastAPI(title="SVG Bot Admin Panel")

app.mount("/static", StaticFiles(directory="app/api/static"), name="static")

templates = Jinja2Templates(directory="app/api/templates")

app.include_router(admin.router)
app.include_router(stats.router)

@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})
