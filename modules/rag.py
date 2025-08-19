import logging
import os

import dotenv
from openai import OpenAI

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

    def single_embed(self, text):
        client = self.__get_llm_client__()
        try:
            response = client.embeddings.create(
                input=text,
                model=self.embedding_model
            )
        except Exception as e:
            logger.error(e)
            return None
        return response.data[0].embedding, response.estimated_cost['irt']

    def multi_embed(self, texts):
        client = self.__get_llm_client__()
        try:
            response = client.embeddings.create(
                input=texts,
                model=self.embedding_model
            )
        except Exception as e:
            logger.error(e)
            return None
        return [item.embedding for item in response.data]

    def ask(self, system_command, user_question, assistant, last):
        client = self.__get_llm_client__()
        if assistant and last:
            messages = [
                    {
                        "role": "system",
                        "content": system_command,
                    },
                    {
                        "role": "user",
                        "content": last,
                    },
                    {
                        "role": "assistant",
                        "content": assistant,
                    },
                    {
                        "role": "user",
                        "content": user_question,
                    }
                ]
        else:
            messages = [
                    {
                        "role": "system",
                        "content": system_command,
                    },
                    {
                        "role": "user",
                        "content": user_question,
                    }
                ]

        logger.warning(messages)
        try:
            completion = client.chat.completions.create(
                model=self.completion_model,
                messages=messages,
            )
        except Exception as e:
            logger.error(e)
            return None

        return completion.choices[0].message.content, completion.estimated_cost['irt']
