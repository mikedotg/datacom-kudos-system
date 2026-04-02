# Kudos System — Feature Specification

**Project:** Datacom Internal Employee Portal
**Author:** Mike (Graduate Developer / AI Architect)
**Date:** 2 April 2026
**Status:** Approved

---

## 1. Overview

A "Kudos" feature for the Datacom internal web portal that allows employees to publicly recognise and appreciate their colleagues. Users can select a colleague, write a short message of appreciation, and submit it. All recently submitted kudos are displayed on a public feed on the main dashboard. Administrators can moderate content by hiding or deleting inappropriate messages.

---

## 2. Functional Requirements

### 2.1 User Stories

| ID | Role | User Story | Priority |
|----|------|-----------|----------|
| US-01 | Employee | As an employee, I want to select a colleague from a list so that I can send them a kudos message. | Must Have |
| US-02 | Employee | As an employee, I want to write a short message of appreciation when giving kudos so that I can personalise my recognition. | Must Have |
| US-03 | Employee | As an employee, I want to submit my kudos so that it is saved and shared with the team. | Must Have |
| US-04 | Employee | As an employee, I want to see a public feed of all recently submitted kudos on the main dashboard so that I can celebrate my colleagues' achievements. | Must Have |
| US-05 | Employee | As an employee, I want to see who gave kudos to whom, along with the message and timestamp, so that the recognition feels meaningful. | Must Have |
| US-06 | Administrator | As an administrator, I want to hide inappropriate kudos messages from the public feed so that the platform remains professional and respectful. | Must Have |
| US-07 | Administrator | As an administrator, I want to permanently delete inappropriate kudos messages so that offensive content is fully removed from the system. | Must Have |
| US-08 | Administrator | As an administrator, I want to view all kudos (including hidden ones) in an admin panel so that I can review and moderate content effectively. | Should Have |

### 2.2 Functional Requirements Detail

**FR-01: User Selection**
- The system shall display a dropdown list of all registered employees.
- The sender cannot select themselves as the recipient.

**FR-02: Kudos Message**
- The message field shall accept plain text with a maximum length of 280 characters.
- The message field is required and cannot be empty.

**FR-03: Kudos Submission**
- Upon submission, the system shall record: sender, recipient, message, and timestamp.
- The user shall receive confirmation that their kudos was submitted successfully.

**FR-04: Public Feed**
- The main dashboard shall display the most recent kudos in reverse chronological order.
- Only kudos where `is_visible = true` shall appear on the public feed.
- Each feed item shall display: sender name, recipient name, message, and submission date/time.

**FR-05: Content Moderation**
- Administrators shall be able to toggle the visibility of any kudos (hide/unhide).
- Administrators shall be able to permanently delete any kudos.
- Hidden kudos shall not appear on the public feed but shall remain in the database for audit purposes.
- The admin panel shall display all kudos with their current visibility status.

---

## 3. Non-Functional Requirements

| ID | Requirement |
|----|-------------|
| NFR-01 | The public feed shall load within 2 seconds under normal conditions. |
| NFR-02 | The system shall use a relational database (SQLite for development). |
| NFR-03 | The application shall be built using Python (Flask) for consistency with existing portal infrastructure. |
| NFR-04 | All user inputs shall be sanitised to prevent XSS and SQL injection attacks. |

---

## 4. Technical Design

### 4.1 Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3 / Flask |
| Database | SQLite (development) |
| ORM | SQLAlchemy |
| Frontend | HTML / Jinja2 templates / CSS |
| Server | Flask development server |

### 4.2 Database Schema

#### Table: `users`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique user identifier |
| name | VARCHAR(100) | NOT NULL | Employee display name |
| email | VARCHAR(150) | NOT NULL, UNIQUE | Employee email address |
| is_admin | BOOLEAN | NOT NULL, DEFAULT FALSE | Administrator flag |

#### Table: `kudos`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique kudos identifier |
| sender_id | INTEGER | FOREIGN KEY → users.id, NOT NULL | ID of the employee giving kudos |
| recipient_id | INTEGER | FOREIGN KEY → users.id, NOT NULL | ID of the employee receiving kudos |
| message | VARCHAR(280) | NOT NULL | Appreciation message (max 280 chars) |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Submission timestamp |
| is_visible | BOOLEAN | NOT NULL, DEFAULT TRUE | Visibility flag for moderation (hidden kudos remain in DB for audit) |

**Constraints:**
- `sender_id != recipient_id` (enforced at application level)
- `message` length between 1 and 280 characters (enforced at application level)

### 4.3 API / Route Design

| Method | Route | Description | Access |
|--------|-------|-------------|--------|
| GET | `/` | Main dashboard with public kudos feed | All users |
| GET | `/give` | Form to submit new kudos | All users |
| POST | `/give` | Submit new kudos | All users |
| GET | `/admin` | Admin panel showing all kudos with moderation controls | Admin only |
| POST | `/admin/hide/<id>` | Toggle visibility of a kudos entry | Admin only |
| POST | `/admin/delete/<id>` | Permanently delete a kudos entry | Admin only |

### 4.4 Application Structure

```
datacom-kudos-system/
├── SPECIFICATION.md        # This document
├── app.py                  # Flask application (routes, models, config)
├── seed_data.py            # Script to populate database with sample data
├── requirements.txt        # Python dependencies
├── templates/
│   ├── base.html           # Base layout template
│   ├── dashboard.html      # Public kudos feed
│   ├── give_kudos.html     # Kudos submission form
│   └── admin.html          # Admin moderation panel
└── static/
    └── style.css           # Application styles
```

---

## 5. Specification Review Notes

### Original Request
> "We need a way for people to give kudos to each other."

### Architect's Additions (During Review)
1. **Content Moderation (US-06, US-07, US-08):** The initial request did not consider content moderation. Added administrator ability to hide or delete inappropriate messages, plus an admin panel for reviewing all content.
2. **`is_visible` Field:** Added `is_visible` (BOOLEAN, DEFAULT TRUE) to the kudos table to support soft-delete moderation. Hidden kudos remain in the database for audit purposes rather than being permanently lost.
3. **Input Validation:** Added character limits (280 chars), required field validation, and self-kudos prevention to ensure data quality.
4. **Security:** Added XSS and SQL injection prevention as non-functional requirements.

---

## 6. Approval

**Specification Status:** APPROVED
**Approved By:** Mike (Graduate Developer)
**Date:** 2 April 2026

This specification is ready for implementation. The AI agent shall proceed with building the application according to this design.
