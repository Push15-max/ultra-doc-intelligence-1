def compute_confidence(results, answer, context):
    sim = 1 / (1 + sum([r['score'] for r in results]) / len(results))

    coverage = sum([1 for w in answer.split() if w in context]) / max(len(answer.split()),1)

    return round(0.6 * sim + 0.4 * coverage, 2)

