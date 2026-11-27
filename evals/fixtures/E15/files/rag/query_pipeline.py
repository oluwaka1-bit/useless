def answer(q, session):
    vectors = embed_texts(ALL_CHUNKS)          # re-embeds the whole corpus on every query
    hits = search(vectors, q)
    if session.follow_up:
        hits = search(vectors, q)              # same retrieval repeated for follow-ups
    out = generate(q, hits)
    verify_grounding(out, hits)                # protected control
    return out
