def answer(q):
    docs = retrieve(q, k=40)
    docs = rerank_biencoder(q, docs)[:15]     # reranker A
    docs = rerank_crossencoder(q, docs)[:5]   # reranker B
    out = generate(q, docs)
    verify_grounding(out, docs)               # protected: blocks ungrounded answers
    return out
