import os
import json
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

class Neo4jManager:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def store_graph(self, data):
        with self.driver.session() as session:
            # 1. 노드 저장
            for node in data['nodes']:
                query = f"""
                MERGE (n:{node['label']} {{id: $id}})
                SET n += $properties
                """
                session.run(query, id=node['id'], properties=node.get('properties', {}))
            
            # 2. 관계 저장
            for rel in data['relationships']:
                query = f"""
                MATCH (a {{id: $source}}), (b {{id: $target}})
                MERGE (a)-[r:{rel['type']}]->(b)
                SET r += $properties
                """
                session.run(query, source=rel['source'], target=rel['target'], properties=rel.get('properties', {}))
        
        print("Successfully stored knowledge graph to Neo4j.")

if __name__ == "__main__":
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "password123")
    
    manager = Neo4jManager(uri, user, password)
    
    try:
        with open("graph_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        manager.store_graph(data)
    except FileNotFoundError:
        print("graph_data.json not found. Run extract_graph.py first.")
    finally:
        manager.close()
