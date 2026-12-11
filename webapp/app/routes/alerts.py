"""Alerts routes - view and manage security alerts."""
from flask import Blueprint, render_template, jsonify, request, current_app
from app.decorators import login_required
from datetime import datetime, timedelta
import os

alerts_bp = Blueprint('alerts', __name__)

MONGO_DB = os.getenv('MONGO_DB', 'elk_monitoring')


def get_alerts_collection():
    """Get alerts collection from MongoDB."""
    return current_app.extensions['db']['alerts']


@alerts_bp.route('/alerts')
@login_required
def alerts_page():
    """Display alerts page."""
    return render_template('alerts.html')


@alerts_bp.route('/api/v1/alerts')
@login_required
def get_alerts():
    """Get alerts list (API)."""
    # Pagination
    page = int(request.args.get('page', 1))
    size = min(int(request.args.get('size', 50)), 100)
    skip = (page - 1) * size
    
    # Filters
    status = request.args.get('status')  # active, acknowledged, resolved
    severity = request.args.get('severity')  # high, medium, low
    rule_id = request.args.get('rule_id')
    
    # Build query
    query = {}
    if status:
        if status == 'active':
            query['status'] = 'active'
            query['acknowledged'] = False
        elif status == 'acknowledged':
            query['acknowledged'] = True
            query['status'] = {'$ne': 'resolved'}
        elif status == 'resolved':
            query['status'] = 'resolved'
    
    if severity:
        query['severity'] = severity
    
    if rule_id:
        query['rule_id'] = rule_id
    
    try:
        alerts_collection = get_alerts_collection()
        
        # Get total count
        total = alerts_collection.count_documents(query)
        
        # Get alerts
        cursor = alerts_collection.find(query).sort('created_at', -1).skip(skip).limit(size)
        alerts = []
        
        for alert in cursor:
            alert['_id'] = str(alert['_id'])
            alert['created_at'] = alert['created_at'].isoformat() if isinstance(alert['created_at'], datetime) else alert['created_at']
            if 'acknowledged_at' in alert and isinstance(alert['acknowledged_at'], datetime):
                alert['acknowledged_at'] = alert['acknowledged_at'].isoformat()
            if 'resolved_at' in alert and isinstance(alert['resolved_at'], datetime):
                alert['resolved_at'] = alert['resolved_at'].isoformat()
            alerts.append(alert)
        
        return jsonify({
            'alerts': alerts,
            'total': total,
            'page': page,
            'size': size,
            'pages': (total + size - 1) // size
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@alerts_bp.route('/api/v1/alerts/<alert_id>/acknowledge', methods=['POST'])
@login_required
def acknowledge_alert(alert_id):
    """Acknowledge an alert."""
    try:
        alerts_collection = get_alerts_collection()
        
        from bson import ObjectId
        result = alerts_collection.update_one(
            {'_id': ObjectId(alert_id)},
            {
                '$set': {
                    'acknowledged': True,
                    'acknowledged_at': datetime.utcnow(),
                    'acknowledged_by': request.form.get('user', 'unknown')
                }
            }
        )
        
        if result.modified_count > 0:
            return jsonify({'message': 'Alert acknowledged', 'alert_id': alert_id})
        else:
            return jsonify({'error': 'Alert not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@alerts_bp.route('/api/v1/alerts/<alert_id>/resolve', methods=['POST'])
@login_required
def resolve_alert(alert_id):
    """Resolve an alert."""
    try:
        alerts_collection = get_alerts_collection()
        
        from bson import ObjectId
        result = alerts_collection.update_one(
            {'_id': ObjectId(alert_id)},
            {
                '$set': {
                    'status': 'resolved',
                    'resolved_at': datetime.utcnow(),
                    'resolved_by': request.form.get('user', 'unknown'),
                    'resolution_note': request.form.get('note', '')
                }
            }
        )
        
        if result.modified_count > 0:
            return jsonify({'message': 'Alert resolved', 'alert_id': alert_id})
        else:
            return jsonify({'error': 'Alert not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@alerts_bp.route('/api/v1/alerts/stats')
@login_required
def alerts_stats():
    """Get alerts statistics."""
    try:
        alerts_collection = get_alerts_collection()
        
        # Count by status
        active_count = alerts_collection.count_documents({'status': 'active', 'acknowledged': False})
        acknowledged_count = alerts_collection.count_documents({'acknowledged': True, 'status': {'$ne': 'resolved'}})
        resolved_count = alerts_collection.count_documents({'status': 'resolved'})
        
        # Count by severity (active only)
        high_count = alerts_collection.count_documents({'severity': 'high', 'status': 'active'})
        medium_count = alerts_collection.count_documents({'severity': 'medium', 'status': 'active'})
        low_count = alerts_collection.count_documents({'severity': 'low', 'status': 'active'})
        
        # Recent alerts (last 24h)
        yesterday = datetime.utcnow() - timedelta(hours=24)
        recent_count = alerts_collection.count_documents({'created_at': {'$gte': yesterday}})
        
        return jsonify({
            'by_status': {
                'active': active_count,
                'acknowledged': acknowledged_count,
                'resolved': resolved_count
            },
            'by_severity': {
                'high': high_count,
                'medium': medium_count,
                'low': low_count
            },
            'recent_24h': recent_count,
            'total': alerts_collection.count_documents({})
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
