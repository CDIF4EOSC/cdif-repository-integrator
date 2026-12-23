#!/usr/bin/env python3
"""
CLI tool to answer questions over a Semantic Croissant Vault document using
its linked Croissant RAG chunks (cr:FileObject + cr:RecordSet) and Ollama.

Examples:
  python3 cli/live_knowledge.py \
    --vault https://ai.now.museum/vault/doc/8oi78yFt25UdrINGT39jWw \
    --query "Make summary"

  python3 cli/live_knowledge.py \
    -v https://ai.now.museum/vault/doc/8oi78yFt25UdrINGT39jWw \
    -q "What did Brad Smith warn about?" \
    -m gemma4:31b --verbose
"""

import argparse
import json
import math
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
import requests
from requests.adapters import HTTPAdapter


def make_http_session(pool_size: int = 16) -> requests.Session:
    s = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    return s


def clean_sentence_snippet(text: str, query: str = "", max_chars: int = 280) -> str:
    """Return complete sentence(s) up to max_chars, centered on the best query-matching sentence if available."""
    # Strip inline HTML tags (e.g. <button ...>...</button>) and collapse whitespace
    s = re.sub(r"<[^>]+>", " ", text)
    s = re.sub(r"\s+", " ", s).strip()
    if not s:
        return ""
    # Split into sentences and drop leading partial fragment if chunk started mid-word/mid-sentence
    sents = [seg.strip() for seg in re.split(r"(?<=[.!?])\s+", s) if seg.strip()]
    if len(sents) > 1 and sents[0] and sents[0][0].islower():
        sents = sents[1:]
    if not sents:
        return s[:max_chars]

    # Pick the sentence with the most query term matches (if query provided)
    best_idx = 0
    if query:
        q_terms = {w for w in re.findall(r"[a-z0-9]{2,}", query.lower()) if w not in _STOPWORDS}
        if q_terms:
            best_hits = 0
            for i, sent in enumerate(sents):
                low = sent.lower()
                hits = sum(1 for t in q_terms if t in low)
                if hits > best_hits:
                    best_hits = hits
                    best_idx = i

    # Build complete-sentence window starting at best_idx up to max_chars
    chosen = [sents[best_idx]]
    total = len(chosen[0])
    for nxt in sents[best_idx + 1:]:
        if total + 1 + len(nxt) <= max_chars:
            chosen.append(nxt)
            total += 1 + len(nxt)
        else:
            break
    out = " ".join(chosen)
    if len(out) <= max_chars:
        return out
    return out[:max_chars].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def normalize_croissant_url(vault_url: str) -> str:
    """Convert /vault/doc/<id>, /vault/<id>.md, or /vault/<id>.jsonld into <origin>/vault/<id>.jsonld."""
    parsed = urlparse(vault_url.strip())
    origin = f"{parsed.scheme}://{parsed.netloc}"
    path = parsed.path.rstrip("/")
    doc_id = path.split("/")[-1]
    for ext in (".jsonld", ".md"):
        if doc_id.endswith(ext):
            doc_id = doc_id[:-len(ext)]
    return f"{origin}/vault/{doc_id}.jsonld"


def cosine_sim(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1e-9
    nb = math.sqrt(sum(y * y for y in b)) or 1e-9
    return dot / (na * nb)


_STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "what", "when", "where", "who", "why", "how", "about", "into", "your",
    "have", "has", "had", "not", "but", "they", "their", "them", "you", "its",
}


