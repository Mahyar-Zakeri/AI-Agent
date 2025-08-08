from sqlalchemy.orm import Session

from model.zoody import Message, Document
from qdrant import ZoodyQdrantClient
from rag import Rag


class ChatBot:
    def __init__(self):
        self.vector_db = ZoodyQdrantClient()
        self.rag = Rag()

    def on_message_submitted(self, db: Session, message_id: int):
        message = db.query(Message).filter(Message.id == message_id).first()
        if not message:
            raise ValueError("Message not found.")
        question_embed = self.rag.single_embed(message.question)
        if not question_embed:
            raise ValueError("Embedding failed.")
        results = self.vector_db.search(
            query_vector=question_embed,
            top_k=3,
            account_id_filter=message.account_id
        )

        related_docs = []
        for result in results:
            doc_id = result.payload.get("document_id")  # we'll include this when adding points
            if doc_id:
                doc = db.query(Document).filter(Document.id == doc_id).first()
                if doc:
                    related_docs.append(doc)

        if not related_docs:
            default_answer = "سندی مرتبط با سوال شما یافت نشد. لطفا سوال خود را دقیق‌تر بیان کنید."
            message.answer = default_answer
            message.answered = False
            db.commit()
            return default_answer

        context_text = "\n---\n".join([doc.content for doc in related_docs])
        system_prompt = f"""شما یک دستیار هوشمند هستید. با استفاده از اسناد زیر به سوال پاسخ دهید. اگر اطلاعات کافی نیست، حدس نزنید.

اسناد:
{context_text}
"""
        answer = self.rag.ask(system_prompt, message.question)
        message.answer = answer
        message.related_documents_id = related_docs[0].id
        message.answered = True
        db.commit()

        return answer

    def on_document_added(self, db: Session, document_id: int):
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise ValueError("Document not found.")

        chunks = self.chunk_text(doc.content)
        embeds = self.rag.multi_embed(chunks)
        if not embeds:
            raise ValueError("Embedding failed.")

        self.vector_db.add_points(vectors=embeds, account_ids=[doc.account_id] * len(chunks))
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


chatbot = ChatBot()
