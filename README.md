# Cloud Computing Course Repository

**Students:** Barbara Aberzon 
**Institution:** Reichman University
**Year:** 3rd Year

---

## Overview

This repository contains all assignments for the Cloud Computing course. The course covers modern cloud infrastructure technologies including Docker containerization, microservices architecture, Kubernetes orchestration, and CI/CD pipelines.

---

## Repository Structure

```
cloud-computing/
├── assignment1/                 # Docker & REST API
├── assigmnent2/                 # Docker Compose & Multi-Service
├── assignment3/                 # Kubernetes Orchestration
├── assignment4/                 # Microservices with Testing
```

---

## Assignments

### Assignment 1: Docker & Pet Store REST API

**Topics:** Docker containerization, REST API development, Flask, External API integration

**Description:**
Build a containerized REST API for managing pets and pet types. The application fetches animal data from the NINJA API and provides CRUD operations for pet management.

**Key Features:**
- Flask-based REST API running in Docker container
- Integration with external NINJA API for animal data
- Pet type management (taxonomy, attributes, lifespan)
- Individual pet management (name, birthdate, pictures)
- Image download and storage functionality

**Endpoints:**
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/pet-types` | List or create pet types |
| GET/DELETE | `/pet-types/<id>` | Get or delete a pet type |
| GET/POST | `/pet-types/<id>/pets` | List or add pets by type |
| GET/PUT/DELETE | `/pet-types/<id>/pets/<name>` | Manage individual pets |
| GET | `/pictures/<filename>` | Retrieve pet images |

**Tech Stack:** Python, Flask, Docker, NINJA API

**Run:**
```bash
cd assignment1
docker build -t pet-store .
docker run -p 5001:5001 -e NINJA_API_KEY=<your-key> pet-store
```

---

### Assignment 2: Docker Compose & Multi-Service Architecture

**Topics:** Docker Compose, microservices, load balancing, NGINX reverse proxy, MongoDB

**Description:**
Extend Assignment 1 into a multi-service architecture using Docker Compose. The system includes multiple instances of pet store services, order management services, MongoDB for persistence, and NGINX for load balancing.

**Architecture:**
```
                    ┌─────────────┐
                    │    NGINX    │ (Port 80)
                    │   Reverse   │
                    │    Proxy    │
                    └──────┬──────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
    │Pet Store│       │Pet Store│       │Pet Order│
    │    1    │       │    2    │       │ Service │
    │ (5001)  │       │ (5002)  │       │ (5003)  │
    └────┬────┘       └────┬────┘       └────┬────┘
         │                 │                 │
         └─────────────────┼─────────────────┘
                           │
                    ┌──────▼──────┐
                    │   MongoDB   │
                    │   (27017)   │
                    └─────────────┘
```

**Services:**
- **Pet Store 1 & 2:** Independent stores with unique identifiers
- **Pet Order Service:** Handles transactions across both stores
- **MongoDB:** Shared database with persistent volumes
- **NGINX:** Entry point with load balancing

**Tech Stack:** Python, Flask, Docker Compose, MongoDB, NGINX

**Run:**
```bash
cd assigmnent2
docker-compose up --build
```

---

### Assignment 3: Kubernetes Container Orchestration

**Topics:** Kubernetes, KIND, Deployments, Services, Namespaces, PersistentVolumes, ConfigMaps, Secrets

**Description:**
Migrate the multi-service architecture to Kubernetes. Deploy and manage containerized applications using Kubernetes resources including deployments, services, persistent storage, and secrets management.

**Tasks:**
1. **Sample App:** Deploy a basic Kubernetes application using KIND
2. **Multi-Service App:** Full pet store system on Kubernetes

**Kubernetes Resources:**
- **Namespace:** Isolated environment for all resources
- **Deployments:** Pet Store (2), Pet Order (2), MongoDB, NGINX
- **Services:** ClusterIP for internal, LoadBalancer for external access
- **PersistentVolume/Claim:** Data persistence for MongoDB
- **Secrets:** Secure storage for API keys
- **ConfigMaps:** NGINX configuration

**Prerequisites:**
- Docker
- KIND (Kubernetes in Docker) v0.30.0
- kubectl

**Run:**
```bash
cd assignment3/cloud-computing-k8s-assignment

# Create KIND cluster
kind create cluster --config kind-config.yaml

# Deploy multi-service app
kubectl apply -f multi-service-app/namespace.yaml
kubectl apply -f multi-service-app/database/
kubectl apply -f multi-service-app/pet-store/
kubectl apply -f multi-service-app/pet-order/
kubectl apply -f multi-service-app/nginx/

# Test deployment
./test-submission.sh
```

---

### Assignment 4: Microservices with Testing & CI/CD

**Topics:** Advanced microservices, automated testing, CI/CD pipelines, GitHub Actions

**Description:**
Advanced implementation of the pet store microservices with comprehensive testing and continuous integration/deployment pipelines.

**Key Features:**
- Complete microservices implementation
- Automated test suite (`tests/assn4_tests.py`)
- GitHub Actions CI/CD workflows
- Separate Dockerfiles per service

**Tech Stack:** Python, Flask, MongoDB, Docker, pytest, GitHub Actions

**Run:**
```bash
cd assignment4

# Build containers
docker build -f Dockerfile.pet-store -t pet-store .
docker build -f Dockerfile.pet-order -t pet-order .

# Run tests
pytest tests/assn4_tests.py
```

---

## Technologies Used

| Category | Technologies |
|----------|-------------|
| **Language** | Python 3.11 |
| **Framework** | Flask |
| **Containerization** | Docker, Docker Compose |
| **Orchestration** | Kubernetes (KIND) |
| **Database** | MongoDB |
| **Reverse Proxy** | NGINX |
| **Testing** | pytest |
| **CI/CD** | GitHub Actions |
| **External API** | NINJA API |

---

## Course Progression

```
Assignment 1          Assignment 2          Assignment 3          Assignment 4
     │                     │                     │                     │
     ▼                     ▼                     ▼                     ▼
┌─────────┐          ┌───────────┐         ┌────────────┐        ┌──────────┐
│ Docker  │    →     │  Docker   │    →    │ Kubernetes │   →    │  CI/CD   │
│ Basics  │          │  Compose  │         │    K8s     │        │ Testing  │
└─────────┘          └───────────┘         └────────────┘        └──────────┘
```

---

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd cloud-computing
   ```

2. **Set up environment variables:**
   ```bash
   export NINJA_API_KEY=<your-ninja-api-key>
   ```

3. **Choose an assignment and follow its specific instructions above**

---

## Quiz Materials

The `quiz/` directory contains practice exams and study materials for course assessments.

---

## License

This repository is for educational purposes as part of the Cloud Computing course at Reichman University.
