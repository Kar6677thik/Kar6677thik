<a href="https://karthiksurkanti.in"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg"><img width="100%" src="./assets/header-light.svg" alt="Karthik Reddy Surkanti. Backend, platform and AI infrastructure engineer, Hyderabad. Open to SDE roles in 2027."></picture></a>

I build backend and platform systems and measure them: reproduce a real failure, fix it, and publish the numbers along with the setup that produced them. Several of my projects are built for a single-node k3s server at home, behind a small platform I wrote for it. From July to October 2026 I was an AI Developer Intern at ABB's AI Centre, working on the data pipeline, backend and deployment of a greenfield alarm-intelligence platform (C#/.NET, Angular, Kubernetes on Azure).

**Looking for** backend, platform or AI-infrastructure SDE internships from January 2027, and new-grad roles. Remote, Hyderabad or Bengaluru.

### Selected work

<a href="https://github.com/Kar6677thik/cachet"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/project-01-cachet-dark.svg"><img width="100%" src="./assets/project-01-cachet-light.svg" alt="Cachet: load balancer for LLM inference that estimates which replica holds each prompt's prefix in KV cache. p95 time to first token 56–80% lower than round-robin at 0.8–1.1× saturation, and 27–29% lower than least-requests. At 3× overload, admission control rejected 36% with a 429 instead of 61% timing out, and served 2.5× as many."></picture></a>

<a href="https://karthiksurkanti.in"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/project-02-orbit-dark.svg"><img width="100%" src="./assets/project-02-orbit-light.svg" alt="Orbit: self-hosted k3s platform with an OAuth 2.1 server and an MCP gateway federating 110+ tools. 10+ services; 29/30 first-tool accuracy at 39% of the tool-list tokens."></picture></a>

<a href="https://github.com/Kar6677thik/ThreatLock"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/project-03-threatlock-dark.svg"><img width="100%" src="./assets/project-03-threatlock-light.svg" alt="ThreatLock: account-takeover detection and response. p95 199 ms to revoke attacker sessions; VPN users wrongly signed out cut from 499/500 to 0."></picture></a>

<a href="https://github.com/Kar6677thik/CounterShift"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/project-04-countershift-dark.svg"><img width="100%" src="./assets/project-04-countershift-light.svg" alt="CounterShift: fraud counters with a PostgreSQL-to-Redis migration under load. 0 failed of 371,832 requests."></picture></a>

### Other projects

| Project | What it is |
| --- | --- |
| [NoiseCut](https://github.com/Kar6677thik/noisecut) | Real-time alerting on a Kafka-compatible stream. An 8-restaurant alert storm went from 1,164 notifications to 4, and 20 forced crashes produced 0 duplicate alerts |
| [Sift](https://github.com/Kar6677thik/sift) | Two-stage neural product search over 482k Amazon products (ESCI), with a paired significance test behind every quality claim. Serving optimisations gave the reranker 4.17× throughput with quality unchanged, and truncating item text made it 2.77× faster with no significant loss in NDCG@10 |
| [Flux](https://github.com/Kar6677thik/Flux) | Multi-tenant API gateway and rate limiter on ASP.NET Core and YARP. One atomic Redis Lua script keeps three instances within 0.3% of each merchant's limit |
| [faultline](https://github.com/Kar6677thik/faultline) | Tests whether backend business rules survive retries, network faults and restarts, checked against database state rather than HTTP status |
| [Kiln](https://github.com/Kar6677thik/Kiln) | A small gunicorn/Celery-style pre-fork job server, built to reproduce and measure Python runtime incidents |
| [Slate](https://github.com/Kar6677thik/slate.lib), [Sprawl](https://github.com/Kar6677thik/Sprawl), [Socrates](https://github.com/Kar6677thik/socrates), [Hey Ann](https://github.com/Kar6677thik/Hey_Ann) | Apps built for Orbit: a Markdown library with Windows and Android clients, infinite canvases, spaced-repetition quizzes and a Kanban board, each with an MCP server |

### Stack

| Area | Tools |
| --- | --- |
| **Languages** | C#, Python, TypeScript, SQL |
| **Backend and data** | ASP.NET Core, YARP, FastAPI, Hono, PostgreSQL, Redis (Streams, Lua), Kafka / Redpanda, OAuth 2.1 / OIDC |
| **Platform** | Kubernetes, k3s, Docker, Linux, Azure, GitHub Actions, OpenTelemetry, Prometheus, Grafana, k6 |
| **ML and inference** | vLLM, llama.cpp, Hugging Face tokenizers, PyTorch, FAISS, ONNX Runtime, Optuna, scikit-learn, XGBoost |
| **Agents** | Model Context Protocol (servers and gateway), LLM tool use, Google ADK |
| **Frontend** | Angular, React, Playwright |

### Achievements

- **Winner**, ABB Accelerator Student Hackathon 2026: [1st of 1,600+ teams and 14,000+ registrants](https://www.linkedin.com/feed/update/urn:li:activity:7485876873726521344/) with [ConfidenceOS](https://github.com/Kar6677thik/ConfidenceOS) (team of 3)
- **Runner-up**, TechSprint Hackathon 2026 (GDG and TensorFlow User Group) with [Veritas](https://github.com/Kar6677thik/Veritas), a multi-agent paper-audit pipeline
- **Open source**, PRs under review: Apache Airflow [#78345](https://github.com/apache/airflow/pull/78345) (Spark-on-Kubernetes XCom fix) and Manim [#5209](https://github.com/ManimCommunity/manim/pull/5209), [#5210](https://github.com/ManimCommunity/manim/pull/5210) (`Text` and `Table` fixes)
- B.Tech CSE (AI & ML) at IARE: GPA 8.98 / 10, rank 8 of 270

---

[karthiksurkanti.in](https://karthiksurkanti.in) · [LinkedIn](https://www.linkedin.com/in/karthik-surkanti-025704291/) · [surkantikarthik77@gmail.com](mailto:surkantikarthik77@gmail.com)
