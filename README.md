# GeoQuest

![Flask](https://img.shields.io/badge/Flask-000000.svg?style=flat-square&logo=Flask&logoColor=white)  ![JSON](https://img.shields.io/badge/JSON-000000.svg?style=flat-square&logo=JSON&logoColor=white)  ![npm](https://img.shields.io/badge/npm-CB3837.svg?style=flat-square&logo=npm&logoColor=white)  ![.ENV](https://img.shields.io/badge/.ENV-ECD53F.svg?style=flat-square&logo=dotenv&logoColor=black)  ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E.svg?style=flat-square&logo=JavaScript&logoColor=black)  ![Leaflet](https://img.shields.io/badge/Leaflet-199900.svg?style=flat-square&logo=Leaflet&logoColor=white)  ![React](https://img.shields.io/badge/React-61DAFB.svg?style=flat-square&logo=React&logoColor=black)  ![Docker](https://img.shields.io/badge/Docker-2496ED.svg?style=flat-square&logo=Docker&logoColor=white)  ![Python](https://img.shields.io/badge/Python-3776AB.svg?style=flat-square&logo=Python&logoColor=white)  ![Axios](https://img.shields.io/badge/Axios-5A29E4.svg?style=flat-square&logo=Axios&logoColor=white)  ![CSS](https://img.shields.io/badge/CSS-663399.svg?style=flat-square&logo=CSS&logoColor=white)

## Overview

GeoQuest is a full-stack geospatial web application. A React frontend communicates with a Flask backend API, which persists data in a PostGIS-enabled PostgreSQL database. Nginx acts as a reverse proxy, and the entire stack is containerised with Docker Compose.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Contributing](#contributing)
- [License](#license)

---

## Features

|      | Component         | Details                                                                                                                                                                                                                                          |
| :--- | :---------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ⚙️  | **Architecture**  | <ul><li>Full-stack, **3-tier architecture**: React frontend, Flask backend, PostgreSQL + PostGIS database</li><li>Client-server separation under `client/` and `server/` directories</li><li>Nginx reverse proxy serving the React SPA and routing API calls</li><li>Containerized via `docker-compose.yml` with named services: `frontend`, `backend`, `db`</li></ul> |
| 🔩 | **Code Quality**  | <ul><li>`.prettierrc` enforces consistent JS/JSX code formatting across the frontend</li><li>Python dependencies pinned in `requirements.txt` for reproducible builds</li><li>`package-lock.json` locks exact Node.js dependency tree</li><li>Environment variables externalized via `.env` files in both `client/` and `server/`</li></ul> |
| 📄 | **Documentation** | <ul><li>Docker setup documented across `docker-compose.yml`, `client/Dockerfile`, and `server/Dockerfile`</li><li>Environment configuration documented via `client/.env` and `server/.env` templates</li><li>`nginx.conf` documents proxy routing rules</li><li>Open-source `LICENSE` file included</li></ul> |
| 🔌 | **Integrations**  | <ul><li>**Leaflet** + `react-leaflet` for interactive geospatial map rendering</li><li>**Axios** for HTTP client communication between React and Flask API</li><li>`react-router-dom` for client-side SPA routing</li><li>**GeoAlchemy2** + **Shapely** for spatial data handling in the backend</li><li>**PostGIS**-enabled PostgreSQL via `psycopg2-binary`</li></ul> |
| 🧩 | **Modularity**    | <ul><li>Clear separation: `client/` (React SPA) vs `server/` (Flask API)</li><li>Flask structured with **Flask-SQLAlchemy** ORM for data layer abstraction</li><li>**Flask-CORS** decouples cross-origin policy from business logic</li><li>Nginx acts as an independent, swappable reverse proxy layer</li></ul> |

---

## Project Structure

```
└── geoquest/
    ├── client
    │   ├── .env
    │   ├── .prettierrc
    │   ├── Dockerfile
    │   ├── nginx.conf
    ├── docker-compose.yml
    ├── LICENSE
    ├── README.md
    └── server
        ├── .env
        ├── app.py
        ├── Dockerfile
        ├── extensions.py
        ├── init_db.py
        ├── models.py
        ├── requirements.txt
        └── routes
```

---

## Getting Started

### Prerequisites

- Python 3.10+ / Node.js 18+ *(depending on the stack above)*

### Installation

```sh
git clone https://github.com/IlluzyonistCode/GeoQuest
cd GeoQuest
docker-compose up --build
```

### Usage

```sh
docker-compose up --build
```

---

## Contributing

- [Report Issues](https://github.com/IlluzyonistCode/GeoQuest/issues)
- [Submit Pull Requests](https://github.com/IlluzyonistCode/GeoQuest/pulls)
- [Discussions](https://github.com/IlluzyonistCode/GeoQuest/discussions)

---

## License

Distributed under the [AGPL-3.0](LICENSE) license.
