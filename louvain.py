import pandas as pd
import itertools
import networkx as nx
import math
import community as community_louvain
from networkx.algorithms.community.quality import modularity


df = pd.read_csv("jobs_merged.csv")

# Parse comma-separated skills
def parse_skills(x):
    if isinstance(x, float) and math.isnan(x):
        return []
    return [s.strip().lower() for s in str(x).split(",") if s.strip()]

df["skill_list"] = df["skills"].apply(parse_skills)

# Build skill co-occurrence graph
G = nx.Graph()

for skills in df["skill_list"]:
    skills = sorted(set(skills))
    if len(skills) < 2:
        continue
    for a, b in itertools.combinations(skills, 2):
        if G.has_edge(a, b):
            G[a][b]["weight"] += 1
        else:
            G.add_edge(a, b, weight=1)

print("Nodes:", len(G.nodes()), "Edges:", len(G.edges()))

# prune weak edges (tune this threshold)
MIN_COOC = 10   # co concurrence
H = nx.Graph()
for u, v, d in G.edges(data=True):
    if d["weight"] >= MIN_COOC:
        H.add_edge(u, v, weight=d["weight"])

print("Pruned graph -> Nodes:", len(H.nodes()), "Edges:", len(H.edges()))

# Louvain
partition = community_louvain.best_partition(H, resolution=1)
clusters = {}
for skill, cid in partition.items():
    clusters.setdefault(cid, []).append(skill)

for cid, skills in sorted(clusters.items(), key=lambda x: -len(x[1])): # key orders clusters by descending order
    print(f"\nCluster {cid} (size={len(skills)}):")
    print(", ".join(sorted(skills)))


# Evaluation
communities = [set(skills) for skills in clusters.values()]
modularity_value = modularity(H, communities)
print(f"Modularity Value: {modularity_value}")
