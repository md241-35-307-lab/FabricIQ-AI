# FabricIQ AI

**AI-powered fabric defect inspection and quality analysis.**
An inspector uploads a fabric photo (or uses a live camera), the system finds the defects with a YOLOv8 model, and the inspector confirms, corrects or rejects the result. Every inspection is saved with a visual score, dominant colors and a printable report.

> Course project for **SE-331 Software Engineering Design Capstone Project**, Daffodil International University (Fall 2026). Team **ThreadMind**.

---

## Table of Contents
1. [What it does](#what-it-does)
2. [Screenshots](#screenshots)
3. [How it works](#how-it-works)
4. [AI model](#ai-model)
5. [Tech stack](#tech-stack)
6. [Project structure](#project-structure)
7. [Getting started](#getting-started)
8. [Configuration](#configuration)
9. [Roles and permissions](#roles-and-permissions)
10. [API overview](#api-overview)
11. [Visual score rule](#visual-score-rule)
12. [Requirement coverage](#requirement-coverage)
13. [Known limitations](#known-limitations)
14. [Team](#team)

---

## What it does

- **Detects four defect types:** Hole, Knot, Line and Stain, with a box, a class label and a confidence value for each one.
- **Keeps a person in charge.** The inspector confirms, corrects or rejects the AI result, and can draw a box for a defect that the AI missed.
- **Warns when the AI is unsure.** Detections below 50% confidence get a "low" tag and the inspection is flagged for review.
- **Estimates colors and a score.** Three dominant colors and a visual score from 0 to 100.
- **Stores everything.** Searchable history, dashboard statistics and a printable report (print or save as PDF).
- **Works with a live camera,** including a *Live detect* mode and a *Flip camera* button for phones.
- **Role-based access** for inspector, manager, designer and admin, with admin approval for manager and designer accounts.

## Screenshots

| Login | Register |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Register](docs/screenshots/register.png) |

| Inspection workspace | Live camera |
|---|---|
| ![Workspace](docs/screenshots/workspace.png) | ![Camera](docs/screenshots/camera.png) |

| Manual defect box | History |
|---|---|
| ![Manual box](docs/screenshots/manual-box.png) | ![History](docs/screenshots/history.png) |

| Report | Dashboard |
|---|---|
| ![Report](docs/screenshots/report.png) | ![Dashboard](docs/screenshots/dashboard.png) |

## How it works

```mermaid
flowchart LR
    A["React + Vite app<br/>(browser)"] -- "HTTP + JSON<br/>Bearer token" --> B["FastAPI server"]
    B --> C[("MySQL<br/>users, inspections")]
    B --> D["YOLOv8n model<br/>weights/defects.pt"]
    B --> E["Color module<br/>OpenCV k-means"]
    B --> F["uploads/<br/>image files"]
```

1. The inspector uploads an image or captures it with the camera.
2. The server checks the login token and role, validates the file (JPG or PNG, up to 5 MB) and saves it.
3. The YOLO model detects defects and OpenCV estimates the dominant colors.
4. The result is stored as a **pending** inspection and shown with boxes, confidence and a score.
5. The inspector reviews it. The final record is **confirmed**, **corrected** or **rejected**, and the score is recalculated from the accepted defects.

## AI model

| Item | Value |
|---|---|
| Model | YOLOv8n (Ultralytics), transfer learning from pretrained weights |
| Classes | Hole, Knot, Line, Stain |
| Dataset | Roboflow "Fabric Defect Detection V2": 2,417 training and 331 validation images |
| Training | Google Colab, Tesla T4 GPU, 50 epochs, image size 640, batch size 16 |
| Weights file | `backend/weights/defects.pt` |
| Detection settings | image size 640, minimum confidence 0.25, review warning below 0.5 |

**Validation results (331 images)**

| Class | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| All | 0.865 | 0.805 | 0.874 | 0.584 |
| Hole | 0.885 | 0.877 | 0.915 | 0.734 |
| Knot | 0.827 | 0.776 | 0.815 | 0.475 |
| Line | 0.868 | 0.702 | 0.849 | 0.540 |
| Stain | 0.880 | 0.867 | 0.918 | 0.586 |

If the weights or the `ultralytics` package are missing, the app still runs. It tells the inspector that no model is loaded, and defects can be drawn by hand.

## Tech stack

| Part | Technology |
|---|---|
| Frontend | React 18, Vite |
| Backend | Python, FastAPI, SQLAlchemy |
| Database | MySQL (PyMySQL driver) |
| AI | YOLOv8n, Ultralytics, PyTorch |
| Image processing | OpenCV, Pillow, NumPy |
| Security | JWT (PyJWT), bcrypt |
| Tools | Git and GitHub, Google Colab, MySQL Workbench |

## Project structure

```
FabricIQ-AI/
├── backend/
│   ├── main.py              # app, CORS, routers, static uploads
│   ├── database.py          # database connection
│   ├── models.py            # users and inspections tables
│   ├── auth.py              # password hashing, JWT, role checks
│   ├── ai.py                # YOLO detection, score rule, low-confidence check
│   ├── color.py             # dominant colors (OpenCV k-means)
│   ├── create_admin.py      # creates the first admin account
│   ├── routers/
│   │   ├── auth_routes.py   # register and login
│   │   ├── inspections.py   # analyze, predict, review, history, stats, report, delete
│   │   └── admin.py         # user management
│   ├── weights/defects.pt   # trained model
│   ├── uploads/             # saved fabric images
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── vite.config.js       # dev server and proxy to the backend
│   ├── vite.config.https.js # HTTPS dev server for the phone camera
│   └── src/
│       ├── main.jsx
│       ├── App.jsx          # app shell, router, pages
│       ├── ui.jsx           # reusable components
│       ├── icons.jsx
│       ├── api.js           # fetch helper with token
│       └── styles.css       # design tokens, light and dark mode
├── docs/screenshots/        # images used in this README
└── project reports/         # proposal and SRS
```

## Getting started

**You need:** Python 3.10 or newer, Node.js with npm, and MySQL Server.

**1. Clone the project**
```bash
git clone https://github.com/md241-35-307-lab/FabricIQ-AI.git
cd FabricIQ-AI
```

**2. Create the database** (in the MySQL client)
```sql
CREATE DATABASE fabriciq CHARACTER SET utf8mb4;
```

**3. Start the backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Windows: copy .env.example .env
```
Open `.env` and set `DATABASE_URL` and a long random `JWT_SECRET` (see [Configuration](#configuration)). Then run:
```bash
uvicorn main:app --reload
```
The tables are created on the first start. API docs: http://localhost:8000/docs

**4. Create the first admin** (second terminal, same folder, venv active)
```bash
python create_admin.py
```

**5. Start the frontend**
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

**6. Test the camera on a phone (optional).** Browsers only allow the camera on HTTPS pages. Run `npm run dev:phone`, then open the network address that Vite prints on your phone.

**First use**
1. Register as an inspector and log in.
2. Register a manager or designer, log in as admin, and approve the account on the **Users** page.
3. Upload a fabric image in the **Workspace**, review the result and save it.

## Configuration

Settings are read from `backend/.env`.

| Variable | Meaning | Default |
|---|---|---|
| `DATABASE_URL` | MySQL connection string, for example `mysql+pymysql://user:password@localhost:3306/fabriciq` | none (required) |
| `JWT_SECRET` | Secret used to sign login tokens. Use a long random value. | none (required) |
| `JWT_EXPIRE_MINUTES` | How long a login stays valid | `120` |
| `YOLO_WEIGHTS` | Path of the model file | `weights/defects.pt` |
| `LOW_CONF` | Detections below this value are flagged for human review (0 to 1) | `0.5` |

Never commit your real `.env` file. It is already listed in `.gitignore`.

## Roles and permissions

| Role | How to get it | Pages | Data they see | Main actions |
|---|---|---|---|---|
| Inspector | Register (active at once) | Workspace, History, Dashboard | Own inspections | Upload or capture, review, draw boxes, edit and delete own records |
| Manager | Register, then admin approval | Dashboard, History | All inspections | Read-only statistics and reports |
| Designer | Register, then admin approval | Fabric gallery, Dashboard | Confirmed and corrected inspections | Read-only browsing of reviewed fabrics |
| Admin | Created with `create_admin.py` | Dashboard, History, Users | All inspections | Approve, disable and re-role users; delete any inspection |

## API overview

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/auth/register` | Create an account | Public |
| POST | `/auth/login` | Log in and get a token | Public |
| POST | `/inspections/analyze` | Upload an image, detect defects, save a pending inspection | Inspector |
| POST | `/inspections/predict` | Detect on a camera frame (nothing saved) | Inspector |
| PUT | `/inspections/{id}/review` | Confirm, correct or reject | Inspector (owner) |
| GET | `/inspections` | History for the role (latest 200) | Logged in |
| GET | `/inspections/classes` | Defect class names | Logged in |
| GET | `/inspections/stats` | Dashboard statistics | Logged in |
| GET | `/inspections/{id}/report` | Report data of a reviewed inspection | Logged in |
| DELETE | `/inspections/{id}` | Delete an inspection | Inspector (own), Admin |
| GET | `/admin/users` | List users | Admin |
| PATCH | `/admin/users/{id}` | Change role or status | Admin |

Full interactive documentation is at `/docs` while the backend is running.

## Visual score rule

Start at 100 and subtract 10 points for each defect (minimum 0).

- **AI result (before review):** each defect counts 10 × its confidence.
- **After the inspector confirms or corrects:** every remaining defect counts the full 10, because a person accepted it. Manually drawn defects count too.
- **Rejected inspection:** keeps the AI score for reference but is left out of the average and the defect counts.

The score is a quick estimate to help sort fabric. It is not a certified textile quality measurement.

## Requirement coverage

Numbers follow the approved SRS. FR-13 to FR-16 were added during development.

| FR | Feature | Where |
|---|---|---|
| FR-01, FR-02 | Login and roles | `backend/auth.py`, `routers/auth_routes.py`, `routers/admin.py` |
| FR-03 | Image input | Workspace page, `POST /inspections/analyze` |
| FR-04, FR-05 | Detection, boxes and confidence | `backend/ai.py`, `weights/defects.pt` |
| FR-06 | Dominant colors | `backend/color.py` |
| FR-07 | Visual score | `backend/ai.py` |
| FR-08 | Confirm, correct, reject | `PUT /inspections/{id}/review` |
| FR-09 | History | `GET /inspections`, History page |
| FR-10 | Report | `GET /inspections/{id}/report`, Report sheet |
| FR-11 | Confidence warning | `LOW_CONF` setting, `ai.py`, Workspace page |
| FR-12 | Statistics | `GET /inspections/stats`, Dashboard page |
| FR-13 | Manual defect box | Workspace page, `ui.jsx` (drawing layer) |
| FR-14 | Live camera detection | Camera component, `POST /inspections/predict` |
| FR-15 | User management | `routers/admin.py`, Users page |
| FR-16 | Edit and delete inspections | History page, `DELETE /inspections/{id}` |

## Known limitations

- The model knows only four defect classes and can miss thin lines. Always check the result.
- Detections are stored as JSON inside the inspection row, not in a separate table.
- Saved images are served without login.
- There are no automated tests yet.

## Team

| Name | ID | Main work |
|---|---|---|
| Md. Yasin (MD Yasin Arafat) | 241-35-307 | Model training and evaluation, backend integration of the model, roles and admin approval, manual defect box, live camera |
| Sumaiya Akter Sumi | 241-35-218 | First backend and frontend, authentication, inspection API, database models, Modern UI Design |
| Md. Sajjad Hossain Nahid | 241-35-241 | Color estimation, Reject AI result, report page, configurable confidence threshold, confirmed-only statistics |

Course teacher: Rahat Uddin Azad, Lecturer.
