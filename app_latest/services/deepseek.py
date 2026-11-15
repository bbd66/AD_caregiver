import json
import logging
import re
from typing import Any, Dict, List, Optional

import httpx

from core.config import settings


class DeepSeekConfigurationError(RuntimeError):
    pass

class DeepseekService:
    def __init__(self):
        self.api_url = settings.DEEPSEEK_API_URL
        self.model = settings.DEEPSEEK_MODEL
        self.timeout = settings.DEEPSEEK_TIMEOUT_SECONDS

    def _headers(self) -> Dict[str, str]:
        api_key = settings.DEEPSEEK_API_KEY.strip()
        if not api_key or api_key == "your_deepseek_token_here":
            raise DeepSeekConfigurationError(
                "未配置 DeepSeek Token。请复制 app_latest/.env.example 为 "
                "app_latest/.env，并填写 DEEPSEEK_API_KEY。"
            )
        return {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

    async def complete(
        self,
        messages: List[Dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int = 1200,
        response_format: Optional[Dict[str, str]] = None,
    ) -> str:
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if response_format:
            payload["response_format"] = response_format

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                self.api_url,
                headers=self._headers(),
                json=payload,
            )
            response.raise_for_status()
            result = response.json()
        try:
            return result["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("DeepSeek 返回了无法识别的响应格式") from exc

    async def complete_json(
        self,
        messages: List[Dict[str, str]],
        *,
        max_tokens: int = 1600,
    ) -> Dict[str, Any]:
        content = await self.complete(
            messages,
            temperature=0.1,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
        # Be tolerant when a model/provider wraps JSON in a Markdown fence.
        fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", content, re.S)
        if fenced:
            content = fenced.group(1)
        try:
            value = json.loads(content)
        except json.JSONDecodeError as exc:
            raise RuntimeError("DeepSeek 未返回有效 JSON，请重试") from exc
        if not isinstance(value, dict):
            raise RuntimeError("DeepSeek JSON 响应必须是对象")
        return value
    
    async def get_response(self,description: str, user_input: str) -> str:
        """
        调用DeepSeek API获取回复
        """
        try:
            logging.info("===== deepseek get_response 方法开始 =====")
            logging.info(f"输入参数: user_input={user_input}")
            logging.info(f"输入参考: description={description}")
            
            return await self.complete(
                [
                    {"role": "system", "content": description},
                    {"role": "user", "content": user_input},
                ],
                temperature=0.7,
                max_tokens=800,
            )
                    
        except httpx.RequestError as e:
            logging.error(f"请求错误: {str(e)}")
            raise Exception(f"请求错误: {str(e)}")
        except httpx.HTTPStatusError as e:
            logging.error(f"API返回错误码 {e.response.status_code}: {e.response.text}")
            raise Exception(f"API返回错误码 {e.response.status_code}: {e.response.text}")
        except Exception as e:
            logging.error(f"发生未知错误: {str(e)}")
            raise Exception(f"发生未知错误: {str(e)}")

# 创建服务实例
deepseek_service = DeepseekService()
