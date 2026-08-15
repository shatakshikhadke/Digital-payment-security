"""
Seeds the database from the JSON files in /data.
Safe to re-run: it clears and reloads all seeded tables.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db, get_session, PaymentEntity, Risk, Source, json_list  # noqa: E402
from dread import score_and_classify  # noqa: E402

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")


def load_json(name):
    with open(os.path.join(DATA_DIR, name), "r") as f:
        return json.load(f)


def seed():
    init_db()
    session = get_session()

    session.query(Risk).delete()
    session.query(PaymentEntity).delete()
    session.query(Source).delete()
    session.commit()

    entities = load_json("entities.json")
    entity_lookup = {}
    for e in entities:
        row = PaymentEntity(
            id=e["id"],
            name=e["name"],
            category=e["category"],
            layer=e["layer"],
            description=e.get("description", ""),
            website=e.get("website", ""),
            payment_type=e.get("payment_type", ""),
            role=e.get("role", ""),
            technologies=json_list(e.get("technologies", [])),
            apis=json_list(e.get("apis", [])),
            auth_mechanisms=json_list(e.get("auth_mechanisms", [])),
            regulations=json_list(e.get("regulations", [])),
            security_considerations=e.get("security_considerations", ""),
            sources=json_list(e.get("sources", [])),
        )
        session.add(row)
        entity_lookup[e["id"]] = e["category"]
    session.commit()

    sources = load_json("sources.json")
    for s in sources:
        session.add(Source(
            id=s["id"], title=s["title"], organization=s.get("organization", ""),
            url=s.get("url", ""), date=s.get("date", ""), entity=s.get("entity", ""),
            relevant_finding=s.get("relevant_finding", ""), source_type=s.get("source_type", ""),
        ))
    session.commit()

    threats = load_json("threats.json")
    for t in threats:
        score, level = score_and_classify(
            t["damage"], t["reproducibility"], t["exploitability"],
            t["affected_users"], t["discoverability"],
        )
        session.add(Risk(
            entity_id=t["entity_id"],
            entity_type=entity_lookup.get(t["entity_id"], "Unknown"),
            layer=t["layer"],
            component=t.get("component", ""),
            stride_category=t["stride_category"],
            threat=t["threat"],
            asset=t.get("asset", ""),
            description=t.get("description", ""),
            damage=t["damage"],
            reproducibility=t["reproducibility"],
            exploitability=t["exploitability"],
            affected_users=t["affected_users"],
            discoverability=t["discoverability"],
            dread_score=score,
            risk_level=level,
            impact=t.get("impact", ""),
            existing_controls=t.get("existing_controls", ""),
            recommended_controls=t.get("recommended_controls", ""),
            framework_mapping=json_list(t.get("framework_mapping", [])),
            source=t.get("source", ""),
            confidence=t.get("confidence", "Medium"),
        ))
    session.commit()
    session.close()

    print(f"Seeded {len(entities)} entities, {len(sources)} sources, {len(threats)} threats.")


if __name__ == "__main__":
    seed()
