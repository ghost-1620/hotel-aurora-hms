# ✦ Hotel Aurora — Premium Hotel Management System

Hotel Aurora is a modern, full-stack desktop application engineered to streamline hospitality operations and optimize guest self-service workflows. The system leverages a two-tier architecture, pairing an asynchronous, event-driven Python user interface with a robust, highly normalized MySQL relational database.

## 🎨 System Architecture & Interface Design
The application features a unique **Cyberpunk Minimal / Deep Tech** theme designed to eliminate default legacy operating system visuals. Interface scopes are color-coded by department to maximize operational scannability:
* 🩵 **Front Desk:** Cyan theme focusing on registration validation loops.
* 💚 **Housekeeping:** Emerald canvas managing physical room readiness states.
* 💛 **Food & Beverage:** Luxury Gold palette routing service-tier metrics.
* 💙 **Maintenance:** Indigo theme tracking physical infrastructure grids.
* ❤️ **Security:** Crimson accents handling administrative safety parameters.

## 🚀 Key Engineering Implementation
* **Dual-Scope Authentication Gateway:** Dynamically routes data configurations between a Guest Concierge Hub and an administrative Staff Operations Terminal via master PIN verification loops.
* **Relational Database Design:** Complete database scaling using foreign key constraints, targeted data types, and transactional aggregation logic (`SUM`, `COUNT`, `UNION ALL`) running natively on a local MySQL instance.
* **Systemic Reliability Guardrails:** Fully integrated backend rollback mechanisms (`conn.rollback()`) to completely mitigate data corruption risks during partial connection drops.

## 🛠️ Tech Stack & Setup
* **Frontend:** Python 3.x (`tkinter`, `ttk`)
* **Backend Logic:** Modular Object-Oriented Python
* **Database Layer:** MySQL server initialized via `mysql-connector-python`

## 📁 Core Codebase Directory Structure
* **`main.py`** — The primary execution gateway layer. Manages global palette constants, layout sizing variables, and initializes the initial multi-role authentication window.
* **`db_connection.py`** — The secure system connector bridge pipeline that binds Python execution queries directly to the local MySQL server port configuration.
* **`schema.sql`** — The structural database initialization script. Recreates the `hotel_db` schema footprint, establishes primary identifiers, and configures cross-table foreign constraints automatically.
* **`guest.py`** — Handles customer-facing views, reservation records formatting loops, and live inventory state tables.
* **`staff.py`** — Powers the administrative dashboard panels, business KPI counter tracking cards, and department-specific personnel rosters.

### Installation
1. Clone the repository:
   ```bash
   git clone [https://github.com/ghost-1620/hotel-aurora-hms.git](https://github.com/ghost-1620/hotel-aurora-hms.git)
