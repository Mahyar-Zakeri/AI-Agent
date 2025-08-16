import logging
from collections import Counter

from sqlalchemy.orm import Session

from model.zoody import Document
from .qdrant import ZoodyQdrantClient
from .rag import Rag

logger = logging.getLogger(__name__)


class ChatBot:
    def __init__(self):
        self.vector_db = ZoodyQdrantClient()
        self.rag = Rag()

    def on_message_submitted(self, db: Session, message):
        business_subscription = message.account.business.subscription
        if business_subscription < 1:
            raise Exception("Subscription Finished!")

        message.account.business.subscription = business_subscription - 1

        question_embed, embedding_cost = self.rag.single_embed(message.question)
        if not question_embed:
            return None


        results = self.vector_db.search(
            query_vector=question_embed,
            top_k=3,
            account_id_filter=message.account_id
        )

        related_docs = [pt.payload.get("document_id") for pt in results.points]
        target_doc = Counter(related_docs).most_common(1)[0][0]
        doc = db.query(Document).filter(Document.id == target_doc).first()

        if not related_docs:
            message.answer = None
            message.answered = False
            db.commit()
            return None

        system_prompt = """
            شما یک دستیار هوشمند هستید. از اسناد زیر برای پاسخ کوتاه و مغید به سوالات استفاده کنید. اگر اطلاعات کافی نیست، پاسخ ندهید.
            اسناد:
            %s
            خروجی JSON:
            {
              "related": True/False,
              "answer": ""
            }
            """ % (doc.content)

        result, completion_cost = self.rag.ask(system_prompt, message.question)
        try:
            result = eval(result)
            message.answer = result["answer"]
            message.related_documents_id = target_doc
            message.answered = True
            message.completion_cost = completion_cost
            message.embedding_cost = embedding_cost
        except:
            message.answer = None
            message.related_documents_id = target_doc
            message.answered = False
            message.completion_cost = completion_cost
            message.embedding_cost = embedding_cost

        db.commit()

        return message.answer

    def on_document_added(self, doc):
        chunks = self.chunk_text(doc.content)
        embeds = self.rag.multi_embed(chunks)
        if not embeds:
            raise ValueError("Embedding failed.")
        self.vector_db.add_points(vectors=embeds, account_id=doc.account_id, document_id=doc.id)
        logger.info(f"✅ Document '{doc.name}' embedded and indexed with {len(chunks)} chunks.")

    @staticmethod
    def chunk_text(text: str, max_chars: int = 300, overlap: int = 50) -> list:
        if max_chars <= overlap:
            raise ValueError("max_chars must be greater than overlap.")

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = min(start + max_chars, text_length)
            chunk = text[start:end]
            chunks.append(chunk)
            start += max_chars - overlap

        return chunks


chatai = ChatBot()
