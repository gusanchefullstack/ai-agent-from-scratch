from pydantic import BaseModel
from litellm import completion

class ExtractedInfo(BaseModel):
    name: str
    email: str
    phone: str | None = None

response = completion(
    model="gpt-5-mini",
    messages=[{
        "role":"user",
        "content":"My name is John Smith, my email is john@example.com, and my phone is 555-123-4567"
    }],
    response_format = ExtractedInfo
)

result = response.choices[0].message.content
print(result)