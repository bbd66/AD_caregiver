from fastapi import APIRouter, HTTPException
from schemas.deepseek import DeepSeekRequest, DeepSeekResponse
from services.deepseek import deepseek_service

router = APIRouter()

@router.post("/chat", response_model=DeepSeekResponse)
async def chat_with_deepseek(request: DeepSeekRequest):
    try:
        reply = await deepseek_service.get_response(
            "你是阿尔茨海默病家庭照护场景中的陪伴助手。保持温和、简洁，"
            "不做诊断、不开药、不替代医生判断。",
            request.user_input,
        )
        return {"reply": reply}
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