def bm25_scores(query: str, docs: list, k1: float = 1.5, b: float = 0.75) -> list:
    """Lightweight pure-Python BM25 normalized to [0, 1]."""
    tok = lambda s: [w for w in re.findall(r"[a-z0-9]{2,}", s.lower()) if w not in _STOPWORDS]
    q_terms = tok(query)
    if not q_terms or not docs:
        return [0.0] * len(docs)
    doc_toks = [tok(d) for d in docs]
    n = len(docs)
    avgdl = (sum(len(dt) for dt in doc_toks) / n) or 1.0
    df = {}
    for dt in doc_toks:
        for t in set(dt):
            df[t] = df.get(t, 0) + 1
    raw = []
    for dt in doc_toks:
        dl = len(dt)
        tf = {}
        for t in dt:
            tf[t] = tf.get(t, 0) + 1
        score = 0.0
        for qt in q_terms:
            f = tf.get(qt, 0)
            if f:
                idf = math.log(1.0 + (n - df.get(qt, 0) + 0.5) / (df.get(qt, 0) + 0.5))
                score += idf * (f * (k1 + 1.0)) / (f + k1 * (1.0 - b + b * dl / avgdl))
        raw.append(score)
    mx = max(raw) if raw else 0.0
    return [s / mx for s in raw] if mx > 0 else raw


def load_doc_chunks(origin: str, doc_id: str, ollama_url: str, default_embed_model: str = "nomic-embed-text", batch_filter=None, verbose: bool = False, session=None):
    """Load chunks + embeddings for one doc_id from Croissant 'contents'/RecordSet, falling back to raw .md + on-the-fly embed."""
    http = session or make_http_session()
    croissant_url = f"{origin}/vault/{doc_id}.jsonld"
    r = http.get(croissant_url, timeout=15)
    if r.status_code != 200:
        return [], default_embed_model, None
    croissant = r.json()
    chunks = []
    embed_model = default_embed_model
    contents = croissant.get("contents")
    if isinstance(contents, dict) and contents.get("batches"):
        batches = contents["batches"]
        if batch_filter is not None:
            batches = [b for b in batches if b.get("batch_id") == batch_filter]

        def _fetch_batch(b):
            out = []
            r_b = http.get(b["contentUrl"], timeout=30)
            if r_b.status_code == 200:
                for line in r_b.text.splitlines():
                    if line.strip():
                        rec = json.loads(line)
                        rec["_batch_url"] = b["contentUrl"]
                        rec["doc_id"] = rec.get("doc_id") or doc_id
                        out.append(rec)
            return out

        if len(batches) > 1:
            with ThreadPoolExecutor(max_workers=min(8, len(batches))) as ex:
                for batch_recs in ex.map(_fetch_batch, batches):
                    chunks.extend(batch_recs)
        else:
            for b in batches:
                chunks.extend(_fetch_batch(b))
        embed_model = contents.get("embedding_model") or (chunks[0].get("embedding_model", default_embed_model) if chunks else default_embed_model)
        return chunks, embed_model, croissant

    # Fallback 1: rag_chunks RecordSet
    rs_list = croissant.get("recordSet") or []
    if isinstance(rs_list, dict):
        rs_list = [rs_list]
    rag_rs = next((rs for rs in rs_list if rs.get("name") == "rag_chunks"), None)
    if rag_rs:
        file_id = rag_rs["field"][0]["source"]["fileObject"]["@id"]
        dist_list = croissant.get("distribution") or []
        if isinstance(dist_list, dict):
            dist_list = [dist_list]
        file_obj = next((d for d in dist_list if d.get("@id") == file_id), None)
        if file_obj and file_obj.get("contentUrl"):
            r_ch = http.get(file_obj["contentUrl"], timeout=30)
            if r_ch.status_code == 200:
                for line in r_ch.text.splitlines():
                    if line.strip():
                        rec = json.loads(line)
                        rec["_batch_url"] = file_obj["contentUrl"]
                        rec["doc_id"] = rec.get("doc_id") or doc_id
                        chunks.append(rec)
                if chunks:
                    embed_model = chunks[0].get("embedding_model", default_embed_model)
                    return chunks, embed_model, croissant

    # Fallback 2: raw markdown + on-the-fly sentence-aligned chunking & embedding (for older collection items not yet indexed)
    r_raw = http.get(f"{origin}/vault/doc/raw/{doc_id}", timeout=15)
    if r_raw.status_code == 200 and r_raw.text.strip():
        md_text = r_raw.text
        spans, pos, n = [], 0, len(md_text)
        while pos < n and len(spans) < 12:
            end_pos = min(pos + 1500, n)
            if end_pos < n:
                win_start = max(pos + 200, end_pos - 350)
                m_end = list(re.finditer(r'(?:[.!?]["\')\]]*(?:\s|$)|\n+)', md_text[win_start:end_pos]))
                if m_end:
                    end_pos = win_start + m_end[-1].end()
            piece = md_text[pos:end_pos].strip()
            if piece:
                spans.append((pos, end_pos, piece))
            if end_pos >= n:
                break
            next_pos = max(pos + 1, end_pos - 200)
            m_start = re.search(r'(?:[.!?]["\')\]]*\s+|\n+)', md_text[next_pos:end_pos])
            if m_start and next_pos + m_start.end() < end_pos:
                next_pos = next_pos + m_start.end()
            pos = next_pos
        if spans:
            emb_in = [f"search_document: {p}" for _, _, p in spans] if "nomic-embed" in embed_model else [p for _, _, p in spans]
            r_e = requests.post(f"{ollama_url}/api/embed", json={"model": embed_model, "input": emb_in}, timeout=30)
            if r_e.status_code == 200:
                vecs = r_e.json().get("embeddings", [])
                for idx, ((s_c, e_c, p), vec) in enumerate(zip(spans, vecs)):
                    chunks.append({
                        "doc_id": doc_id,
                        "batch_id": 0,
                        "chunk_idx": idx,
                        "start_char": s_c,
                        "end_char": e_c,
                        "text": p,
                        "embedding_model": embed_model,
                        "embedding": vec,
                        "_batch_url": f"{origin}/vault/doc/{doc_id}",
                    })
    return chunks, embed_model, croissant


