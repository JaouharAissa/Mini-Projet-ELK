"""ML Anomalies API routes."""
import logging
from flask import Blueprint, current_app, jsonify, request
from datetime import datetime, timedelta
from ..decorators import login_required

bp = Blueprint("ml_anomalies", __name__, url_prefix="/api/v1/ml")
log = logging.getLogger("webapp.routes.ml_anomalies")


@bp.get("/anomalies")
@login_required
def list_anomalies():
    """
    List detected anomalies with pagination and filtering.
    
    Query parameters:
        - page: Page number (default: 1)
        - size: Items per page (default: 50, max: 100)
        - severity: Filter by severity (critical, high, medium, low)
        - entity_type: Filter by entity type (user, ip)
        - hours: Last N hours (default: 24)
    
    Returns:
        200: {"anomalies": [...], "total": N, "page": N, "size": N}
        503: {"error": "Database unavailable"}
    """
    try:
        # Parse pagination
        page = max(int(request.args.get("page", 1)), 1)
        size = min(max(int(request.args.get("size", 50)), 1), 100)
        
        # Build filter query
        query = {}
        
        # Time filter
        hours = int(request.args.get("hours", 24))
        time_threshold = datetime.utcnow() - timedelta(hours=hours)
        query["detected_at"] = {"$gte": time_threshold}
        
        # Severity filter
        if request.args.get("severity"):
            query["severity"] = request.args["severity"].lower()
        
        # Entity type filter
        if request.args.get("entity_type"):
            query["entity_type"] = request.args["entity_type"].lower()
        
        # Get collection
        collection = current_app.extensions["db"]["ml_anomalies"]
        
        # Count total
        total = collection.count_documents(query)
        
        # Get anomalies with pagination
        cursor = collection.find(query).sort("anomaly_score", -1).skip((page - 1) * size).limit(size)
        
        anomalies_list = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            if isinstance(doc.get("detected_at"), datetime):
                doc["detected_at"] = doc["detected_at"].isoformat()
            if isinstance(doc.get("timestamp"), datetime):
                doc["timestamp"] = doc["timestamp"].isoformat()
            anomalies_list.append(doc)
        
        pages = (total + size - 1) // size
        
        return jsonify({
            "anomalies": anomalies_list,
            "total": total,
            "page": page,
            "size": size,
            "pages": pages
        })
    
    except ValueError:
        return jsonify(error="Invalid parameters"), 400
    except Exception as e:
        log.exception("Failed to fetch anomalies")
        return jsonify(error="Database unavailable"), 503


@bp.get("/anomalies/stats")
@login_required
def anomalies_stats():
    """
    Get anomaly detection statistics.
    
    Returns:
        200: Statistics object
        503: {"error": "Database unavailable"}
    """
    try:
        collection = current_app.extensions["db"]["ml_anomalies"]
        
        # Last 24 hours
        last_24h = datetime.utcnow() - timedelta(hours=24)
        
        # Total anomalies
        total = collection.count_documents({})
        total_24h = collection.count_documents({"detected_at": {"$gte": last_24h}})
        
        # By severity (last 24h)
        severity_pipeline = [
            {"$match": {"detected_at": {"$gte": last_24h}}},
            {"$group": {"_id": "$severity", "count": {"$sum": 1}}}
        ]
        severity_stats = {item["_id"]: item["count"] for item in collection.aggregate(severity_pipeline)}
        
        # By entity type (last 24h)
        entity_pipeline = [
            {"$match": {"detected_at": {"$gte": last_24h}}},
            {"$group": {"_id": "$entity_type", "count": {"$sum": 1}}}
        ]
        entity_stats = {item["_id"]: item["count"] for item in collection.aggregate(entity_pipeline)}
        
        # Top anomalies (last 24h)
        top_anomalies = list(collection.find(
            {"detected_at": {"$gte": last_24h}}
        ).sort("anomaly_score", -1).limit(10))
        
        for anomaly in top_anomalies:
            anomaly["_id"] = str(anomaly["_id"])
            if isinstance(anomaly.get("detected_at"), datetime):
                anomaly["detected_at"] = anomaly["detected_at"].isoformat()
        
        # Model info
        models_collection = current_app.extensions["db"]["ml_models"]
        model_info = models_collection.find_one({"type": "isolation_forest"})
        
        if model_info:
            model_info.pop("_id", None)
            if isinstance(model_info.get("trained_at"), datetime):
                model_info["trained_at"] = model_info["trained_at"].isoformat()
        
        return jsonify({
            "total_anomalies": total,
            "last_24h": total_24h,
            "by_severity": severity_stats,
            "by_entity_type": entity_stats,
            "top_anomalies": top_anomalies,
            "model_info": model_info
        })
    
    except Exception as e:
        log.exception("Failed to fetch anomaly stats")
        return jsonify(error="Database unavailable"), 503


@bp.get("/anomalies/<anomaly_id>")
@login_required
def get_anomaly(anomaly_id):
    """
    Get specific anomaly by ID.
    
    Returns:
        200: Anomaly object
        404: {"error": "Anomaly not found"}
        503: {"error": "Database unavailable"}
    """
    try:
        from bson import ObjectId
        
        collection = current_app.extensions["db"]["ml_anomalies"]
        
        doc = collection.find_one({"_id": ObjectId(anomaly_id)})
        
        if not doc:
            return jsonify(error="Anomaly not found"), 404
        
        doc["_id"] = str(doc["_id"])
        if isinstance(doc.get("detected_at"), datetime):
            doc["detected_at"] = doc["detected_at"].isoformat()
        if isinstance(doc.get("timestamp"), datetime):
            doc["timestamp"] = doc["timestamp"].isoformat()
        
        return jsonify(doc)
    
    except Exception as e:
        log.exception("Failed to fetch anomaly")
        return jsonify(error="Database unavailable"), 503
