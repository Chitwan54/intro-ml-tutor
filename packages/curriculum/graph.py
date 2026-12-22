"""Neo4j curriculum graph: seed concepts and ask which ones are unlocked."""

from __future__ import annotations

import os
from typing import Iterable

from dotenv import load_dotenv
from neo4j import GraphDatabase

from packages.curriculum.concepts import CONCEPTS, PREREQUISITES

TARGET_CONCEPT_COUNT = (50, 150)


def _driver():
    load_dotenv()
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "tutorgraph")
    return GraphDatabase.driver(uri, auth=(user, password))


def seed_curriculum() -> dict[str, int]:
    """Replace the curriculum graph with the Step 3 concept slice."""
    driver = _driver()
    try:
        with driver.session() as session:
            session.run("MATCH (c:Concept) DETACH DELETE c")
            session.run(
                """
                UNWIND $concepts AS concept
                CREATE (:Concept {
                    id: concept.id,
                    title: concept.title,
                    summary: concept.summary
                })
                """,
                concepts=CONCEPTS,
            )
            session.run(
                """
                UNWIND $edges AS edge
                MATCH (pre:Concept {id: edge.prerequisite})
                MATCH (concept:Concept {id: edge.concept})
                CREATE (pre)-[:PREREQUISITE]->(concept)
                """,
                edges=[
                    {"prerequisite": pre, "concept": concept}
                    for pre, concept in PREREQUISITES
                ],
            )
            concept_count = session.run(
                "MATCH (c:Concept) RETURN count(c) AS concepts"
            ).single()["concepts"]
            edge_count = session.run(
                "MATCH ()-[r:PREREQUISITE]->() RETURN count(r) AS edges"
            ).single()["edges"]
            return {"concepts": concept_count, "edges": edge_count}
    finally:
        driver.close()


def unlocked_concepts(known_ids: Iterable[str]) -> list[dict[str, str]]:
    """Return concepts whose prerequisites are all in known_ids, excluding known ones."""
    known = list(known_ids)
    driver = _driver()
    try:
        with driver.session() as session:
            result = session.run(
                """
                MATCH (c:Concept)
                WHERE NOT c.id IN $known
                OPTIONAL MATCH (pre:Concept)-[:PREREQUISITE]->(c)
                WITH c, collect(pre.id) AS prereqs
                WHERE all(p IN prereqs WHERE p IN $known)
                RETURN c.id AS id, c.title AS title
                ORDER BY c.id
                """,
                known=known,
            )
            return [{"id": record["id"], "title": record["title"]} for record in result]
    finally:
        driver.close()