def main():
    parser = argparse.ArgumentParser(description="Answer a question using Croissant-linked RAG chunks and Ollama.")
    parser.add_argument("-q", "--query", required=True, help="Question to answer")
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("-v", "--vault", help="Vault URL (e.g. https://ai.now.museum/vault/doc/8oi78yFt25UdrINGT39jWw)")
    src_group.add_argument("-c", "--collection", help="Collection URL (e.g. https://ai.now.museum/collections/<id>)")
    parser.add_argument("-m", "--model", default=os.environ.get("OLLAMA_DEFAULT_MODEL", "gemma4:e2b"), help="Ollama chat model (default: gemma4:e2b)")
    parser.add_argument("--ollama", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11444"), help="Ollama base URL")
    parser.add_argument("-k", "--top-k", type=int, default=6, help="Number of top chunks to retrieve (default: 6)")
    parser.add_argument("-b", "--batch", type=int, default=None, help="Optional batch_id (1, 2, 3...) from Croissant 'contents' to query directly")
    parser.add_argument("-i", "--index", action="store_true", help="Pair Q&A as a vector unit in Qdrant/MinIO (qa/ prefix) and incorporate into Croissant JSON-LD")
    parser.add_argument("-s", "--show-source", action="store_true", help="Print source passage snippets and links used to answer")
    parser.add_argument("--qa-threshold", type=float, default=0.85, help="Cosine similarity threshold for instant QA cache hit (default: 0.85; set 1.1 to disable)")
    parser.add_argument("--think", action="store_true", help="Enable model thinking mode (slower)")
    parser.add_argument("--verbose", action="store_true", help="Print step-by-step timings")
    args = parser.parse_args()

    ollama_url = args.ollama.rstrip("/")
    t_start = time.time()

    # Fast-path for palefire-* GNN models hosted on palefire-api
    if args.model.startswith("palefire-"):
        pf_url = os.environ.get("PALEFIRE_API_URL", "http://10.147.18.24:8008").rstrip("/")
        opts = {"top_k": args.top_k, "ollama_url": ollama_url}
        if args.collection:
            opts["collection"] = args.collection
        elif args.vault:
            opts["vault"] = args.vault
        r_pf = requests.post(
            f"{pf_url}/api/chat",
            json={
                "model": args.model,
                "messages": [{"role": "user", "content": args.query}],
                "stream": False,
                "options": opts,
            },
            timeout=(10, 600),
        )
        r_pf.raise_for_status()
        pf_data = r_pf.json()
        if args.verbose:
            tm = pf_data.get("timings_ms") or {}
            print(
                f"[Palefire-GNN] model={args.model} "
                f"(load={tm.get('load_ms', 0)}ms, rank={tm.get('rank_ms', 0)}ms, "
                f"llm={tm.get('llm_ms', 0)}ms, total={time.time() - t_start:.2f}s)",
                file=sys.stderr,
            )
        print(pf_data.get("message", {}).get("content", ""))
        if args.show_source and pf_data.get("gnn_results"):
            print("\nReferences")
            for s in pf_data["gnn_results"]:
                if args.verbose:
                    print(f"[Doc {s.get('doc_id')} | Batch {s.get('batch_id')} | Chunk {s.get('chunk_idx')} | score={s.get('score')} (gnn={s.get('gnn_score')}, bm25={s.get('bm25_score')})] {s.get('contentUrl')}")
                else:
                    print(s.get("contentUrl", ""))
                print(f"  \"{s.get('snippet', '')}\"")
        return

    if args.collection:
        parsed_c = urlparse(args.collection.strip())
        origin = f"{parsed_c.scheme}://{parsed_c.netloc}"
        col_id = parsed_c.path.rstrip("/").split("/")[-1]
        t0 = time.time()
        r_col = requests.get(f"{origin}/api/collections/{col_id}", timeout=15)
        r_col.raise_for_status()
        col_data = r_col.json()
        doc_ids = col_data.get("items") or []
        if args.verbose:
            print(f"[1] Collection '{col_data.get('name', col_id)}': {len(doc_ids)} items ({time.time() - t0:.2f}s)", file=sys.stderr)
        t1 = time.time()
        chunks = []
        embed_model = "nomic-embed-text"
        http_session = make_http_session(pool_size=24)
        with ThreadPoolExecutor(max_workers=min(8, max(1, len(doc_ids)))) as ex:
            results = list(ex.map(
                lambda did: load_doc_chunks(origin, did, ollama_url, embed_model, batch_filter=args.batch, verbose=args.verbose, session=http_session),
                doc_ids,
            ))
        for d_chunks, d_emb, _ in results:
            if d_chunks:
                chunks.extend(d_chunks)
                embed_model = d_emb
        if not chunks:
            print(f"Error: No chunks found across {len(doc_ids)} items in collection {col_id}", file=sys.stderr)
            sys.exit(1)
        croissant_url = f"{origin}/vault/{doc_ids[0]}.jsonld"
        if args.verbose:
            print(f"[2] Loaded {len(chunks)} chunks across {len(doc_ids)} collection docs ({time.time() - t1:.2f}s)", file=sys.stderr)
    else:
        croissant_url = normalize_croissant_url(args.vault)
        parsed_v = urlparse(croissant_url)
        origin = f"{parsed_v.scheme}://{parsed_v.netloc}"
        single_doc_id = parsed_v.path.rstrip("/").split("/")[-1].replace(".jsonld", "")

        # 1. Fetch Croissant JSON-LD
        t0 = time.time()
        r = requests.get(croissant_url, timeout=15)
        r.raise_for_status()
        croissant = r.json()
        if args.verbose:
            print(f"[1] Croissant JSON-LD: {croissant_url} ({time.time() - t0:.2f}s)", file=sys.stderr)

        # 1b. Fast-path: check external qa/<doc_id>.jsonl linked in Croissant 'contents.qa' (bypass when -i/--index is passed)
        contents = croissant.get("contents")
        qa_info = contents.get("qa") if isinstance(contents, dict) else None
        if not args.index and isinstance(qa_info, dict) and qa_info.get("contentUrl") and args.qa_threshold <= 1.0:
            try:
                t_qa = time.time()
                r_qa = requests.get(qa_info["contentUrl"], timeout=10)
                if r_qa.status_code == 200:
                    qa_recs = [json.loads(ln) for ln in r_qa.text.splitlines() if ln.strip()]
                    if qa_recs:
                        qa_emb_model = qa_info.get("embedding_model") or qa_recs[0].get("embedding_model", "nomic-embed-text")
                        r_qe = requests.post(f"{ollama_url}/api/embed", json={"model": qa_emb_model, "input": [args.query]}, timeout=15)
                        if r_qe.status_code == 200 and r_qe.json().get("embeddings"):
                            qv = r_qe.json()["embeddings"][0]
                            best_score, best_rec = -1.0, None
                            for rec in reversed(qa_recs):
                                vec = rec.get("q_embedding") or rec.get("embedding")
                                if vec:
                                    sc = cosine_sim(qv, vec)
                                    if sc > best_score:
                                        best_score, best_rec = sc, rec
                            if best_rec and best_score >= args.qa_threshold:
                                # Check if the document was updated after this QA cache entry was created
                                qa_created = (best_rec.get("created_at") or "").strip()
                                doc_updated = (croissant.get("dateModified") or croissant.get("dateCreated") or "").strip()
                                is_stale = bool(qa_created and doc_updated and doc_updated > qa_created)
                                if is_stale:
                                    if args.verbose:
                                        print(f"[QA STALE] Document updated ({doc_updated}) after QA cache ({qa_created}); recomputing...", file=sys.stderr)
                                else:
                                    if args.verbose:
                                        print(f"[QA HIT] Matched '{best_rec['question']}' (score={best_score:.3f}, model={best_rec.get('model')}) from {qa_info['contentUrl']} in {time.time() - t_qa:.2f}s (total {time.time() - t_start:.2f}s)", file=sys.stderr)
                                    print(best_rec["answer"])
                                    if args.show_source:
                                        srcs = best_rec.get("sources") or []
                                        if srcs:
                                            print("\nReferences")
                                            for s in srcs:
                                                if args.verbose:
                                                    print(f"[Doc {s.get('doc_id', single_doc_id)} | Batch {s.get('batch_id')} | Chunk {s.get('chunk_idx')} | chars {s.get('start_char')}..{s.get('end_char')} | score={s.get('score')}] {s.get('contentUrl', '')}")
                                                else:
                                                    print(s.get('contentUrl', ''))
                                                print(f"  \"{s.get('snippet', '')}\"")
                                        else:
                                            print(f"\nReferences\n[QA Cache] {qa_info['contentUrl']} (re-index with -i to attach passage snippets)")
                                    return
            except Exception as _qe:
                if args.verbose:
                    print(f"[QA] Lookup skipped: {_qe}", file=sys.stderr)

        # 2. Load chunks for single vault doc
        t1 = time.time()
        chunks, embed_model, _ = load_doc_chunks(origin, single_doc_id, ollama_url, batch_filter=args.batch, verbose=args.verbose)
        if not chunks:
            print(f"Error: No chunks found for {croissant_url}", file=sys.stderr)
            sys.exit(1)
        if args.verbose:
            print(f"[2] Loaded {len(chunks)} chunks via Croissant ({time.time() - t1:.2f}s)", file=sys.stderr)

    # 4. Embed query (with nomic search_query prefix) & rank top-K chunks via hybrid dense + BM25
    t2 = time.time()
    q_input = f"search_query: {args.query}" if "nomic-embed" in embed_model else args.query
    r_emb = requests.post(
        f"{ollama_url}/api/embed",
        json={"model": embed_model, "input": [q_input]},
        timeout=30,
    )
    r_emb.raise_for_status()
    q_vec = r_emb.json()["embeddings"][0]
    kw_scores = bm25_scores(args.query, [c["text"] for c in chunks])
    scored = sorted(
        (
            (0.70 * cosine_sim(q_vec, c["embedding"]) + 0.30 * kw, cosine_sim(q_vec, c["embedding"]), kw, c)
            for c, kw in zip(chunks, kw_scores)
        ),
        key=lambda x: x[0],
        reverse=True,
    )[:args.top_k]
    ordered_scored = sorted(scored, key=lambda x: x[3]["chunk_idx"])
    top_chunks = [c for _, _, _, c in ordered_scored]
    source_snippets = [
        {
            "doc_id": c.get("doc_id"),
            "batch_id": c.get("batch_id"),
            "chunk_idx": c.get("chunk_idx"),
            "start_char": c.get("start_char"),
            "end_char": c.get("end_char"),
            "score": round(hyb, 3),
            "vec_score": round(vec_s, 3),
            "bm25_score": round(kw_s, 3),
            "contentUrl": c.get("_batch_url") or croissant_url,
            "snippet": clean_sentence_snippet(c["text"], query=args.query),
        }
        for hyb, vec_s, kw_s, c in ordered_scored
    ]
    context = "\n\n---\n\n".join(c["text"] for c in top_chunks)
    if args.verbose:
        print(f"[3] Ranked top-{len(top_chunks)} chunks with {embed_model} ({time.time() - t2:.2f}s)", file=sys.stderr)

    # 5. Generate answer with Ollama (streamed to avoid read timeouts on large/CPU models)
    t3 = time.time()
    r_chat = requests.post(
        f"{ollama_url}/api/chat",
        json={
            "model": args.model,
            "think": args.think,
            "stream": True,
            "messages": [
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion: {args.query}\n\nAnswer clearly and concisely based on the context above.",
                }
            ],
        },
        stream=True,
        timeout=(10, 600),
    )
    r_chat.raise_for_status()
    answer_parts = []
    for line in r_chat.iter_lines(decode_unicode=True):
        if not line:
            continue
        chunk = json.loads(line)
        content = chunk.get("message", {}).get("content", "")
        if content:
            answer_parts.append(content)
        if chunk.get("done"):
            break
    answer = "".join(answer_parts).strip()
    if args.verbose:
        print(f"[4] Answered with {args.model} ({time.time() - t3:.2f}s, total {time.time() - t_start:.2f}s)", file=sys.stderr)

    print(answer)

    if args.show_source and source_snippets:
        print("\nReferences")
        for s in source_snippets:
            if args.verbose:
                extra = f" (vec={s['vec_score']}, bm25={s['bm25_score']})" if "vec_score" in s else ""
                doc_tag = f"Doc {s['doc_id']} | " if s.get("doc_id") else ""
                print(f"[{doc_tag}Batch {s['batch_id']} | Chunk {s['chunk_idx']} | chars {s['start_char']}..{s['end_char']} | score={s['score']}{extra}] {s['contentUrl']}")
            else:
                print(s["contentUrl"])
            print(f"  \"{s['snippet']}\"")

    if args.index and answer:
        t4 = time.time()
        target_doc_id = (source_snippets[0].get("doc_id") if args.collection and source_snippets else urlparse(croissant_url).path.rstrip("/").split("/")[-1].replace(".jsonld", ""))
        qa_text = f"Question: {args.query}\n\nAnswer: {answer}"
        r_qemb = requests.post(
            f"{ollama_url}/api/embed",
            json={"model": embed_model, "input": [qa_text]},
            timeout=30,
        )
        r_qemb.raise_for_status()
        qa_vec = r_qemb.json()["embeddings"][0]
        r_idx = requests.post(
            f"{origin}/vault/qa/index",
            json={
                "doc_id": target_doc_id,
                "question": args.query,
                "answer": answer,
                "model": args.model,
                "embedding_model": embed_model,
                "embedding": qa_vec,
                "sources": source_snippets,
            },
            timeout=30,
        )
        r_idx.raise_for_status()
        idx_res = r_idx.json()
        print(
            f"[5] Indexed QA unit {idx_res.get('qa_id')} (qdrant={idx_res.get('qdrant_indexed')}, total_qa={idx_res.get('total_qa_units')}, url={idx_res.get('qa_url')}) in {time.time() - t4:.2f}s",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
