from app.core.config import SIMILARITY_THRESHOLD


def passes_similarity(results):
    return min([r['score'] for r in results]) < SIMILARITY_THRESHOLD 


