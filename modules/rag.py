import logging
import os

import dotenv
from openai import OpenAI

from .text_preprocessing import text_preprocessor

dotenv.load_dotenv()
logger = logging.getLogger(__name__)


class Rag:

    def __init__(self):
        self.open_ai_client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_API_URL"),
        )
        self.aval_ai_client = OpenAI(
            api_key=os.getenv("AVAL_AI_API_KEY"),
            base_url=os.getenv("AVAL_AI_API_URL"),
        )
        self.embedding_model = os.getenv("EMBEDDING_MODEL")
        self.completion_model = os.getenv("COMPLETION_MODEL")

    def __get_llm_client__(self):
        try:
            self.aval_ai_client.models.list()
            return self.aval_ai_client
        except Exception as e:
            logger.error(e)
            self.open_ai_client.models.list()
        return self.open_ai_client

    def single_embed(self, text, account_id=None):
        client = self.__get_llm_client__()
        cost = 0.0
        try:
            clean_text = text_preprocessor.clean_text(text, account_id)
            logger.warning(f"clean texttttt ----> {clean_text}")
            response = client.embeddings.create(
                input=clean_text,
                model=self.embedding_model
            )
        except Exception as e:
            logger.error(e)
            return None, 0, text
        return (response.data[0].embedding, float(response.estimated_cost['irt']) + float(cost), clean_text)

    def multi_embed(self, texts):
        client = self.__get_llm_client__()
        try:
            response = client.embeddings.create(
                input=[text_preprocessor.clean_text(x) for x in texts],
                model=self.embedding_model
            )
        except Exception as e:
            logger.error(e)
            return None
        return [item.embedding for item in response.data]

    def ask(self, system_command, user_question, assistant, last, docs):
        client = self.__get_llm_client__()
        messages = [
            {
                "role": "system",
                "content": system_command,
            }
        ]
        for u, a in zip(reversed(last), reversed(assistant)):
            messages.append(
                {
                    "role": "user",
                    "content": u,
                }
            )
            if a:
                messages.append(
                    {
                        "role": "assistant",
                        "content": a,
                    }
                )
        messages.append(
            {
                "role": "user",
                "content": user_question,
            }
        )

        logger.warning(messages)
        try:
            completion = client.chat.completions.create(
                model=self.completion_model,
                messages=messages,
                tools=[
                    {
                        "type": "function",
                        "function": {
                            "name": "answer_question",
                            "parameters": {
                                "type": "object",
                                "properties": {
                                    "related": {"type": "boolean"},
                                    "answer": {"type": "string"},
                                },
                                "required": ["related", "answer"],
                            },
                        },
                    }
                ],
                tool_choice={"type": "function", "function": {"name": "answer_question"}}
            )
        except Exception as e:
            logger.error(e)
            return None

        return completion.choices[0].message.tool_calls[0].function.arguments, completion.estimated_cost['irt']
