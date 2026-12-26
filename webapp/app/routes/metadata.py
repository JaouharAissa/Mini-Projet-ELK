"""Metadata API routes for log metadata stored in MongoDB."""
import logging
from flask import Blueprint, current_app, jsonify, request
from datetime import datetime, timedelta
from ..decorators import login_required

bp = Blueprint("metadata", __name__, url_prefix="/api/v1/metadata")
log = logging.getLogger("webapp.routes.metadata")


@bp.get("")
@login_required
def list_metadata():
    """
    List log metadata with pagination and filtering.
    
    Query parameters:
        - page: Page number (default: 1)
        - size: Items per page (default: 50, max: 100)
        - level: Filter by log level
        - service: Filter by service name
        - username: Filter by username
        - has_error: Filter error logs (true/false)
        - date_from: Start date (ISO format)
        - date_to: End date (ISO format)
    
    Returns:
        200: {"metadata": [...], "total": N, "page": N, "size": N, "pages": N}
        400: {"error": "Invalid parameters"}
        503: {"error": "Database unavailable"}
    """
    try:
        # Parse pagination
        page = max(int(request.args.get("page", 1)), 1)
        size = min(max(int(request.args.get("size", 50)), 1), 100)
        
        # Build filter query
        query = {}
        
        if request.args.get("level"):
            query["level"] = request.args["level"].upper()
        
        if request.args.get("service"):
            query["service"] = request.args["service"]
        
        if request.args.get("username"):
            query["username"] = request.args["username"]
        
        if request.args.get("has_error"):
            query["has_error"] = request.args["has_error"].lower() == "true"
        
        if request.args.get("src_ip"):
            query["src_ip"] = request.args["src_ip"]
        
        # Date range filter
        if request.args.get("date_from") or request.args.get("date_to"):
            date_range = {}
            if request.args.get("date_from"):
                date_range["$gte"] = datetime.fromisoformat(request.args["date_from"])
            if request.args.get("date_to"):
                date_range["$lte"] = datetime.fromisoformat(request.args["date_to"])
            query["timestamp"] = date_range
        
        # Get collection - extensions["db"] est déjà la database
        collection = current_app.extensions["db"]["log_metadata"]
        
        # Count total
        total = collection.count_documents(query)
        
        # Get metadata with pagination
        cursor = collection.find(query).sort("timestamp", -1).skip((page - 1) * size).limit(size)
        
        metadata_list = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            if isinstance(doc.get("timestamp"), datetime):
                doc["timestamp"] = doc["timestamp"].isoformat()
            if isinstance(doc.get("extracted_at"), str):
                try:
                    doc["extracted_at"] = datetime.fromisoformat(doc["extracted_at"]).isoformat()
                except:
                    pass
            if isinstance(doc.get("processed_at"), str):
                try:
                    doc["processed_at"] = datetime.fromisoformat(doc["processed_at"]).isoformat()
                except:
                    pass
            metadata_list.append(doc)
        
        pages = (total + size - 1) // size
        
        return jsonify({
            "metadata": metadata_list,
            "total": total,
            "page": page,
            "size": size,
            "pages": pages
        })
    
    except ValueError:
        return jsonify(error="Invalid parameters"), 400
    except Exception as e:
        log.exception("Failed to fetch metadata")
        return jsonify(error="Database unavailable"), 503


@bp.get("/stats")
@login_required
def metadata_stats():
    """
    Get metadata statistics.
    
    Returns:
        200: Statistics object
        503: {"error": "Database unavailable"}
    """
    try:
        collection = current_app.extensions["db"]["log_metadata"]
        
        # Total metadata
        total = collection.count_documents({})
        
        # Count by level
        level_pipeline = [
            {"$group": {"_id": "$level", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        level_stats = list(collection.aggregate(level_pipeline))
        
        # Count by service
        service_pipeline = [
            {"$group": {"_id": "$service", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]
        service_stats = list(collection.aggregate(service_pipeline))
        
        # Error count
        error_count = collection.count_documents({"has_error": True})
        
        # Recent metadata (last hour)
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        recent_count = collection.count_documents({
            "extracted_at": {"$gte": one_hour_ago.isoformat()}
        })
        
        # Top users
        user_pipeline = [
            {"$group": {"_id": "$username", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]
        top_users = list(collection.aggregate(user_pipeline))
        
        # Top IPs
        ip_pipeline = [
            {"$group": {"_id": "$src_ip", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]
        top_ips = list(collection.aggregate(ip_pipeline))
        
        return jsonify({
            "total_metadata": total,
            "error_count": error_count,
            "recent_hour": recent_count,
            "by_level": {item["_id"]: item["count"] for item in level_stats if item["_id"]},
            "by_service": {item["_id"]: item["count"] for item in service_stats if item["_id"]},
            "top_users": [{"username": item["_id"], "count": item["count"]} for item in top_users if item["_id"]],
            "top_ips": [{"ip": item["_id"], "count": item["count"]} for item in top_ips if item["_id"]]
        })
    
    except Exception as e:
        log.exception("Failed to fetch metadata stats")
        return jsonify(error="Database unavailable"), 503


@bp.get("/<metadata_id>")
@login_required
def get_metadata(metadata_id):
    """
    Get specific metadata by ID.
    
    Returns:
        200: Metadata object
        404: {"error": "Metadata not found"}
        503: {"error": "Database unavailable"}
    """
    try:
        from bson import ObjectId
        
        collection = current_app.extensions["db"]["log_metadata"]
        
        doc = collection.find_one({"_id": ObjectId(metadata_id)})
        
        if not doc:
            return jsonify(error="Metadata not found"), 404
        
        doc["_id"] = str(doc["_id"])
        if isinstance(doc.get("timestamp"), datetime):
            doc["timestamp"] = doc["timestamp"].isoformat()
        
        return jsonify(doc)
    
    except Exception as e:
        log.exception("Failed to fetch metadata")
        return jsonify(error="Database unavailable"), 503
