from chains.nl_to_sql import get_agent
from chains.hypothesis import generate_hypotheses
from memory.knowledge_store import save_insight, search_similar

print("=" * 60)
print("NL-TO-SQL TEST")
print("=" * 60)
agent = get_agent()
query = "What is the total revenue across all regions?"
response = agent.invoke(query)
answer = response["output"]
print(answer)

# Save to memory
save_insight(query, answer)

print("\n" + "=" * 60)
print("HYPOTHESIS GENERATION")
print("=" * 60)
insights = generate_hypotheses()
print(insights)

# Save hypothesis to memory
save_insight("auto_hypothesis", insights)

print("\n" + "=" * 60)
print("MEMORY SEARCH TEST")
print("=" * 60)
results = search_similar("revenue by region")
for r in results:
    print(f"Q: {r['query']}\nA: {r['insight'][:100]}...\n")