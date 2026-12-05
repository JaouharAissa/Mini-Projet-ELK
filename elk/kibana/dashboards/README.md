# Kibana Dashboards

This directory contains exported Kibana dashboards in NDJSON format.

## Available Dashboards

### Security Logs Overview
**File**: `security-logs-dashboard.ndjson`

**Description**: Comprehensive dashboard for monitoring security logs from the centralized logging system.

**Included Visualizations**:
1. **Security Logs Timeline** - Area/Line chart showing log events over time, colored by severity level
2. **Top 10 Source IPs** - Bar chart or table displaying the most active source IP addresses
3. **Log Level Distribution** - Pie/Donut chart showing the distribution of log severity levels

**Data View**: `logs-security-*` (timestamp field: `@timestamp`)

**Time Range**: Last 30 days (configurable)

**Auto-refresh**: 1 minute (optional)

---

## How to Import

If you need to import this dashboard into a fresh Kibana instance:

1. Navigate to: **Menu (☰) → Management → Stack Management → Saved Objects**
2. Click **"Import"**
3. Select the `.ndjson` file from this directory
4. Choose import options:
   - **Check for existing objects**: enabled (recommended)
   - **Request action on conflict**: Ask for confirmation
5. Click **"Import"**
6. Verify the dashboard appears in: **Analytics → Dashboard**

---

## Dashboard Features

- **Real-time monitoring**: Auto-refresh capability for live log tracking
- **Interactive filtering**: Click on any visualization element to filter the entire dashboard
- **Time range selection**: Flexible time range picker (last 15m, 1h, 24h, 7d, 30d, custom)
- **Responsive layout**: Optimized for different screen sizes
- **Export capability**: Can be exported and shared with other Kibana instances

---

## Requirements

- Elasticsearch with `logs-security-*` indices
- Kibana 8.x or compatible version
- Required fields in log documents:
  - `@timestamp` (date)
  - `level.keyword` (keyword) - Log severity (ERROR, WARN, INFO, etc.)
  - `src_ip.keyword` (keyword) - Source IP address
  - `service` (text/keyword) - Service name
  - `event_type` (text/keyword) - Event type
  - `username` (text/keyword) - Username (if applicable)
  - `message` (text) - Log message

---

## Customization

You can customize these dashboards by:
1. Opening the dashboard in Kibana
2. Clicking **"Edit"**
3. Modifying visualizations, layout, or filters
4. Saving changes
5. Re-exporting if needed

---

**Created**: Sprint 4 - Kibana Dashboard Implementation
**Project**: Mini-Projet-ELK
**Author**: Jaouhar Aissa
**Supervisor**: M. Mohamed Najeh Issaoui
