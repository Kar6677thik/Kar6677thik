<p align="center">
  <img src="./assets/profile-header.svg" width="100%" alt="Karthik Reddy Surkanti - Backend, Platform and AI Infrastructure Engineer, open to SDE roles in 2027" />
</p>

<p align="center">
  <a href="https://karthiksurkanti.in"><img alt="Website" src="https://img.shields.io/badge/Website-karthiksurkanti.in-161616?style=for-the-badge&logo=googlechrome&logoColor=white"></a>
  <a href="https://www.linkedin.com/in/karthik-surkanti-025704291/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-Karthik%20Reddy-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white"></a>
  <a href="mailto:surkantikarthik77@gmail.com"><img alt="Email" src="https://img.shields.io/badge/Email-surkantikarthik77-EA4335?style=for-the-badge&logo=gmail&logoColor=white"></a>
</p>

## Hi, I am Karthik

I am a final-year Computer Science (AI & ML) student at the Institute of Aeronautical Engineering, Hyderabad, graduating in April 2027. Most recently I was an **AI Developer Intern at ABB's AI Centre** (July to October 2026), where I shipped C#/.NET and Angular features for an industrial alarm-intelligence platform running on Kubernetes in Azure.

I build backend and platform systems, then measure them. That means reproducing a real failure, fixing it, and reporting the numbers with the setup that produced them. I run my own k3s home server with a small platform on top of it, and that is where most of my projects live.

> **Looking for:** backend, platform or AI-infrastructure SDE internships (from January 2027) and new-grad SDE roles (2027). Remote, Hyderabad or Bengaluru.

<table>
  <tr>
    <td><b>1st / 1,600+ teams</b><br>ABB Accelerator Student Hackathon 2026</td>
    <td><b>ABB AI Centre</b><br>AI Developer Intern, Jul to Oct 2026</td>
    <td><b>10+ live services</b><br>On a k3s platform I built and run</td>
    <td><b>Top 3%</b><br>Ranked 8 / 270, GPA 8.98 / 10</td>
  </tr>
</table>

## Featured Builds

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Orbit</h3>
      <p>My self-hosted platform on k3s: a least-privilege Kubernetes console, an app catalog enforced by ValidatingAdmissionPolicy with digest-pinned releases, default-deny NetworkPolicies, monitoring and encrypted off-host backup. It includes an OAuth 2.1 server on OpenIddict (PKCE, custom RFC 8693 token exchange) and an MCP gateway that puts 110+ tools from 4 apps behind one sign-in.</p>
      <p><b>Result:</b> on a 30-task eval, curated toolsets plus discovery matched full-catalog first-tool accuracy (29/30) using 39% of the context</p>
      <p><code>.NET 10</code> <code>OpenIddict</code> <code>TypeScript</code> <code>k3s</code> <code>MCP</code></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/Kar6677thik/ThreatLock">ThreatLock</a></h3>
      <p>Automatic response to stolen sessions. Five detectors (Tor exits, impossible travel, scraping, session hijack, new-device export) and per-organisation versioned policies decide when to revoke an attacker's sessions. Crash-safe responder built on leased jobs.</p>
      <p><b>Result:</b> revokes attacker sessions in p95 199 ms across 200 simulated attacks; VPN users wrongly signed out cut from 499/500 to 0 at 100% attack recall</p>
      <p><code>.NET 10</code> <code>React</code> <code>PostgreSQL</code> <code>Redis Streams</code></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/Kar6677thik/CounterShift">CounterShift</a></h3>
      <p>Time-windowed fraud counters ("more than 5 failed payments on this card in 10 minutes?") that migrate their own storage from PostgreSQL to Redis under live load, using dual writes, shadow reads and hashed split rollouts.</p>
      <p><b>Result:</b> 371,832 requests at 600 req/s with 0 failed during the migration; atomic upserts kept 50,000/50,000 increments where read-modify-write lost 97.9%</p>
      <p><code>ASP.NET Core</code> <code>PostgreSQL</code> <code>Redis</code> <code>OpenTelemetry</code></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/Kar6677thik/noisecut">NoiseCut</a></h3>
      <p>Real-time business alerting for food-delivery order events, a learning-scale rebuild of the problem behind Swiggy's Klaxon. Event-time watermarks and atomic state-plus-offset checkpoints keep alerts correct through crashes and late events.</p>
      <p><b>Result:</b> 21/21 incidents detected with 0 duplicate alerts across 20 forced crashes; an 8-restaurant alert storm collapsed from 1,164 notifications to 4</p>
      <p><code>.NET 10</code> <code>Redpanda (Kafka)</code> <code>PostgreSQL</code> <code>k3s</code></p>
    </td>
  </tr>
</table>

### Building now

