import os
import dotenv
import logging

from qdrant_client import QdrantClient
from qdrant_client.http.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    SearchParams
)
from typing import List, Optional
import uuid

dotenv.load_dotenv()

logger = logging.getLogger(__name__)


class ZoodyQdrantClient:
    def __init__(
            self,
            host: str = os.getenv("QDRANT_HOST", "zoody_qdrant"),
            port: int = os.getenv("QDRANT_PORT", 6333),
            collection_name: str = os.getenv("QDRANT_COLLECTION_NAME", "zoody"),
            vector_size: int = os.getenv("QDRANT_VECTOR_SIZE", 1536),
    ):
        self.client = QdrantClient(host=host, port=port)
        self.collection_name = collection_name
        self.vector_size = vector_size
        self.search_params = SearchParams(
            hnsw_ef=256,
            exact=False
        )

    def create_collection_if_needed(self):
        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE
                ),
                on_disk_payload=True
            )
            logger.info(f"✅ Created collection '{self.collection_name}'")
        else:
            logger.info(f"⚠️ Collection '{self.collection_name}' already exists.")

    def add_points(self, vectors: List[List[float]], account_id: int, document_id: int):
        points = [
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={"account_id": account_id, "document_id": document_id}
            )
            for i, vector in enumerate(vectors)
        ]
        self.client.upsert(collection_name=self.collection_name, points=points)
        logger.info(f"✅ Inserted {len(points)} points into '{self.collection_name}'")

    def search(self, query_vector: List[float], top_k: int = 5, account_id_filter: Optional[int] = None):
        filter_obj = None
        if account_id_filter is not None:
            filter_obj = Filter(
                must=[
                    FieldCondition(
                        key="account_id",
                        match=MatchValue(value=account_id_filter)
                    )
                ]
            )

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
            query_filter=filter_obj,
            search_params=self.search_params
        )
        return results

    def list_all_points(self, limit: int = 10):
        scroll = self.client.scroll(collection_name=self.collection_name, limit=limit)
        return scroll[0]

    def delete_point(self, point_id: str):
        self.client.delete(collection_name=self.collection_name, points_selector={"points": [point_id]})
        logger.info(f"🗑️ Deleted point '{point_id}'")
