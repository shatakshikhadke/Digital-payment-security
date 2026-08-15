"""
Digital Payment Ecosystem Security Assessment - Backend API
FastAPI + SQLite. Serves the JSON API and the static frontend dashboard.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db, get_session, PaymentEntity, Risk, Source, json_list  # noqa: E402
from dread import score_and_classify, RISK_THRESHOLDS  # noqa: E402
from schemas import EntityIn, EntityOut, RiskIn, RiskOut, SourceOut  # noqa: E402

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = FastAPI(
    title="Digital Payment Ecosystem Security Assessment API",
    description="STRIDE/DREAD-based security assessment platform for India's digital payment ecosystem.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def entity_to_out(e: PaymentEntity) -> dict:
    return {
        "id": e.id, "name": e.name, "category": e.category, "layer": e.layer,
        "description": e.description, "website": e.website, "payment_type": e.payment_type,
        "role": e.role, "technologies": json.loads(e.technologies or "[]"),
        "apis": json.loads(e.apis or "[]"), "auth_mechanisms": json.loads(e.auth_mechanisms or "[]"),
        "regulations": json.loads(e.regulations or "[]"), "security_considerations": e.security_considerations,
        "sources": json.loads(e.sources or "[]"),
    }


def risk_to_out(r: Risk) -> dict:
    return {
        "id": r.id, "entity_id": r.entity_id, "entity_type": r.entity_type, "layer": r.layer,
        "component": r.component, "stride_category": r.stride_category, "threat": r.threat,
        "asset": r.asset, "description": r.description, "damage": r.damage,
        "reproducibility": r.reproducibility, "exploitability": r.exploitability,
        "affected_users": r.affected_users, "discoverability": r.discoverability,
        "dread_score": r.dread_score, "risk_level": r.risk_level, "impact": r.impact,
        "existing_controls": r.existing_controls, "recommended_controls": r.recommended_controls,
        "framework_mapping": json.loads(r.framework_mapping or "[]"), "source": r.source,
        "confidence": r.confidence,
    }


# Static domain-knowledge dependency graph for systemic risk analysis.
# Maps an entity_id to the shared infrastructure / PSP / technology-layer
# entities it depends on. This models publicly-understood ecosystem
# relationships (e.g. TPAPs route over UPI via sponsor banks) rather than
# being derived from any confidential data.
DEPENDENCY_GRAPH = {
    "paytm": ["upi", "psp-bank-generic"],
    "phonepe": ["upi", "psp-bank-generic"],
    "gpay": ["upi", "psp-bank-generic"],
    "bhim": ["upi", "psp-bank-generic"],
    "amazon-pay": ["upi", "psp-bank-generic"],
    "pop-upi": ["upi", "psp-bank-generic"],
    "cred": ["upi", "psp-bank-generic"],
    "mobikwik": ["upi", "psp-bank-generic"],
    "razorpay": ["psp-bank-generic", "upi", "juspay"],
    "cashfree": ["psp-bank-generic", "upi"],
    "payu": ["psp-bank-generic", "upi"],
    "billdesk": ["psp-bank-generic", "bbps"],
    "ccavenue": ["psp-bank-generic"],
    "juspay": ["psp-bank-generic"],
    "merchant-layer-generic": ["razorpay", "cashfree", "payu", "billdesk", "ccavenue", "juspay"],
    "netc-fastag": ["psp-bank-generic"],
    "bbps": ["psp-bank-generic"],
    "imps": ["psp-bank-generic"],
    "neft": ["psp-bank-generic"],
    "rtgs": ["psp-bank-generic"],
}


# ---------------------------------------------------------------------------
# Entities
# ---------------------------------------------------------------------------

@app.get("/api/entities", response_model=List[EntityOut])
def list_entities(category: Optional[str] = None, layer: Optional[str] = None, q: Optional[str] = None):
    session = get_session()
    try:
        query = session.query(PaymentEntity)
        if category:
            query = query.filter(PaymentEntity.category == category)
        if layer:
            query = query.filter(PaymentEntity.layer == layer)
        rows = query.all()
        if q:
            q_lower = q.lower()
            rows = [r for r in rows if q_lower in r.name.lower() or q_lower in (r.description or "").lower()]
        return [entity_to_out(r) for r in rows]
    finally:
        session.close()


@app.get("/api/entities/{entity_id}", response_model=EntityOut)
def get_entity(entity_id: str):
    session = get_session()
    try:
        e = session.get(PaymentEntity, entity_id)
        if not e:
            raise HTTPException(404, "Entity not found")
        return entity_to_out(e)
    finally:
        session.close()


def slugify(name: str) -> str:
    return "-".join(name.lower().strip().split())[:64]


@app.post("/api/entities", response_model=EntityOut)
def create_entity(entity: EntityIn):
    session = get_session()
    try:
        entity_id = entity.id or slugify(entity.name)
        if session.get(PaymentEntity, entity_id):
            raise HTTPException(400, f"Entity id '{entity_id}' already exists")
        row = PaymentEntity(
            id=entity_id, name=entity.name, category=entity.category, layer=entity.layer,
            description=entity.description, website=entity.website, payment_type=entity.payment_type,
            role=entity.role, technologies=json_list(entity.technologies), apis=json_list(entity.apis),
            auth_mechanisms=json_list(entity.auth_mechanisms), regulations=json_list(entity.regulations),
            security_considerations=entity.security_considerations, sources=json_list(entity.sources),
        )
        session.add(row)
        session.commit()
        return entity_to_out(row)
    finally:
        session.close()


@app.put("/api/entities/{entity_id}", response_model=EntityOut)
def update_entity(entity_id: str, entity: EntityIn):
    session = get_session()
    try:
        row = session.get(PaymentEntity, entity_id)
        if not row:
            raise HTTPException(404, "Entity not found")
        row.name = entity.name
        row.category = entity.category
        row.layer = entity.layer
        row.description = entity.description
        row.website = entity.website
        row.payment_type = entity.payment_type
        row.role = entity.role
        row.technologies = json_list(entity.technologies)
        row.apis = json_list(entity.apis)
        row.auth_mechanisms = json_list(entity.auth_mechanisms)
        row.regulations = json_list(entity.regulations)
        row.security_considerations = entity.security_considerations
        row.sources = json_list(entity.sources)
        session.commit()
        return entity_to_out(row)
    finally:
        session.close()


@app.delete("/api/entities/{entity_id}")
def delete_entity(entity_id: str):
    session = get_session()
    try:
        row = session.get(PaymentEntity, entity_id)
        if not row:
            raise HTTPException(404, "Entity not found")
        session.delete(row)
        session.query(Risk).filter(Risk.entity_id == entity_id).delete()
        session.commit()
        return {"status": "deleted", "id": entity_id}
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Risks (DREAD engine + risk register)
# ---------------------------------------------------------------------------

@app.get("/api/risks", response_model=List[RiskOut])
def list_risks(
    entity_id: Optional[str] = None,
    stride_category: Optional[str] = None,
    risk_level: Optional[str] = None,
    layer: Optional[str] = None,
    framework: Optional[str] = None,
    confidence: Optional[str] = None,
    sort_by: str = Query("dread_score", pattern="^(dread_score|threat|risk_level|layer)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
):
    session = get_session()
    try:
        query = session.query(Risk)
        if entity_id:
            query = query.filter(Risk.entity_id == entity_id)
        if stride_category:
            query = query.filter(Risk.stride_category == stride_category)
        if risk_level:
            query = query.filter(Risk.risk_level == risk_level)
        if layer:
            query = query.filter(Risk.layer == layer)
        if confidence:
            query = query.filter(Risk.confidence == confidence)
        rows = query.all()
        if framework:
            rows = [r for r in rows if framework in json.loads(r.framework_mapping or "[]")]

        reverse = order == "desc"
        if sort_by == "dread_score":
            rows.sort(key=lambda r: r.dread_score, reverse=reverse)
        elif sort_by == "threat":
            rows.sort(key=lambda r: r.threat, reverse=reverse)
        elif sort_by == "risk_level":
            rows.sort(key=lambda r: r.dread_score, reverse=reverse)
        elif sort_by == "layer":
            rows.sort(key=lambda r: r.layer, reverse=reverse)

        return [risk_to_out(r) for r in rows]
    finally:
        session.close()


@app.get("/api/risks/{risk_id}", response_model=RiskOut)
def get_risk(risk_id: int):
    session = get_session()
    try:
        r = session.get(Risk, risk_id)
        if not r:
            raise HTTPException(404, "Risk not found")
        return risk_to_out(r)
    finally:
        session.close()


@app.post("/api/risks", response_model=RiskOut)
def create_risk(risk: RiskIn):
    session = get_session()
    try:
        entity = session.get(PaymentEntity, risk.entity_id)
        if not entity:
            raise HTTPException(400, f"Unknown entity_id '{risk.entity_id}'. Create the entity first.")
        score, level = score_and_classify(
            risk.damage, risk.reproducibility, risk.exploitability,
            risk.affected_users, risk.discoverability,
        )
        row = Risk(
            entity_id=risk.entity_id, entity_type=entity.category, layer=risk.layer,
            component=risk.component, stride_category=risk.stride_category, threat=risk.threat,
            asset=risk.asset, description=risk.description, damage=risk.damage,
            reproducibility=risk.reproducibility, exploitability=risk.exploitability,
            affected_users=risk.affected_users, discoverability=risk.discoverability,
            dread_score=score, risk_level=level, impact=risk.impact,
            existing_controls=risk.existing_controls, recommended_controls=risk.recommended_controls,
            framework_mapping=json_list(risk.framework_mapping), source=risk.source,
            confidence=risk.confidence,
        )
        session.add(row)
        session.commit()
        return risk_to_out(row)
    finally:
        session.close()


@app.put("/api/risks/{risk_id}", response_model=RiskOut)
def update_risk(risk_id: int, risk: RiskIn):
    session = get_session()
    try:
        row = session.get(Risk, risk_id)
        if not row:
            raise HTTPException(404, "Risk not found")
        entity = session.get(PaymentEntity, risk.entity_id)
        if not entity:
            raise HTTPException(400, f"Unknown entity_id '{risk.entity_id}'")
        score, level = score_and_classify(
            risk.damage, risk.reproducibility, risk.exploitability,
            risk.affected_users, risk.discoverability,
        )
        row.entity_id = risk.entity_id
        row.entity_type = entity.category
        row.layer = risk.layer
        row.component = risk.component
        row.stride_category = risk.stride_category
        row.threat = risk.threat
        row.asset = risk.asset
        row.description = risk.description
        row.damage = risk.damage
        row.reproducibility = risk.reproducibility
        row.exploitability = risk.exploitability
        row.affected_users = risk.affected_users
        row.discoverability = risk.discoverability
        row.dread_score = score
        row.risk_level = level
        row.impact = risk.impact
        row.existing_controls = risk.existing_controls
        row.recommended_controls = risk.recommended_controls
        row.framework_mapping = json_list(risk.framework_mapping)
        row.source = risk.source
        row.confidence = risk.confidence
        session.commit()
        return risk_to_out(row)
    finally:
        session.close()


@app.delete("/api/risks/{risk_id}")
def delete_risk(risk_id: int):
    session = get_session()
    try:
        row = session.get(Risk, risk_id)
        if not row:
            raise HTTPException(404, "Risk not found")
        session.delete(row)
        session.commit()
        return {"status": "deleted", "id": risk_id}
    finally:
        session.close()


@app.get("/api/risks/export/csv")
def export_risks_csv():
    import csv
    import io
    from fastapi.responses import StreamingResponse

    session = get_session()
    try:
        rows = session.query(Risk).all()
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow([
            "Risk ID", "Entity", "Entity Type", "Layer", "Component", "STRIDE Category",
            "Threat", "Asset", "Description", "Damage", "Reproducibility", "Exploitability",
            "Affected Users", "Discoverability", "DREAD Score", "Risk Level", "Impact",
            "Existing Controls", "Recommended Controls", "Framework Mapping", "Source", "Confidence",
        ])
        for r in rows:
            writer.writerow([
                r.id, r.entity_id, r.entity_type, r.layer, r.component, r.stride_category,
                r.threat, r.asset, r.description, r.damage, r.reproducibility, r.exploitability,
                r.affected_users, r.discoverability, r.dread_score, r.risk_level, r.impact,
                r.existing_controls, r.recommended_controls, r.framework_mapping, r.source, r.confidence,
            ])
        buf.seek(0)
        return StreamingResponse(
            iter([buf.getvalue()]), media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=risk_register.csv"},
        )
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------

@app.get("/api/sources", response_model=List[SourceOut])
def list_sources():
    session = get_session()
    try:
        rows = session.query(Source).all()
        return [{
            "id": r.id, "title": r.title, "organization": r.organization, "url": r.url,
            "date": r.date, "entity": r.entity, "relevant_finding": r.relevant_finding,
            "source_type": r.source_type,
        } for r in rows]
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Frameworks
# ---------------------------------------------------------------------------

@app.get("/api/frameworks")
def get_frameworks():
    with open(os.path.join(BASE_DIR, "data", "frameworks.json")) as f:
        return json.load(f)


@app.get("/api/frameworks/mapping")
def framework_mapping_with_risks():
    """Returns each framework control alongside the risks currently mapped to it."""
    session = get_session()
    try:
        with open(os.path.join(BASE_DIR, "data", "frameworks.json")) as f:
            fw = json.load(f)
        risks = session.query(Risk).all()
        result = {"rbi": [], "owasp_api_top10_2023": [], "nist_csf": fw["nist_csf"]}
        for control in fw["rbi"]:
            mapped = [risk_to_out(r) for r in risks if control["code"] in json.loads(r.framework_mapping or "[]")]
            result["rbi"].append({**control, "mapped_risks": mapped, "risk_count": len(mapped)})
        for control in fw["owasp_api_top10_2023"]:
            mapped = [risk_to_out(r) for r in risks if control["code"] in json.loads(r.framework_mapping or "[]")]
            result["owasp_api_top10_2023"].append({**control, "mapped_risks": mapped, "risk_count": len(mapped)})
        return result
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Dashboard summary
# ---------------------------------------------------------------------------

@app.get("/api/dashboard/summary")
def dashboard_summary():
    session = get_session()
    try:
        entities = session.query(PaymentEntity).all()
        risks = session.query(Risk).all()

        level_counts = Counter(r.risk_level for r in risks)
        stride_counts = Counter(r.stride_category for r in risks)
        layer_counts = Counter(r.layer for r in risks)
        entity_type_counts = Counter(e.category for e in entities)

        avg_dread = round(sum(r.dread_score for r in risks) / len(risks), 2) if risks else 0

        by_entity = defaultdict(list)
        for r in risks:
            by_entity[r.entity_id].append(r.dread_score)
        highest_risk_entity = None
        if by_entity:
            entity_avgs = {eid: sum(v) / len(v) for eid, v in by_entity.items()}
            top_id = max(entity_avgs, key=entity_avgs.get)
            entity_obj = session.get(PaymentEntity, top_id)
            highest_risk_entity = {
                "id": top_id,
                "name": entity_obj.name if entity_obj else top_id,
                "avg_dread": round(entity_avgs[top_id], 2),
            }

        highest_risk_layer = None
        if risks:
            layer_scores = defaultdict(list)
            for r in risks:
                layer_scores[r.layer].append(r.dread_score)
            layer_avgs = {layer: sum(v) / len(v) for layer, v in layer_scores.items()}
            top_layer = max(layer_avgs, key=layer_avgs.get)
            highest_risk_layer = {"layer": top_layer, "avg_dread": round(layer_avgs[top_layer], 2)}

        most_common_stride = stride_counts.most_common(1)[0][0] if stride_counts else None

        return {
            "total_entities": len(entities),
            "total_threats": len(risks),
            "risk_distribution": {
                "Critical": level_counts.get("Critical", 0),
                "High": level_counts.get("High", 0),
                "Medium": level_counts.get("Medium", 0),
                "Low": level_counts.get("Low", 0),
            },
            "average_dread": avg_dread,
            "stride_distribution": dict(stride_counts),
            "layer_distribution": dict(layer_counts),
            "entity_type_distribution": dict(entity_type_counts),
            "most_common_stride_category": most_common_stride,
            "highest_risk_entity": highest_risk_entity,
            "highest_risk_layer": highest_risk_layer,
            "systemic_risk_score": _systemic_risk_score(session),
            "risk_thresholds": [{"upper_bound": ub, "label": label} for ub, label in RISK_THRESHOLDS],
        }
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------

@app.get("/api/compare")
def compare_entities(entities: str = Query(..., description="Comma-separated entity ids")):
    session = get_session()
    try:
        ids = [e.strip() for e in entities.split(",") if e.strip()]
        results = []
        for eid in ids:
            entity = session.get(PaymentEntity, eid)
            if not entity:
                continue
            risks = session.query(Risk).filter(Risk.entity_id == eid).all()
            level_counts = Counter(r.risk_level for r in risks)
            avg_dread = round(sum(r.dread_score for r in risks) / len(risks), 2) if risks else 0
            results.append({
                "id": eid, "name": entity.name, "type": entity.category,
                "total_threats": len(risks),
                "critical": level_counts.get("Critical", 0),
                "high": level_counts.get("High", 0),
                "medium": level_counts.get("Medium", 0),
                "low": level_counts.get("Low", 0),
                "avg_dread": avg_dread,
            })
        return {
            "entities": results,
            "disclaimer": "Research assessment based on publicly available information and modeled threat "
                           "scenarios. A higher threat count does not imply the entity is objectively less secure "
                           "-- it may reflect greater publicly documented surface area or research depth.",
        }
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Systemic risk
# ---------------------------------------------------------------------------

def _systemic_risk_score(session) -> float:
    """
    Aggregate systemic risk score: for each shared dependency, weight its own
    average DREAD score by the number of distinct entities that depend on it.
    Normalized to a 1-10 scale for readability alongside individual DREAD scores.
    """
    dependents = defaultdict(set)
    for entity_id, deps in DEPENDENCY_GRAPH.items():
        for dep in deps:
            dependents[dep].add(entity_id)

    if not dependents:
        return 0.0

    weighted_total = 0.0
    weight_sum = 0.0
    for dep_id, dependent_set in dependents.items():
        risks = session.query(Risk).filter(Risk.entity_id == dep_id).all()
        if not risks:
            continue
        avg = sum(r.dread_score for r in risks) / len(risks)
        weight = len(dependent_set)
        weighted_total += avg * weight
        weight_sum += weight

    if weight_sum == 0:
        return 0.0
    return round(weighted_total / weight_sum, 2)


@app.get("/api/systemic-risk")
def systemic_risk():
    session = get_session()
    try:
        dependents = defaultdict(set)
        for entity_id, deps in DEPENDENCY_GRAPH.items():
            for dep in deps:
                dependents[dep].add(entity_id)

        nodes = []
        for dep_id, dependent_set in sorted(dependents.items(), key=lambda kv: -len(kv[1])):
            entity = session.get(PaymentEntity, dep_id)
            risks = session.query(Risk).filter(Risk.entity_id == dep_id).all()
            avg_dread = round(sum(r.dread_score for r in risks) / len(risks), 2) if risks else 0
            nodes.append({
                "id": dep_id,
                "name": entity.name if entity else dep_id,
                "dependent_count": len(dependent_set),
                "dependents": sorted(dependent_set),
                "avg_dread": avg_dread,
                "threat_count": len(risks),
            })

        edges = [{"from": eid, "to": dep} for eid, deps in DEPENDENCY_GRAPH.items() for dep in deps]

        return {
            "systemic_risk_score": _systemic_risk_score(session),
            "shared_dependencies": nodes,
            "dependency_edges": edges,
            "methodology": "Systemic risk weights each shared dependency's average DREAD score by how many "
                            "distinct ecosystem entities rely on it, based on publicly understood architectural "
                            "relationships (e.g. TPAPs routing through UPI and sponsor banks).",
        }
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

@app.get("/api/config/dread-scale")
def dread_scale():
    return {
        "scale": "1-10 per component",
        "formula": "(Damage + Reproducibility + Exploitability + Affected Users + Discoverability) / 5",
        "thresholds": [{"upper_bound": ub, "label": label} for ub, label in RISK_THRESHOLDS],
    }


# ---------------------------------------------------------------------------
# Frontend static hosting
# ---------------------------------------------------------------------------

if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/")
    def serve_index():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