- **[Cachet](https://github.com/Kar6677thik/cachet)**: a KV-cache-aware router for LLM inference replicas. It sends each request to the replica most likely to already hold its prompt prefix in cache, while keeping queues balanced across replicas of unequal speed. Inspired by Google's GKE Inference Gateway. Written in Python, running on my k3s server.
- **Next:** a two-stage neural search stack, with embedding retrieval and hard-negative mining followed by a reranker serving engine that I optimise one technique at a time.

### More on GitHub

| Project | What it is |
| --- | --- |
| [Flux](https://github.com/Kar6677thik/Flux) | Multi-tenant API gateway and rate limiter on ASP.NET Core and YARP, with a token bucket shared across instances through one atomic Redis Lua script |
| [faultline](https://github.com/Kar6677thik/faultline) | Adversarial testing platform that finds how backend services break under real-world failures |
| [Kiln](https://github.com/Kar6677thik/Kiln) | A small gunicorn/Celery-style server: a master process supervising workers that pull jobs from a queue |
| [Cartographer](https://github.com/Kar6677thik/Cartographer) | Static analysis for Python repositories: import cycles, startup cost, typing health, risky patterns, CI supply-chain exposure |
| [Slate](https://github.com/Kar6677thik/slate.lib), [Sprawl](https://github.com/Kar6677thik/Sprawl), [Socrates](https://github.com/Kar6677thik/socrates), [Hey Ann](https://github.com/Kar6677thik/Hey_Ann) | The apps that run on Orbit: a Markdown library, infinite canvases, a spaced-repetition quiz platform and a Kanban board, each with an MCP server |
| [ConfidenceOS](https://github.com/Kar6677thik/ConfidenceOS) | Trust-aware industrial HMI with explainable sensor-confidence scores. Winner of the ABB Accelerator Student Hackathon 2026 (team of 3) |
| [Veritas](https://github.com/Kar6677thik/Veritas) | Multi-agent pipeline that audits research papers for reproducibility and statistical validity. Runner-up, TechSprint 2026 |
| [DELPHI](https://github.com/Kar6677thik/DELPHI) | Proof of concept for behavioural fraud intelligence that ranks fraud hypotheses from session evidence |

## Tech I Work With

<p align="center">
  <img src="https://skillicons.dev/icons?i=cs,dotnet,python,ts,cpp,angular,react,fastapi,postgres,redis,kafka,docker,kubernetes,azure,aws,prometheus,grafana,githubactions,linux,git&perline=10" alt="C#, .NET, Python, TypeScript, C++, Angular, React, FastAPI, PostgreSQL, Redis, Kafka, Docker, Kubernetes, Azure, AWS, Prometheus, Grafana, GitHub Actions, Linux and Git" />
</p>

| Area | Tools |
| --- | --- |
| **Languages** | C#, Python, TypeScript, SQL, C++, Java |
| **Backend & data** | ASP.NET Core, YARP, FastAPI, PostgreSQL, Redis (Streams, Lua), Kafka / Redpanda, OAuth 2.1 / OIDC |
| **Platform & DevOps** | Kubernetes, k3s, Docker, Azure, GitHub Actions, OpenTelemetry, Prometheus, Grafana, k6, Tailscale |
| **AI & agents** | Model Context Protocol (servers and gateway), LLM tool use, LLM serving, Google ADK, scikit-learn, XGBoost |
| **Frontend** | Angular, React, Playwright |

## Recognition

<p>
  <img alt="ABB Hackathon Winner" src="https://img.shields.io/badge/ABB%20Accelerator-Winner%202026-FF000F?style=for-the-badge">
  <img alt="TechSprint Runner Up" src="https://img.shields.io/badge/TechSprint-Runner--Up%202026-4285F4?style=for-the-badge">
  <img alt="AIESEC Runner Up" src="https://img.shields.io/badge/AIESEC%20Youth%20Speak-Runner--Up%202025-037EF3?style=for-the-badge">
</p>

<p>
  <img alt="AWS Academy Cloud Foundations" src="https://img.shields.io/badge/AWS%20Academy-Cloud%20Foundations-FF9900?style=flat-square&logo=amazonwebservices&logoColor=white">
  <img alt="Databricks Generative AI Fundamentals" src="https://img.shields.io/badge/Databricks-Generative%20AI%20Fundamentals-FF3621?style=flat-square&logo=databricks&logoColor=white">
  <img alt="NVIDIA LLM Prompt Engineering" src="https://img.shields.io/badge/NVIDIA-LLM%20Prompt%20Engineering-76B900?style=flat-square&logo=nvidia&logoColor=white">
</p>

## How I Work

- **Reproduce, then fix.** Each project starts from a real failure mode (lost writes, deadlocks, alert storms, revocation lag) and shows it happening before the fix.
- **Numbers with context.** Every result names its baseline, its load and the hardware it ran on. Local benchmarks are labelled as local benchmarks.
- **Run what I build.** My services are deployed to my own k3s cluster with digest-pinned images, network policies, monitoring and backups.

<p align="center">
  <b>Happy to talk about backend systems, platforms, LLM infrastructure or hackathons.</b>
  <br>
  <a href="https://karthiksurkanti.in">Website</a>
  &nbsp;|&nbsp;
  <a href="https://www.linkedin.com/in/karthik-surkanti-025704291/">LinkedIn</a>
  &nbsp;|&nbsp;
  <a href="mailto:surkantikarthik77@gmail.com">Email</a>
</p>
