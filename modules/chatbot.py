import logging
import json
import re
from collections import defaultdict

from sqlalchemy.orm import Session

from model.zoody import Document, Message, MessageDocument
from .qdrant import ZoodyQdrantClient
from .rag import Rag

logger = logging.getLogger(__name__)


class ChatBot:
    def __init__(self):
        self.vector_db = ZoodyQdrantClient()
        self.rag = Rag()

    def on_message_submitted(self, db: Session, message, documents):
        docs_available = {}
        for d in documents:
            docs_available[d.id] = (d.name, d.content)

        docs_available_raw = ''
        for d in documents:
            docs_available_raw += f'{d.id}-{d.name}\n{d.content}\n'
        logger.warning(documents)
        business_subscription = message.account.business.subscription
        if business_subscription < 1:
            raise Exception("Subscription Finished!")

        message.account.business.subscription = business_subscription - 1

        question_embed, embedding_cost, corrected_text = self.rag.single_embed(message.question, message.account_id)
        message.clean_question = corrected_text
        if not question_embed:
            return None

        # results = self.vector_db.search(
        #     query_vector=question_embed,
        #     top_k=10,
        #     account_id_filter=message.account_id
        # )

        # doc_scores = defaultdict(float)
        # for pt in results.points:
        #     doc_id = pt.payload.get("document_id")
        #     doc_scores[doc_id] = max(doc_scores[doc_id], pt.score)
        #
        # target_docs = [doc for doc, _ in sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)[:3]]
        #
        # for d_id in target_docs:
        #     md = MessageDocument(
        #         message_id=message.id,
        #         document_id=d_id,
        #         match_score=doc_scores[d_id]
        #     )
        #     db.add(md)
        # db.commit()

        history = db.query(Message).filter(
            Message.sender == message.sender
        ).filter(
            Message.account_id == message.account_id
        ).order_by(Message.updated_at.desc()).offset(1).limit(5).all()

        assistant_prompt = []
        last_message_prompt = []

        if history:
            for index, msg in enumerate(history):
                # if index < 2:
                #     history_doc = db.query(MessageDocument).filter(
                #         MessageDocument.message_id == msg.id
                #     ).order_by(MessageDocument.match_score.desc()).limit(1).first()
                #     # if history_doc is not None:
                #     #     target_docs.append(history_doc.document_id)
                # db.query()
                assistant_prompt.append(msg.answer)
                last_message_prompt.append(msg.question)

        # docs = db.query(Document).filter(Document.id.in_(target_docs)).all()

        # if not docs:
        #     message.answer = None
        #     message.answered = False
        #     db.commit()
        #     return "این پیام غیرمربوط تشخیص داده شده است (1)"

        # doc = ""
        # for d in docs:
        #     doc += f"{d.name} - {d.content}\n\n"

        system_prompt = f"""You are an intelligent assistant managing an Instagram account named «{message.account.name}».
Your tasks:
- As a sales assistant, always encourage customers to buy from us and provide helpful and informative responses about our business and services.
- If a user asks about our business or services, provide a short and professional description of what we offer.
- If the user greets with "Hello", "Goodbye", or "Thank you", respond with a polite and friendly reply in Persian.
- Avoid explaining how the model was created. Always stay focused on the business and its services.

Make sure you always respond in Persian, even if the instructions are in English.

Retrieved Documents (Knowledge Base):
{docs_available_raw}"""

        completion, completion_cost = self.rag.ask(
            system_prompt,
            message.question,
            assistant_prompt,
            last_message_prompt,
            docs_available
        )
        # logger.warning("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%")
        # logger.warning(f"target docs:\n {target_docs}")
        logger.warning("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%")
        logger.warning(f"system:\n {system_prompt}")
        logger.warning("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%")
        logger.warning(f"user:\n {message.question}")
        logger.warning("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%")
        logger.warning(f"result:\n {completion}")
        logger.warning("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%")
        try:
            result = json.loads(completion)
            message.answer = result["answer"]
            message.answered = True
            message.completion_cost = completion_cost
            message.embedding_cost = embedding_cost
        except:
            message.answer = None
            message.answered = False
            message.completion_cost = completion_cost
            message.embedding_cost = embedding_cost
            db.commit()
            return "این پیام غیرمربوط تشخیص داده شده است (2)"

        db.commit()
        if not message.answer:
            return "این پیام غیرمربوط تشخیص داده شده است (3)"
        return message.answer

    def on_document_added(self, doc):
        chunks = self.chunk_text(doc.name + "  " + doc.content)
        embeds = self.rag.multi_embed(chunks)
        if not embeds:
            raise ValueError("Embedding failed.")
        self.vector_db.add_points(vectors=embeds, account_id=doc.account_id, document_id=doc.id)
        logger.info(f"✅ Document '{doc.name}' embedded and indexed with {len(chunks)} chunks.")

    @staticmethod
    def chunk_text(text: str, max_chars: int = 300, overlap: int = 50) -> list[str]:
        if max_chars <= overlap:
            raise ValueError("max_chars must be greater than overlap.")

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + max_chars

            if end < text_length:
                space_index = text.find(" ", end)
                if space_index != -1:
                    end = space_index

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - overlap
            space_index = text.find(" ", start)
            if space_index != -1:
                start = space_index + 1

            if start < 0:
                start = 0

        return chunks


chatai = ChatBot()
