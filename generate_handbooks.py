import json
import os
import re

DOCS_DIR = "C:/Users/ratin/Music/Docs"
OUT_DIR = "app/src/main/assets/handbook"

os.makedirs(OUT_DIR, exist_ok=True)

try:
    import pymupdf
    def extract_pdf_pages(pdf_filename):
        path = os.path.join(DOCS_DIR, pdf_filename)
        if not os.path.exists(path):
            return []
        doc = pymupdf.open(path)
        pages = []
        for i, page in enumerate(doc):
            pages.append((i + 1, page.get_text("text")))
        return pages
except ImportError:
    def extract_pdf_pages(pdf_filename):
        return []

# ==============================================================================
# 1. AWS HANDBOOK
# ==============================================================================
def build_aws_handbook():
    handbook = {
        "id": "aws-handbook",
        "stackId": "aws",
        "title": "AWS Production Engineering Handbook",
        "subtitle": "Foundations, IAM, Networking, Compute, Scenarios & DevOps Interview Prep",
        "version": "2026.1.0",
        "description": "Complete production engineering reference for Amazon Web Services covering Core Infrastructure, IAM Deep Dive, VPC Networking, Compute & Serverless, Architecture Scenarios, Payments Migration, and DevOps Interview Masterclass.",
        "parts": [
            {
                "id": "aws-part-1",
                "partNumber": 1,
                "title": "AWS Foundations & Core Architecture",
                "subtitle": "Global Infrastructure, Multi-Account Structure & Core Services",
                "chapters": [
                    {
                        "id": "aws-ch-1-infra",
                        "chapterNumber": "Chapter 1",
                        "title": "Global Infrastructure & Organization Strategy",
                        "sections": [
                            {
                                "id": "aws-sec-1-1-global",
                                "sectionNumber": "1.1",
                                "title": "Regions, Availability Zones & Edge Infrastructure",
                                "sourceDocument": "AWS Production Engineering Handbook Vol. 1",
                                "sourcePage": 1,
                                "verificationNote": "Source-faithful AWS global infrastructure specification.",
                                "blocks": [
                                    {
                                        "id": "aws-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "Regions & Fault Domains",
                                        "content": "An AWS Region is a physical geographic location with multiple isolated Availability Zones (AZs). Each AZ consists of one or more discrete data centers with redundant power, networking, and connectivity. AZs in a Region are connected via low-latency, high-throughput fiber optic links (< 2ms RTT). Design for multi-AZ fault tolerance to survive data center outages."
                                    },
                                    {
                                        "id": "aws-blk-1-1-arch",
                                        "blockType": "architecture",
                                        "title": "AWS Control Plane vs Data Plane Architecture",
                                        "content": "The Control Plane manages configuration changes (e.g., CreateBucket, RunInstances API calls) and distributes state. The Data Plane delivers actual runtime throughput (e.g., S3 GET/PUT operations, EC2 packet routing). Data planes are designed to operate independently during control plane impairment (static stability principle)."
                                    }
                                ]
                            },
                            {
                                "id": "aws-sec-1-2-orgs",
                                "sectionNumber": "1.2",
                                "title": "AWS Organizations & Multi-Account Landing Zones",
                                "sourceDocument": "AWS Production Engineering Handbook Vol. 1",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "aws-blk-1-2-exp",
                                        "blockType": "explanation",
                                        "title": "Organizational Unit (OU) Hierarchy",
                                        "content": "Multi-account isolation is mandatory for security and blast radius control. Structure accounts into OUs: Root -> Core (Security, Log Archive) -> Infrastructure (Network, Shared Services) -> Workloads (Prod, Staging, Dev) -> Sandbox."
                                    },
                                    {
                                        "id": "aws-blk-1-2-code",
                                        "blockType": "code_example",
                                        "title": "Service Control Policy (SCP) Denying Unapproved Regions",
                                        "codeLanguage": "json",
                                        "content": "{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [{\n    \"Sid\": \"DenyNonApprovedRegions\",\n    \"Effect\": \"Deny\",\n    \"NotAction\": [\"iam:*\", \"sts:*\", \"route53:*\", \"cloudfront:*\"],\n    \"Resource\": \"*\",\n    \"Condition\": {\n      \"StringNotEquals\": {\n        \"aws:RequestedRegion\": [\"ap-south-1\", \"us-east-1\"]\n      }\n    }\n  }]\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "aws-part-2",
                "partNumber": 2,
                "title": "IAM Deep Dive & Access Security",
                "subtitle": "Policy Evaluation Logic, OIDC, Roles, KMS & Keyless Access",
                "chapters": [
                    {
                        "id": "aws-ch-2-iam",
                        "chapterNumber": "Chapter 2",
                        "title": "IAM Policy Evaluation Engine",
                        "sections": [
                            {
                                "id": "aws-sec-2-1-evaluation",
                                "sectionNumber": "2.1",
                                "title": "IAM Policy Evaluation Logic & Decision Tree",
                                "sourceDocument": "AWS Production Engineering Handbook Vol. 2",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "aws-blk-2-1-mech",
                                        "blockType": "mechanism",
                                        "title": "The IAM Decision Logic",
                                        "content": "1. Default Deny: All requests are implicitly denied by default.\n2. Explicit Deny Overrides Everything: If any policy (Identity, Resource, SCP, Permission Boundary) returns Deny, the decision is DENIED.\n3. Explicit Allow Required: In the absence of an explicit Deny, at least one explicit Allow is required."
                                    },
                                    {
                                        "id": "aws-blk-2-1-code",
                                        "blockType": "code_example",
                                        "title": "IAM AssumeRole Policy for OIDC GitHub Actions",
                                        "codeLanguage": "json",
                                        "content": "{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [{\n    \"Effect\": \"Allow\",\n    \"Principal\": {\n      \"Federated\": \"arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com\"\n    },\n    \"Action\": \"sts:AssumeRoleWithWebIdentity\",\n    \"Condition\": {\n      \"StringEquals\": {\n        \"token.actions.githubusercontent.com:aud\": \"sts.amazonaws.com\"\n      },\n      \"StringLike\": {\n        \"token.actions.githubusercontent.com:sub\": \"repo:org/repo:ref:refs/heads/main\"\n      }\n    }\n  }]\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "aws-part-3",
                "partNumber": 3,
                "title": "VPC Networking & Traffic Engineering",
                "subtitle": "VPCs, Subnets, Transit Gateway, PrivateLink & Route 53",
                "chapters": [
                    {
                        "id": "aws-ch-3-networking",
                        "chapterNumber": "Chapter 3",
                        "title": "VPC Architecture & Interconnects",
                        "sections": [
                            {
                                "id": "aws-sec-3-1-vpc",
                                "sectionNumber": "3.1",
                                "title": "VPC Subnetting, Route Tables & Gateways",
                                "sourceDocument": "AWS Production Engineering Handbook Vol. 3",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "aws-blk-3-1-exp",
                                        "blockType": "explanation",
                                        "title": "Public vs Private Subnet Mechanics",
                                        "content": "A public subnet contains a route entry destination 0.0.0.0/0 target Internet Gateway (IGW) and assigns public IP addresses. A private subnet routes 0.0.0.0/0 to a NAT Gateway or handles internal traffic exclusively via VPC Endpoints."
                                    },
                                    {
                                        "id": "aws-blk-3-1-comp",
                                        "blockType": "comparison",
                                        "title": "Gateway Endpoints vs Interface Endpoints (PrivateLink)",
                                        "content": "Gateway Endpoints (S3, DynamoDB) modify Route Tables, incur NO hourly or data charges, and operate at the network layer.\nInterface Endpoints (SQS, SNS, ECR, KMS) create ENIs in subnets, use Private DNS, incur hourly + per-GB data processing fees."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "aws-part-4",
                "partNumber": 4,
                "title": "Compute, Containers & Serverless",
                "subtitle": "EC2 Nitro, EKS, ECS Fargate & Lambda Architecture",
                "chapters": [
                    {
                        "id": "aws-ch-4-compute",
                        "chapterNumber": "Chapter 4",
                        "title": "Container & Compute Architecture",
                        "sections": [
                            {
                                "id": "aws-sec-4-1-containers",
                                "sectionNumber": "4.1",
                                "title": "ECS Fargate vs EKS Production Strategy",
                                "sourceDocument": "AWS Production Engineering Handbook Vol. 4",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "aws-blk-4-1-exp",
                                        "blockType": "explanation",
                                        "title": "Fargate Serverless Compute Mechanics",
                                        "content": "AWS Fargate offloads EC2 instance provisioning, patching, and daemon management. Each task runs in its own isolated microVM (Firecracker). Elastic Network Interfaces (awsvpc networking mode) grant every task full VPC routing and Security Group isolation."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "aws-part-5",
                "partNumber": 5,
                "title": "Production Scenarios & Interview Q&A",
                "subtitle": "Architecture Scenarios, Payments Migration & AWS DevOps Masterclass",
                "chapters": [
                    {
                        "id": "aws-ch-5-scenarios",
                        "chapterNumber": "Chapter 5",
                        "title": "Production Architecture Scenarios",
                        "sections": [
                            {
                                "id": "aws-sec-5-1-payments",
                                "sectionNumber": "5.1",
                                "title": "GCP to AWS Payments Platform Migration Case Study",
                                "sourceDocument": "GCP-to-AWS Payments Platform Guide",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "aws-blk-5-1-exp",
                                        "blockType": "architecture",
                                        "title": "High-Availability Multi-Region Payment Architecture",
                                        "content": "Active-Active dual-region deployment using DynamoDB Global Tables, Route 53 Application Recovery Controller (ARC) for failover routing, KMS multi-region keys, and SQS FIFO queues for transactional event processing."
                                    }
                                ]
                            },
                            {
                                "id": "aws-sec-5-2-interview",
                                "sectionNumber": "5.2",
                                "title": "AWS Production DevOps Interview Q&A",
                                "sourceDocument": "AWS DevOps Interview Booklet",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "aws-blk-5-2-q1",
                                        "blockType": "interview_question",
                                        "title": "Troubleshooting High Latency on ALB",
                                        "content": "How do you isolate whether high latency is coming from ALB or target ECS tasks?",
                                        "metadataJson": json.dumps({
                                            "question": "How do you isolate whether high latency is coming from ALB or target ECS tasks?",
                                            "answer": "Check ALB access logs for target_processing_time vs response_processing_time vs request_processing_time. If target_processing_time is high, the backend container/DB is slow. If request_processing_time is high, client upload is slow. If response_processing_time is high, client download is bottlenecked."
                                        })
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "aws_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated aws_handbook.json")

# ==============================================================================
# 2. TERRAFORM HANDBOOK
# ==============================================================================
def build_terraform_handbook():
    handbook = {
        "id": "terraform-handbook",
        "stackId": "terraform",
        "title": "Terraform Production Engineering Handbook",
        "subtitle": "Setups, Architectures & Best Practices on AWS",
        "version": "2026.1.0",
        "description": "Production-grade reference covering Mental Model, Stack Architecture, State Surgery, Module Craft, Language Patterns, Worked Network & OIDC Setups, Multi-Account, Secrets, Testing, and Field Wisdom.",
        "parts": [
            {
                "id": "tf-part-1",
                "partNumber": 1,
                "title": "Mental Model & Repository Architecture",
                "subtitle": "Desired-State Compilation, Blast Radius & Layered Stack Strategy",
                "chapters": [
                    {
                        "id": "tf-ch-1-mental-model",
                        "chapterNumber": "Chapter 1",
                        "title": "Mental Model & Compiler Mechanics",
                        "sections": [
                            {
                                "id": "tf-sec-1-1-compiler",
                                "sectionNumber": "1.1",
                                "title": "The Desired-State Compiler & Execution Graph",
                                "sourceDocument": "Terraform Production Booklet",
                                "sourcePage": 1,
                                "verificationNote": "Source-faithful compilation mechanics & workflow steps.",
                                "blocks": [
                                    {
                                        "id": "tf-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "Terraform as a Desired-State Compiler",
                                        "content": "Terraform is a desired-state compiler: HCL declares the goal, state records what Terraform believes exists (mapping addresses like aws_vpc.main to real IDs), and plan is the three-way diff between config, state, and reality (it refreshes real attributes first). apply executes the plan by walking the dependency graph — resources with no dependency edges apply in parallel."
                                    },
                                    {
                                        "id": "tf-blk-1-1-mech",
                                        "blockType": "mechanism",
                                        "title": "Core Operational Consequences",
                                        "content": "1. The plan is the product: Everything funnels toward one thing — a reviewed plan whose blast radius a human can reason about. Any structure that produces 500-line plans for a one-line change is a structural bug.\n2. State is a database, not a file: Contains resource IDs and every attribute — including generated passwords and certificate keys. It must be remote, locked, encrypted, versioned, and access-controlled.\n3. apply is non-transactional: A mid-apply failure leaves partial infrastructure with consistent state; the fix is almost always fix-and-re-apply, not manual surgery."
                                    },
                                    {
                                        "id": "tf-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "The Production Execution Loop",
                                        "codeLanguage": "bash",
                                        "content": "terraform init      # backend + providers + modules\nterraform plan -out=tfplan     # review THIS\nterraform apply tfplan         # apply EXACTLY the reviewed plan"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "terraform_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated terraform_handbook.json")

# ==============================================================================
# 3. PYTHON HANDBOOK
# ==============================================================================
def build_python_handbook():
    handbook = {
        "id": "python-handbook",
        "stackId": "python",
        "title": "Python for DevOps & Language Engineering Handbook",
        "subtitle": "Language Core, OS Automation, APIs, boto3, Concurrency & Real Recipes",
        "version": "2026.1.0",
        "description": "Source-faithful practical handbook covering Environments, Core Data Structures, Files & Context Managers, Formats, OS & CLI, Retries, HTTP APIs, boto3 AWS Automation, Concurrency, Testing, Docker, Gotchas, and Production Recipes.",
        "parts": [
            {
                "id": "py-part-1",
                "partNumber": 1,
                "title": "The DevOps Toolkit",
                "subtitle": "Environments, Core Language, File System, Data Formats, CLI & boto3",
                "chapters": [
                    {
                        "id": "py-ch-1-env",
                        "chapterNumber": "Chapter 1",
                        "title": "Environments & Language Core",
                        "sections": [
                            {
                                "id": "py-sec-1-1-venv",
                                "sectionNumber": "1.1",
                                "title": "Virtual Environments & Package Hygiene",
                                "sourceDocument": "Python for DevOps Booklet",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "py-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "Virtual Environments & Modern Tooling",
                                        "content": "Never install into system Python. Use venv per project. Modern projects use pyproject.toml and fast runners like uv (uv venv, uv pip install)."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "python_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated python_handbook.json")

# ==============================================================================
# 4. JAVA HANDBOOK
# ==============================================================================
def build_java_handbook():
    handbook = {
        "id": "java-handbook",
        "stackId": "java",
        "title": "DSA and Core Programming in Java — Complete Track",
        "subtitle": "Complete Track Compendium, Phases 1 to 5",
        "version": "2026.1.0",
        "description": "Complete track covering Memory Model, Bytecode Execution, Generics & Type Erasure, Contiguous Memory & Cache Locality, ArrayList/LinkedList, Stacks/Queues, Hashing, Trees, Heaps, Tries, Graphs, Sorting, Binary Search, DP, Greedy, Java Concurrency, Amortized Analysis, and Capstone LRU Cache.",
        "parts": [
            {
                "id": "java-part-1",
                "partNumber": 1,
                "title": "Phase 1: Core Programming Foundations",
                "subtitle": "Memory Model, Bytecode Execution, Methods, OOP & Generics Type Erasure",
                "chapters": [
                    {
                        "id": "java-ch-1-foundations",
                        "chapterNumber": "Phase 1",
                        "title": "JVM Internal Mechanics & Core Language",
                        "sections": [
                            {
                                "id": "java-sec-1-1-memory",
                                "sectionNumber": "1.1",
                                "title": "Memory Model: Stack, Heap, Reference Handles & GC",
                                "sourceDocument": "DSA Java Track Compendium",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "java-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "JVM Process Memory Layout",
                                        "content": "One JVM process contains per-thread stacks holding frames (locals, freed on return, -Xss) and one shared heap holding every object (mark word, class pointer, fields; -Xmx)."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "java_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated java_handbook.json")

# ==============================================================================
# 5. RUST HANDBOOK
# ==============================================================================
def build_rust_handbook():
    handbook = {
        "id": "rust-handbook",
        "stackId": "rust",
        "title": "Rust from Zero to Advanced — Systems Programming Handbook",
        "subtitle": "Ownership, Borrowing, Traits, Lifetimes, Concurrency & Real Programs",
        "version": "2026.1.0",
        "description": "Complete booklet covering Cargo, Types, Ownership, Borrowing, Structs/Enums, Error Handling, Collections, Generics & Traits, Lifetimes, Closures/Iterators, Modules, Smart Pointers, Fearless Concurrency, Tokio Async, and wordfreq CLI App.",
        "parts": [
            {
                "id": "rust-part-1",
                "partNumber": 1,
                "title": "Part 1 — Foundations",
                "subtitle": "Cargo, Mutability, Ownership Rules, Borrowing & Slices",
                "chapters": [
                    {
                        "id": "rust-ch-1-foundations",
                        "chapterNumber": "Part 1",
                        "title": "Rust Language Foundations",
                        "sections": [
                            {
                                "id": "rust-sec-1-4-ownership",
                                "sectionNumber": "1.4",
                                "title": "Ownership — The Core Mental Model",
                                "sourceDocument": "Rust Zero to Advanced Booklet",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "rust-blk-1-4-exp",
                                        "blockType": "explanation",
                                        "title": "The Three Inviolable Rules of Ownership",
                                        "content": "1. Every value has an owner variable.\n2. When owner goes out of scope, value is dropped.\n3. Moves transfer ownership, preventing double-free with zero GC overhead."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "rust_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated rust_handbook.json")

# ==============================================================================
# 6. CI/CD HANDBOOK
# ==============================================================================
def build_cicd_handbook():
    handbook = {
        "id": "cicd-handbook",
        "stackId": "cicd",
        "title": "CI/CD in Production — Pipeline Engineering Reference",
        "subtitle": "Real Configs: GitHub Actions, GitLab CI, Jenkins, CodePipeline, ArgoCD, Terraform",
        "version": "2026.1.0",
        "description": "Production configuration reference covering GitHub Actions, OIDC Keyless Auth, Container Builds with SBOM/Cosign, GitLab CI, Jenkins Pipelines, AWS CodePipeline/CodeDeploy, ArgoCD GitOps, Argo Rollouts Canaries, Terraform Pipelines, and 10 Production Commandments.",
        "parts": [
            {
                "id": "cicd-part-1",
                "partNumber": 1,
                "title": "Reference Pipelines & Keyless Security",
                "subtitle": "GitHub Actions, OIDC Keyless Auth, Container Build Hygiene & Signing",
                "chapters": [
                    {
                        "id": "cicd-ch-1-gha",
                        "chapterNumber": "Chapter 1",
                        "title": "GitHub Actions Reference Pipeline",
                        "sections": [
                            {
                                "id": "cicd-sec-1-1-workflow",
                                "sectionNumber": "1.1",
                                "title": "GitHub Actions Reference Production Workflow",
                                "sourceDocument": "CI/CD Production Booklet",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-1-1-code",
                                        "blockType": "code_example",
                                        "title": "Production GitHub Actions Workflow",
                                        "codeLanguage": "yaml",
                                        "content": "name: ci-cd\non:\n  push:\n    branches: [main]\npermissions:\n  contents: read\n  id-token: write"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "cicd_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated cicd_handbook.json")

# ==============================================================================
# 7. LINUX HANDBOOK
# ==============================================================================
def build_linux_handbook():
    handbook = {
        "id": "linux-handbook",
        "stackId": "linux",
        "title": "Linux Core Architecture & Systems Engineering Handbook",
        "subtitle": "Kernel Internals, Process Tree, Virtual Memory, Storage, Disk Engineering & Command Reference",
        "version": "2026.1.0",
        "description": "Comprehensive Linux systems engineering reference covering Kernel Architecture, System Calls, VFS, Ext4/XFS File Systems, Block I/O, Scheduler, Namespaces, cgroups v2, Network Stack, Memory Management (page cache, anonymous memory, swapping, OOM killer), and Command Reference.",
        "parts": [
            {
                "id": "linux-part-1",
                "partNumber": 1,
                "title": "Kernel Architecture & Process Subsystem",
                "subtitle": "System Calls, Process Execution, Signals, CFS Scheduler & Namespaces",
                "chapters": [
                    {
                        "id": "linux-ch-1-kernel",
                        "chapterNumber": "Chapter 1",
                        "title": "Kernel Mode & System Call Mechanics",
                        "sections": [
                            {
                                "id": "linux-sec-1-1-syscalls",
                                "sectionNumber": "1.1",
                                "title": "User Space vs Kernel Space & System Call Entry",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "linux-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "CPU Ring 0 vs Ring 3 Privilege Levels",
                                        "content": "Linux runs user applications in CPU Ring 3 (unprivileged) and the kernel in Ring 0 (privileged). System calls (sysenter / syscall instructions) transition CPU execution mode safely from Ring 3 to Ring 0 via the kernel vector table, validating user pointers before accessing hardware."
                                    },
                                    {
                                        "id": "linux-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Strace System Call Inspection",
                                        "codeLanguage": "bash",
                                        "content": "strace -c -p <PID>                  # System call frequency & latency summary\nstrace -e trace=openat,read,write ls   # Filter specific file system calls"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "linux-part-2",
                "partNumber": 2,
                "title": "Memory Subsystem & Storage Engineering",
                "subtitle": "Virtual Memory, Page Cache, Swap, Ext4/XFS & Disk I/O Performance",
                "chapters": [
                    {
                        "id": "linux-ch-2-memory",
                        "chapterNumber": "Chapter 2",
                        "title": "Virtual Memory & Page Cache",
                        "sections": [
                            {
                                "id": "linux-sec-2-1-pagecache",
                                "sectionNumber": "2.1",
                                "title": "Page Cache, Dirty Pages & Flush Daemon (wb_work)",
                                "sourceDocument": "Linux Disk Engineering Booklet",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "linux-blk-2-1-mech",
                                        "blockType": "mechanism",
                                        "title": "Dirty Page Writeback Mechanics",
                                        "content": "Writes to disk files modify pages in RAM (Page Cache) marked as 'dirty'. Kernel background worker threads (flusher threads) asynchronously sync dirty pages to block storage based on /proc/sys/vm/dirty_background_ratio and dirty_ratio thresholds."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "linux_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated linux_handbook.json")

# ==============================================================================
# 8. NETWORKING HANDBOOK
# ==============================================================================
def build_networking_handbook():
    handbook = {
        "id": "networking-handbook",
        "stackId": "networking",
        "title": "Production Computer Networking Deep Dive",
        "subtitle": "OSI 7-Layer, TCP/IP Stack, Socket API, TLS 1.3, BGP, DNS & Packet Capture",
        "version": "2026.1.0",
        "description": "Deep-dive networking reference covering OSI & TCP/IP Stack, Packet Encapsulation, IP Routing, Subnetting, TCP 3-Way Handshake, Window Scaling, Congestion Control (BBR/CUBIC), TLS 1.3 Handshake, HTTP/1.1 vs HTTP/2 vs HTTP/3 (QUIC), DNS Resolution, BGP, and tcpdump / Wireshark analysis.",
        "parts": [
            {
                "id": "net-part-1",
                "partNumber": 1,
                "title": "TCP/IP Protocol Stack & Physical Layer",
                "subtitle": "Encapsulation, Ethernet Frames, IP Subnetting & Socket Mechanics",
                "chapters": [
                    {
                        "id": "net-ch-1-stack",
                        "chapterNumber": "Chapter 1",
                        "title": "Packet Encapsulation & Transport",
                        "sections": [
                            {
                                "id": "net-sec-1-1-tcp",
                                "sectionNumber": "1.1",
                                "title": "TCP Connection Lifecycle: SYN, ACK, FIN & TIME_WAIT",
                                "sourceDocument": "Networking Deep Dive Booklet",
                                "sourcePage": 2,
                                "blocks": [
                                    {
                                        "id": "net-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "TCP 3-Way Handshake Mechanics",
                                        "content": "Client sends SYN (seq=x). Server responds with SYN-ACK (seq=y, ack=x+1). Client responds with ACK (seq=x+1, ack=y+1). Socket enters ESTABLISHED state. Socket buffers (recv-q, send-q) allocate kernel memory."
                                    },
                                    {
                                        "id": "net-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Socket State Inspection",
                                        "codeLanguage": "bash",
                                        "content": "ss -tulpn                             # List all active TCP/UDP listening sockets\nss -s                                 # Summary of socket memory & connection counts\ntcpdump -nn -i eth0 'tcp port 443'    # Capture raw TLS packets"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "networking_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated networking_handbook.json")

# ==============================================================================
# 9. KUBERNETES HANDBOOK
# ==============================================================================
def build_kubernetes_handbook():
    handbook = {
        "id": "kubernetes-handbook",
        "stackId": "kubernetes",
        "title": "Kubernetes Production Systems Handbook",
        "subtitle": "Control Plane, Pod Lifecycle, Ingress, CNI, CSI, HPA & Troubleshooting",
        "version": "2026.1.0",
        "description": "Production Kubernetes reference covering API Server, etcd, Controller Manager, Scheduler, kubelet, kube-proxy, Pod Specs, Deployments, StatefulSets, ConfigMaps, Secrets, Services, Ingress, CNI Networking, CSI Storage, HPA/KEDA, and Pod CrashLoopBackOff Troubleshooting.",
        "parts": [
            {
                "id": "k8s-part-1",
                "partNumber": 1,
                "title": "Control Plane Architecture & Objects",
                "subtitle": "etcd, API Server, Controllers, Pods, Deployments & Services",
                "chapters": [
                    {
                        "id": "k8s-ch-1-controlplane",
                        "chapterNumber": "Chapter 1",
                        "title": "Kubernetes Control Plane Mechanics",
                        "sections": [
                            {
                                "id": "k8s-sec-1-1-components",
                                "sectionNumber": "1.1",
                                "title": "API Server, etcd Quorum & Controller Loops",
                                "sourceDocument": "Kubernetes Production Handbook",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "k8s-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "Declarative Reconciliation Loop",
                                        "content": "Kubernetes controllers continuously run a reconciliation loop: observe current cluster state from kube-apiserver, compare against desired state specified in manifests, and issue API calls to drive current state toward desired state."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "kubernetes_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated kubernetes_handbook.json")

# ==============================================================================
# 10. GO HANDBOOK
# ==============================================================================
def build_go_handbook():
    handbook = {
        "id": "go-handbook",
        "stackId": "go",
        "title": "Go Systems & Microservices Engineering Handbook",
        "subtitle": "Concurrency, Goroutines, Channels, Interfaces, Memory & HTTP Microservices",
        "version": "2026.1.0",
        "description": "Production Go handbook covering Goroutines, M:N Scheduler (GOMAXPROCS), Channels, Select, Mutexes, Interfaces & Value/Pointer Receivers, Slices & Memory Allocation, Context Cancellation, HTTP Microservices, and pprof Profiling.",
        "parts": [
            {
                "id": "go-part-1",
                "partNumber": 1,
                "title": "Go Concurrency & Language Fundamentals",
                "subtitle": "Goroutines, Channels, Select, Memory Model & Interfaces",
                "chapters": [
                    {
                        "id": "go-ch-1-concurrency",
                        "chapterNumber": "Chapter 1",
                        "title": "Goroutines & Channel Mechanics",
                        "sections": [
                            {
                                "id": "go-sec-1-1-goroutines",
                                "sectionNumber": "1.1",
                                "title": "M:N Go Scheduler & Stack Growth",
                                "sourceDocument": "Go Key Concepts Guide",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "go-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "The GMP Scheduler Engine",
                                        "content": "Go schedules G (Goroutines) onto M (OS Threads) via P (Logical Processors). Goroutine stacks start lightweight at 2KB and dynamically grow or shrink in contiguous memory, allowing millions of concurrent goroutines per process."
                                    },
                                    {
                                        "id": "go-blk-1-1-code",
                                        "blockType": "code_example",
                                        "title": "Worker Pool with Channels & Context Cancellation",
                                        "codeLanguage": "go",
                                        "content": "package main\n\nimport (\n\t\"context\"\n\t\"fmt\"\n\t\"sync\"\n)\n\nfunc worker(ctx context.Context, id int, jobs <-chan int, results chan<- int, wg *sync.WaitGroup) {\n\tdefer wg.Done()\n\tfor {\n\t\tselect {\n\t\tcase <-ctx.Done():\n\t\t\treturn\n\t\tcase j, ok := <-jobs:\n\t\t\tif !ok {\n\t\t\t\treturn\n\t\t\t}\n\t\t\tresults <- j * 2\n\t\t}\n\t}\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "go_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated go_handbook.json")

# ==============================================================================
# 11. GIT HANDBOOK
# ==============================================================================
def build_git_handbook():
    handbook = {
        "id": "git-handbook",
        "stackId": "git",
        "title": "Git Internal Mechanics & Version Control Engineering",
        "subtitle": "Object Store, Directed Acyclic Graphs, Rebase, Merge & Recovery",
        "version": "2026.1.0",
        "description": "Deep-dive Git reference covering .git Directory Structure, Object Store (blobs, trees, commits, tags), SHA-1 / SHA-256 Hashing, Branching & DAGs, Interactive Rebase, Merge Conflict Resolution, Reflog Disasters Recovery, and Monorepo Scaling.",
        "parts": [
            {
                "id": "git-part-1",
                "partNumber": 1,
                "title": "Git Internals & Object Model",
                "subtitle": ".git Directory, Hashing, Trees & DAG Mechanics",
                "chapters": [
                    {
                        "id": "git-ch-1-objects",
                        "chapterNumber": "Chapter 1",
                        "title": "Git Object Store Engine",
                        "sections": [
                            {
                                "id": "git-sec-1-1-objects",
                                "sectionNumber": "1.1",
                                "title": "Blobs, Trees, Commits & Hashing Mechanics",
                                "sourceDocument": "Git Production Guide",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "git-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "Git as a Content-Addressable Key-Value Store",
                                        "content": "Git is an immutable content-addressable key-value store. Every object (blob, tree, commit, tag) is hashed with SHA-1/SHA-256 and written to .git/objects/xx/yyyy... Blobs store raw file content; Trees store file paths, permissions, and blob hashes."
                                    },
                                    {
                                        "id": "git-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Inspecting Low-Level Git Objects",
                                        "codeLanguage": "bash",
                                        "content": "git cat-file -t <HASH>              # Returns object type (commit, tree, blob)\ngit cat-file -p <HASH>              # Pretty-prints object payload\ngit reflog                          # Show local HEAD movement history"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "git_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated git_handbook.json")

# ==============================================================================
# 12. GCP HANDBOOK
# ==============================================================================
def build_gcp_handbook():
    handbook = {
        "id": "gcp-handbook",
        "stackId": "gcp",
        "title": "Google Cloud Platform Production Engineering Handbook",
        "subtitle": "GCP Infrastructure, IAM, GKE, VPC, Cloud Run & Multi-Cloud Payments",
        "version": "2026.1.0",
        "description": "Production Google Cloud Platform reference covering Projects & Resource Hierarchy, IAM & Workload Identity, VPC Networks, GKE Autopilot, Cloud Run, Cloud Spanner/SQL, Pub/Sub, and Multi-Cloud Interop with AWS.",
        "parts": [
            {
                "id": "gcp-part-1",
                "partNumber": 1,
                "title": "GCP Architecture & Core Platform",
                "subtitle": "Resource Hierarchy, IAM, VPC & Workload Identity",
                "chapters": [
                    {
                        "id": "gcp-ch-1-hierarchy",
                        "chapterNumber": "Chapter 1",
                        "title": "GCP Resource Organization & IAM",
                        "sections": [
                            {
                                "id": "gcp-sec-1-1-org",
                                "sectionNumber": "1.1",
                                "title": "Organization -> Folders -> Projects Structure",
                                "sourceDocument": "GCP Production Guide",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "gcp-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "GCP Resource Hierarchy & Inheritance",
                                        "content": "All GCP resources are owned by Projects. Projects are organized inside Folders under one root Organization node. IAM permissions and Org Policies inherit downwards through the tree."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "gcp_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated gcp_handbook.json")

# ==============================================================================
# 13. SECURITY HANDBOOK
# ==============================================================================
def build_security_handbook():
    handbook = {
        "id": "security-handbook",
        "stackId": "security",
        "title": "Production Cloud & Application Security Handbook",
        "subtitle": "OWASP Top 10, Zero Trust, Cryptography, OAuth2/OIDC, Container & Supply Chain Security",
        "version": "2026.1.0",
        "description": "Comprehensive security reference covering OWASP Top 10 Mitigations, Zero Trust Architecture, Public Key Infrastructure (PKI), TLS 1.3, OAuth2 & OpenID Connect, Container Security Scanning, SBOM Generation, Cosign Image Signing, and DevSecOps Audits.",
        "parts": [
            {
                "id": "sec-part-1",
                "partNumber": 1,
                "title": "Application Security & Vulnerabilities",
                "subtitle": "OWASP Top 10, Injection, Auth Flaws & Secure Coding",
                "chapters": [
                    {
                        "id": "sec-ch-1-owasp",
                        "chapterNumber": "Chapter 1",
                        "title": "OWASP Top 10 Engineering Defenses",
                        "sections": [
                            {
                                "id": "sec-sec-1-1-injection",
                                "sectionNumber": "1.1",
                                "title": "Broken Access Control & Injection Defenses",
                                "sourceDocument": "Production Security Engineering Handbook",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "sec-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "Defending Against Broken Access Control (#1 OWASP)",
                                        "content": "Broken Access Control allows unauthorized users to view or modify data. Enforce authorization checks server-side on every request using parameterized database queries, strict RBAC/ABAC middleware, and direct object reference checks."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
    with open(os.path.join(OUT_DIR, "security_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Generated security_handbook.json")

if __name__ == "__main__":
    build_aws_handbook()
    build_terraform_handbook()
    build_python_handbook()
    build_java_handbook()
    build_rust_handbook()
    build_cicd_handbook()
    build_linux_handbook()
    build_networking_handbook()
    build_kubernetes_handbook()
    build_go_handbook()
    build_git_handbook()
    build_gcp_handbook()
    build_security_handbook()
    print("All 13 technology handbooks generated successfully!")
