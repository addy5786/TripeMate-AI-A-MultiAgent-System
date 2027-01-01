
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
import importlib
import uvicorn
import uuid

from backend import run_travel_agent

base_dir = Path(__file__).resolve().parent


def _load_travel_graph():
    """Load the travel graph from the project module that defines it."""
    module_names = (
        "graph",
        "agent",
        "travel_agent",
        "src.graph",
        "src.agent",
        "src.agents.travel_agent",
    )

    for module_name in module_names:
        try:
            module = importlib.import_module(module_name)
        except (ImportError, ModuleNotFoundError):
            continue

        for attribute_name in (
            "travel_graph",
            "graph",
            "travel_planner_graph",
            "app_graph",
        ):
            graph = getattr(module, attribute_name, None)
            if graph is not None:
                return graph

    return None


travel_graph = _load_travel_graph()

app = FastAPI(
    title="TripMate-AI Agent",
    description="A multi-agent travel planner powered by AI",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=base_dir / "Static"),
    name="static"
)

templates = Jinja2Templates(
    directory=base_dir / "Template"
)


# Request model
class TravelRequest(BaseModel):
    userinput: str
    thread: str | None = None


# Home page
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
         request=request,
        name="index.html",
        context={}
    )


# @app.post("/travel-planner")
# async def travel_planner(data: TravelRequest):

#     try:

#         # 1. Check if user input is empty
#         userinput = data.userinput.strip()

#         if not userinput:
#             return {
#                 "success": False,
#                 "message": "User input cannot be empty.",
#                 "response": None
#             }

#         # 2. Get thread ID
#         thread = data.thread or str(uuid.uuid4())

#         # 3. Run Travel Agent
#         result = run_travel_agent(
#             userinput=userinput,
#             thread=thread
#         )

#         # 4. Extract response content
#         jsonresponse = result["response"]

#         # 5. Return response to frontend
#         return {
#             "success": True,
#             "thread_id": thread,
#             "response": jsonresponse,
#             "llm_calls": result.get("llm_calls", 0)
#         }

#     except Exception as error:

#         # 6. Handle exceptions
#         raise HTTPException(
#             status_code=500,
#             detail={
#                 "success": False,
#                 "message": "Something went wrong while planning your trip.",
#                 "error": str(error)
#             }
#         )


# @app.get("/health")
# async def health_check():
#     return {"status": "ok",
#             "message":"AI Travel Planner is running successfully!"
            
#             }

# @app.get("/favicon.ico")
# async def favicon():
#     return JSONResponse(content={"message": "Favicon not found"}, status_code=404)



@app.post("/travel-planner")
async def travel_planner(data: TravelRequest):
    try:
        userinput = data.userinput.strip()

        if not userinput:
            return {
                "success": False,
                "message": "User input cannot be empty."
            }

        thread = data.thread or str(uuid.uuid4())

        print("User Input:", userinput)
        print("Thread ID:", thread)

        result = run_travel_agent(
            userinput=userinput,
            thread=thread
        )

        print("Agent Result:", result)

        return {
            "success": True,
            "thread_id": thread,
            "response": result["response"],
            "llm_calls": result.get("llm_calls", 0)
        }

    except Exception as error:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    
if __name__ == "__main__":
    uvicorn.run("app:app",
                host="127.0.0.1",
                port=8000,
                reload=True)
