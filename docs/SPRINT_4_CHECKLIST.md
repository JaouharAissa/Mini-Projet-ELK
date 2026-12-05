# Sprint 4 - Kibana Dashboard - Checklist

## ✅ Pre-requisites
- [x] Services running (docker compose up -d)
- [x] 4626 logs in Elasticsearch
- [x] Kibana accessible at http://localhost:5601
- [x] Login credentials: admin / Admin@2024

---

## 📋 Step-by-Step Checklist

### Step 1: Create Data View (⏱️ 1 min)
- [ ] Open Kibana: http://localhost:5601
- [ ] Navigate to: **Menu (☰) → Management → Stack Management → Data Views**
- [ ] Click **"Create data view"**
- [ ] Fill in:
  - **Name**: `Security Logs`
  - **Index pattern**: `logs-security-*`
  - **Timestamp field**: `@timestamp`
- [ ] Click **"Save data view to Kibana"**

**✓ Verification**: You should see "Security Logs" in your data views list

---

### Step 2: Create Visualization #1 - Timeline (⏱️ 2 min)
- [ ] Navigate to: **Menu (☰) → Analytics → Visualize Library**
- [ ] Click **"Create visualization"**
- [ ] Select **"Security Logs"** data view
- [ ] Choose chart type: **Area** or **Line**
- [ ] Configure:
  - **Horizontal axis**: Click "Add" → Select `@timestamp` → Choose **Date Histogram**
  - **Vertical axis**: Should default to **Count**
  - **Break down by**: Click "Add" → Select `level.keyword` → Choose **Terms**
- [ ] Click **"Save"**
  - **Title**: `Security Logs Timeline`
  - **Description**: `Timeline showing security log events over time, colored by severity level`
- [ ] Click **"Save and return"**

**✓ Verification**: You should see a colorful timeline with different log levels

---

### Step 3: Create Visualization #2 - Top 10 IPs (⏱️ 2 min)
- [ ] In Visualize Library, click **"Create visualization"**
- [ ] Select **"Security Logs"** data view
- [ ] Choose chart type: **Bar (Horizontal)** or **Table**
- [ ] Configure:
  - **Rows/Horizontal axis**: Click "Add" → Select `src_ip.keyword` → Choose **Terms**
  - Set **Number of values**: `10`
  - Set **Order by**: `Count` (Descending)
  - **Metrics**: Should default to **Count**
- [ ] Click **"Save"**
  - **Title**: `Top 10 Source IPs`
  - **Description**: `Most active source IP addresses by log count`
- [ ] Click **"Save and return"**

**✓ Verification**: You should see a list of IP addresses with counts

---

### Step 4: Create Visualization #3 - Log Levels (⏱️ 2 min)
- [ ] In Visualize Library, click **"Create visualization"**
- [ ] Select **"Security Logs"** data view
- [ ] Choose chart type: **Pie** or **Donut**
- [ ] Configure:
  - **Slice by**: Click "Add" → Select `level.keyword` → Choose **Terms**
  - **Metrics**: Should default to **Count**
- [ ] Click **"Save"**
  - **Title**: `Log Level Distribution`
  - **Description**: `Distribution of logs by severity level (ERROR, WARN, INFO)`
- [ ] Click **"Save and return"**

**✓ Verification**: You should see a pie chart with log level segments

---

### Step 5: Create Dashboard (⏱️ 3 min)
- [ ] Navigate to: **Menu (☰) → Analytics → Dashboard**
- [ ] Click **"Create dashboard"**
- [ ] Click **"Add from library"** (or **"Add"** button)
- [ ] Select all 3 visualizations:
  - [ ] Security Logs Timeline
  - [ ] Top 10 Source IPs
  - [ ] Log Level Distribution
- [ ] Arrange panels (drag to resize and position):
  - **Timeline**: Full width at top
  - **Top 10 IPs**: Bottom left (50% width)
  - **Log Level Distribution**: Bottom right (50% width)
- [ ] Set time range: **Last 30 days** (top right corner)
- [ ] Optional: Enable **Auto-refresh** (1 minute)
- [ ] Click **"Save"**
  - **Title**: `Security Logs Overview`
  - **Description**: `Comprehensive dashboard for monitoring security logs, displaying timeline trends, top source IPs, and log level distribution`
  - [ ] Check: **Store time with dashboard**
- [ ] Click **"Save"**

**✓ Verification**: Dashboard shows all 3 visualizations with data

---

### Step 6: Export Dashboard (⏱️ 1 min)
- [ ] Navigate to: **Menu (☰) → Management → Stack Management → Saved Objects**
- [ ] In search box, type: `Security Logs Overview`
- [ ] **Select the dashboard** (checkbox)
- [ ] Click **"Export X objects"** button
- [ ] **Important**: Check **"Include related objects"** (to export visualizations too)
- [ ] Click **"Export"**
- [ ] Save file as: `security-logs-dashboard.ndjson`

**✓ Verification**: File downloaded to your Downloads folder

---

### Step 7: Move Exported File (⏱️ 1 min)
- [ ] Locate downloaded file: `security-logs-dashboard.ndjson`
- [ ] Copy/move to: `elk/kibana/dashboards/security-logs-dashboard.ndjson`

---

### Step 8: Screenshots (⏱️ 2 min) - Optional but Recommended
Take screenshots and save to `docs/screenshots/kibana/`:
- [ ] `01-data-view.png` - Data View list showing "Security Logs"
- [ ] `02-timeline-visualization.png` - Timeline visualization
- [ ] `03-top-ips-visualization.png` - Top 10 IPs visualization
- [ ] `04-log-levels-visualization.png` - Log Level Distribution
- [ ] `05-dashboard-full.png` - Complete dashboard view

---

## 📦 Final Deliverables

When complete, you should have:
- ✅ Kibana Data View: `Security Logs` (logs-security-*)
- ✅ 3 Visualizations created and saved
- ✅ 1 Dashboard: `Security Logs Overview`
- ✅ Exported file: `elk/kibana/dashboards/security-logs-dashboard.ndjson`
- ✅ Screenshots in: `docs/screenshots/kibana/` (optional)

---

## 🎯 Next Steps After Export

1. Verify the exported file is in the correct location
2. Update documentation (README, Sprint 4 completion)
3. Commit and push to GitHub
4. Tag as `sprint-4` and `v1.1.0`

---

## 💡 Tips

- **Can't find a field?** Make sure the Data View is using `logs-security-*` pattern
- **No data showing?** Check the time range (top right) - try "Last 30 days" or "Last 90 days"
- **Visualization looks wrong?** You can edit it anytime from the Visualize Library
- **Need help?** The guide in `docs/KIBANA_DASHBOARD_GUIDE.md` has more detailed instructions

---

## ⚠️ Troubleshooting

**Problem**: "No data view exists"
- **Solution**: Create the data view first (Step 1)

**Problem**: "No results found"
- **Solution**: Adjust time range to include your log data

**Problem**: "Field not found"
- **Solution**: Refresh the data view: Stack Management → Data Views → Security Logs → Refresh

**Problem**: Export button is grayed out
- **Solution**: Make sure you've selected at least one object (checkbox)

---

**Status**: Ready to begin ✅
**Time estimate**: 10-15 minutes total
**Difficulty**: Easy 🟢
