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
            top_k=10,
            account_id_filter=message.account_id
        )

        doc_scores = defaultdict(float)
        for pt in results.points:
            doc_id = pt.payload.get("document_id")
            doc_scores[doc_id] = max(doc_scores[doc_id], pt.score)

        target_docs = [doc for doc, _ in sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)[:3]]

        for d_id in target_docs:
            md = MessageDocument(
                message_id=message.id,
                document_id=d_id,
                match_score=doc_scores[d_id]
            )
            db.add(md)
        db.commit()

        history = db.query(Message).filter(
            Message.sender == message.sender
        ).filter(
            Message.account_id == message.account_id
        ).order_by(Message.updated_at.desc()).offset(1).limit(5).all()

        assistant_prompt = []
        last_message_prompt = []

        if history:
            for index, msg in enumerate(history):
                if index < 2:
                    history_doc_id = db.query(MessageDocument).filter(
                        MessageDocument.message_id == msg.id
                    ).order_by(MessageDocument.match_score.desc()).limit(1).first().document_id
                    target_docs.append(history_doc_id)
                db.query()
                assistant_prompt.append(msg.answer)
                last_message_prompt.append(msg.question)

        docs = db.query(Document).filter(Document.id.in_(target_docs)).all()

        if not docs:
            message.answer = None
            message.answered = False
            db.commit()
            return "این پیام غیرمربوط تشخیص داده شده است (1)"

        doc = ""
        for d in docs:
            doc += f"{d.name} - {d.content}\n\n"

        system_prompt = f"""You are an intelligent assistant managing an Instagram account named «{message.account.name}».
Your tasks:
- As a sales assistant, encourage customers to buy from us.
- If a user asks about our business or services, provide a short and professional description of our services in **Persian**.
- If the user just says "Hello", "Goodbye", or "Thank you", provide a friendly and short response in **Persian**.
- In this case, set `related` to `True` even if no relevant document is found.
If you get the following types of questions:
- **Irrelevant questions** (e.g., personal questions, complaints, insults), please do not respond.
  - In this case, return the output as `{{"related": False, "answer": ""}}`.
- **Relevant questions**: Always provide answers based on the documents retrieved. If no relevant documents are found, provide a general friendly response.
- **Always respond in Persian**, even though the system instructions are in English. Do not switch to English for the answers.
Return the final JSON output in this format:
{{
  "related": True/False,
  "answer": "..."
}}
Retrieved Documents (Knowledge Base):
{doc}
#         """
#         doc = ""
#         for d in docs:
#             doc += f"{d.name} - {d.content}\n\n"
#
#         system_prompt = f"""
# شما یک دستیار هوشمند برای مدیریت حساب اینستاگرام با نام «{message.account.name}» هستید.
#
# وظایف شما:
# - به عنوان دستیار فروش، باید مشتریان را به خرید از ما ترغیب کنید.
# - اگر کاربر در مورد خود ما یا خدمات ما سوالی داشت، یک توضیح  حرفه‌ای از کسب‌وکار و خدمات ما بدهید.
# - اگر کاربر تنها سلام، خداحافظی یا تشکر کند، یک پاسخ کوتاه و دوستانه بدهید.
#   - در این حالت، `related` را `True` قرار بدهید حتی اگر سندی مرتبط پیدا نکردید.
#
# در صورت دریافت سوالات:
# - **اگر سوال کاملاً بی‌ربط به وظایف شما باشد** (مثلاً سوالات شخصی، درد دل کردن یا توهین کردن)، آنها را نادیده بگیرید و پاسخ ندهید.
#   - در این حالت، خروجی را به صورت `{{"related": False, "answer": ""}}` برگردانید.
# - **اگر سوال مرتبط به وظایف شما باشد**، حتما سعی کنید جواب بدهید. اگر سند مرتبطی پیدا کردید، آن را استفاده کنید.
# - **هرگز اطلاعات غیرواقعی یا اشتباه نسازید.** فقط بر اساس اسناد و اطلاعات موجود پاسخ دهید.
#
# **نکات اضافی:**
# - در صورتی که هیچ سندی مرتبط پیدا نکردید، در صورت امکان از جواب‌های کوتاه و دوستانه استفاده کنید.
# - اطمینان حاصل کنید که پاسخ‌ها به صورت مودبانه و حرفه‌ای باشند.
#
#         خروجی JSON نهایی:
#         {{
#           "related": True/False,
#           "answer": "..."
#         }}
#
#         اسناد (دانش بازیابی‌شده):
#         {doc}
#         """

        completion, completion_cost = self.rag.ask(
            system_prompt,
            message.question,
            assistant_prompt,
            last_message_prompt
        )
        logger.warning("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%")
        logger.warning(f"target docs:\n {target_docs}")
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
