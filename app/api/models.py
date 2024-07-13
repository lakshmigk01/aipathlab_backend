from enum import Enum
from typing import List
from json import JSONEncoder


#
# class ModelsEnum(str, Enum):
#     gpt_4o = "gpt-4o"
#     gpt_4_turbo = "gpt-4-turbo"
#     claude_3_sonnet = "anthropic.claude-3-sonnet-20240229-v1:0"
#     claude_3_haiku = "anthropic.claude-3-haiku-20240307-v1:0"
#     llama3_8b_instruct = "meta.llama3-8b-instruct-v1:0"
#     llama3_70b_instruct = "meta.llama3-70b-instruct-v1:0"
#     mistral_large = "mistral.mistral-large-2402-v1:0"


class LLMModelsEnum(str, Enum):
    GPT_4O = "gpt-4o"
    GPT_4_TURBO = "gpt-4-turbo"
    CLAUDE_3_SONNET = "anthropic.claude-3-sonnet-20240229-v1:0"
    CLAUDE_3_HAIKU = "anthropic.claude-3-haiku-20240307-v1:0"
    LLAMA3_8B_INSTRUCT = "meta.llama3-8b-instruct-v1:0"
    LLAMA3_70B_INSTRUCT = "meta.llama3-70b-instruct-v1:0"
    MISTRAL_LARGE = "mistral.mistral-large-2402-v1:0"


OPENAI_MODELS = [LLMModelsEnum.GPT_4O, LLMModelsEnum.GPT_4_TURBO]
BEDROCK_MODELS = [LLMModelsEnum.CLAUDE_3_SONNET, LLMModelsEnum.CLAUDE_3_HAIKU, LLMModelsEnum.LLAMA3_8B_INSTRUCT,
                  LLMModelsEnum.LLAMA3_70B_INSTRUCT, LLMModelsEnum.MISTRAL_LARGE]


class Model:
    model: str
    llm_model_id: str
    default_token_length: int
    max_token_length: int
    source: str

    def __init__(self, llm_model_id, max_token_length=None):
        self.model_id = llm_model_id.upper()
        self.llm_model_id = getattr(LLMModelsEnum, llm_model_id.upper())
        if max_token_length and max_token_length > 0:
            self.default_token_length = max_token_length / 2
        self.max_token_length = max_token_length


class ModelEncoder(JSONEncoder):
    def default(self, o):
        return o.__dict__


models = [
    Model(llm_model_id='gpt_4o', max_token_length=4000),
    Model(llm_model_id='gpt_4_turbo', max_token_length=4000),
    Model(llm_model_id='claude_3_sonnet', max_token_length=4000),
    Model(llm_model_id='claude_3_haiku', max_token_length=4000),
    Model(llm_model_id='llama3_8b_instruct', max_token_length=4000),
    Model(llm_model_id='llama3_70b_instruct', max_token_length=4000),
    Model(llm_model_id='mistral_large', max_token_length=4000)
]
