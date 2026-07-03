from pydantic import BaseModel, EmailStr

class RegisterModel(BaseModel):
    fname: str
    lname: str
    email: EmailStr
    password: str

class LoginModel(BaseModel):
    email: EmailStr
    password: str

class AnalyzeModel(BaseModel):
    data: list[dict]
    target: str
    api_key: str = ""

class ChatModel(BaseModel):
    prompt: str
    context_data: list[dict]
    api_key: str = ""

class RecommendChartsModel(BaseModel):
    headers: list
    data_sample: dict
    api_key: str = ""
