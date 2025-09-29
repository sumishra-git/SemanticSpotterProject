from jiraSpotter import embed_and_store, query_pipeline
from config import TOP_K

def run_tests():
    # Load or create the vector store
    print("Loading/creating Chroma vector store...")
    index = embed_and_store()  

    # Define test queries (expected JiraID)
    test_queries = [
        ("dashboard is very slow", "PROJ-007"),
        ("cannot login with valid credentials", "PROJ-001"),
        ("error when uploading CSV file", "PROJ-030"),
        ("notification email not sent", "PROJ-005"),
        ("search returns empty results", "PROJ-002"),
        ("API returns 500 error", "PROJ-017"),
        ("profile picture not updating", "PROJ-035"),
        ("forgot password link broken", "PROJ-018"),
        ("export PDF download fails", "PROJ-012"),
        ("incorrect total in report summary", "PROJ-004")
    ]

    # Run each query through the pipeline
    top1 = 0
    for query_text, expected_jira_id in test_queries:
        extracted = query_pipeline(index, query_text, top_k=TOP_K)
        top_id = extracted[0]["jiraID"] if extracted else None
        print(f"Query: {query_text}\nExpected: {expected_jira_id} | Top1: {top_id}\n")
        if top_id == expected_jira_id:
            top1 += 1
    print(f"\nTest Results: Top-1 Accuracy: {top1}/{len(test_queries)} = {top1/len(test_queries):.2f}")

if __name__ == "__main__":
    run_tests()