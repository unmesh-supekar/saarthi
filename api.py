import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from schemas.chat_schemas import ChatSchemas
import uvicorn

from main import ServiceNowAssistant


app = FastAPI(title="SAARTHI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = ServiceNowAssistant()
 

@app.post("/chat")
def chat(request: ChatSchemas):
    try:
        result = orchestrator.process_query(request.message)
        answer = { 
            "status_code": 200,
            "status": "success",
            "data": result,
            "message": "request completed"
        }
        return answer
    except Exception as e:
        answer = { 
            "status_code": 400,
            "status": "error",
            "data": "Error",
            "message": f"Error occured:{str(e)}"
        }
        return answer



@app.get("/health")
def health():
    answer = { 
            "status_code": 200,
            "status": "success",
            "data": "Ok",
            "message": "request completed"
        }
    return answer


if __name__ == "__main__":

    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)