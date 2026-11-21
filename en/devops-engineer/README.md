# devops-engineer

A universal skill for an AI agent performing operations engineering, infrastructure automation, delivery security, and system reliability tasks (DevOps / DevSecOps / SRE).

## Why You Need This Skill

Without a specialized skill, an AI agent solving infrastructure tasks often proposes quick solutions that are dangerous in production: executing blocking database changes on live traffic, leaving passwords in the build history, suggesting temporary server settings that reset after the first reboot, or pushing a migration to another cloud instead of solving the problem on the project's current stack.

The `devops-engineer` skill instills engineering discipline, a safe release rollout workflow, and a systematic approach to diagnosing failures across any infrastructure.

---

## What an Agent Can Do with This Skill

The skill covers three core areas of work:

### 1. Core Foundations
- **Operating System Administration:** configuring, diagnosing, and hardening Linux and Windows Server hosts, managing processes, memory, disks, access permissions, and domain infrastructure.
- **Computer Networking:** designing address spaces and subnets, configuring routing, firewalls, tunnels, and DNS, and troubleshooting network failures.
- **Database Administration:** tuning performance, replication, high availability, and scaling for relational and non-relational DBMSs, running zero-downtime migrations, and organizing backups.
- **Version Control Systems:** establishing team Git workflows, branch protection, finding problematic changes, and safely recovering history.

### 2. Automation and Delivery Tools
- **Scripting and Tooling Development:** automating routine operations in Bash/Shell and building advanced utilities, plugins, and controllers in Python and Go.
- **Continuous Integration and Delivery (CI/CD and GitOps):** building pipelines for building, testing, and safely rolling out releases with instant rollback capability.
- **Containerization and Orchestration:** optimizing Docker images, configuring Docker Compose environments, and deploying and maintaining Kubernetes clusters and Helm chart templates.
- **Infrastructure as Code and Configuration Management:** declaratively defining servers, networks, and services to eliminate manual edits and configuration drift across environments.
- **Observability:** setting up metrics collection, clear dashboards, centralized logging, and distributed request tracing across services.
- **Web Servers, Load Balancing, and Clouds:** configuring reverse proxying and traffic distribution, and working with global, regional, and private cloud platforms.

### 3. Security and Reliability (DevSecOps and SRE)
- **Secrets Management:** securely storing and delivering passwords, tokens, and certificates without risking leaks into code or repository history.
- **Vulnerability Scanning:** embedding automated checks for code, configurations, and containers at build time before reaching production.
- **Reliability Practices (SRE):** calculating target system availability metrics, configuring actionable failure alerts without false positives, coordinating incident response, and conducting blameless postmortems focused on systemic improvements rather than finding someone to blame.

---

## Core Operating Principles

1. **Stack-agnostic universality without vendor lock-in:** the agent works with the clouds, databases, and tools already used in your project, and bases new technology choices on business goals and constraints.
2. **Production safety:** every change comes with a risk assessment, a health verification plan, and a ready-to-run scenario for rapid rollback to the original state.
3. **Configuration persistence:** all fixes are structured so they survive server reboots and are captured in infrastructure code.

---

## When to Use

The skill activates automatically or when invoking `devops-engineer` whenever you need to:
- design or review a build and deployment pipeline;
- containerize an application and prepare it to run in a cluster;
- roll out a database schema or service update with zero downtime for users;
- troubleshoot why a service is slow, network packets are dropping, or servers are running out of memory;
- set up monitoring, logging, backups, or secrets storage;
- prepare an incident response runbook or a post-incident report.

---

## Installation

Copy the `devops-engineer` folder into your agent's skills directory (for example, `~/.agents/skills/devops-engineer/`) or keep it inside your project directory.

## Directory Structure

```text
devops-engineer/
├── SKILL.md       # Core rules, routing, and output contracts for the AI agent
├── README.md      # General overview of the skill for users
├── references/    # Domain reference guides (OS, networking, DBs, CI/CD, K8s, IaC, SRE)
└── templates/     # Ready-to-use configuration and operational document templates
```
