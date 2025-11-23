import os


NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASS = os.getenv("NEO4J_PASS", "Vonguyen123@")
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

API_PORT = int(os.getenv("API_PORT", "5000"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")


