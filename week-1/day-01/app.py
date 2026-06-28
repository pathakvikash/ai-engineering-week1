from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from solution import AIFoundation

app = FastAPI()

# Jinja2 templates for frontend
templates = Jinja2Templates(directory="templates")

# Initialize your foundation class (could also make it per-request)
ai = AIFoundation(model='llama3.2:1b', provider='ollama', debug=True)

@app.post("/chat", response_class=HTMLResponse)
def chat(
    request: Request,
    user_message: str = Form(...),
    system_prompt: str = Form(None)
):
    result = ai.basic_chat(user_message, system_prompt=system_prompt)
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "conversation": ai.conversation_log,
            "system_prompt": system_prompt or "You are a helpful AI assistant."
        }
    )


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "conversation": ai.conversation_log
        }
    )
