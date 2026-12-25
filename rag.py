from google import genai

def search_policy(question: str) -> str:
    """Finds the company payment rule that best fits a question."""
    print("Agent used: search_policy")
    with open("policy.txt", encoding="utf-8") as f:
        rules = [r.strip() for r in f.read().split("\n\n") if r.strip()]

    client = genai.Client()
    result = client.models.embed_content(
        model="gemini-embedding-001", contents=rules + [question])
    vectors = [e.values for e in result.embeddings]
    q = vectors.pop()

    def similarity(v):
        dot = sum(a * b for a, b in zip(q, v))
        return dot / (sum(a * a for a in q) ** 0.5 * sum(b * b for b in v) ** 0.5)

    scores = [similarity(v) for v in vectors]
    return rules[scores.index(max(scores))]

if __name__ == "__main__":
    print(search_policy("The same bill was sent to us two times. What do we do?"))