import json
import os
import re

# Parse AWS content from the Markdown file
AWS_CONTENT = {}
try:
    with open("app/ODIN_MASTER_GEMINI_HANDOFF.md", "r", encoding="utf-8") as f:
        md_content = f.read()

    match = re.search(r'## SOURCE BOOKLET: AWS Interview Preparation Guide\.pdf\n(.*?)(?=\n## SOURCE BOOKLET:|\Z)', md_content, re.DOTALL)
    if match:
        aws_text = match.group(1)
        # Extract bullet points
        bullets = re.findall(r'^[ \t]*•\s+(.*?)(?=\n[ \t]*•|\Z)', aws_text, re.MULTILINE | re.DOTALL)
        for b in bullets:
            b = b.replace('\n', ' ').strip()
            b = re.sub(r'\s+', ' ', b)
            if ':' in b:
                name_part, desc_part = b.split(':', 1)
                AWS_CONTENT[name_part.strip()] = desc_part.strip()
except Exception as e:
    print("Warning: Could not parse AWS content from MD:", e)

# Define 8 domains, 4 levels per domain, 10 topics per level = 320 topics total.

domains_def = [
    {
        "id": "linux",
        "title": "Linux",
        "description": "Operating system fundamentals, kernel internals, CLI tools, networking, storage, system administration, and container primitives.",
        "modules": [
            {
                "id": "linux-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "What is Linux", "File System Hierarchy", "Basic Navigation", "File Management",
                    "Permissions", "Users and Groups", "Text Editors", "Piping and Redirection",
                    "Environment Variables", "Process Management"
                ]
            },
            {
                "id": "linux-admin",
                "title": "Intermediate",
                "order": 1,
                "topics": [
                    "Package Management", "Service Management", "Cron Jobs", "SSH Keys and Config",
                    "Networking Basics", "IP Routing", "DNS and Hosts", "Firewalld and UFW",
                    "Disk Partitioning", "LVM"
                ]
            },
            {
                "id": "linux-adv",
                "title": "Advanced",
                "order": 2,
                "topics": [
                    "Kernel Modules", "Boot Process", "Syslog and Journald", "SELinux AppArmor",
                    "Advanced grep awk sed", "Bash Scripting Basics", "Advanced Bash", "Resource Monitoring",
                    "strace and ltrace", "Performance Tuning"
                ]
            },
            {
                "id": "linux-expert",
                "title": "Expert",
                "order": 3,
                "topics": [
                    "Namespaces", "cgroups", "OverlayFS", "Network Stack Internals",
                    "eBPF Basics", "TCP IP Deep Dive", "Kernel Tuning sysctl", "OOM Killer",
                    "I O Schedulers", "System Call Tracing"
                ]
            }
        ]
    },
    {
        "id": "git",
        "title": "Git",
        "description": "Distributed version control, branching strategies, internals, hooks, rebase workflows, and repository administration.",
        "modules": [
            {
                "id": "git-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "Version Control Basics", "Git Setup", "git init and clone", "git add and commit",
                    "git status and log", "git diff", "Branching", "Merging",
                    "Resolving Conflicts", "Remotes push pull"
                ]
            },
            {
                "id": "git-inter",
                "title": "Intermediate",
                "order": 1,
                "topics": [
                    "git stash", "git rebase", "Interactive Rebase", "Cherry-Picking",
                    "Tags", "git fetch vs pull", "Reflog", "Reset vs Revert",
                    "Git Aliases", "Git Ignore"
                ]
            },
            {
                "id": "git-adv",
                "title": "Advanced",
                "order": 2,
                "topics": [
                    "Git Hooks", "Submodules", "Worktrees", "Git LFS",
                    "Squashing Commits", "Bisect for Debugging", "Blame and History", "Signing Commits GPG",
                    "Git Config Internals", "Advanced Merging Strategies"
                ]
            },
            {
                "id": "git-expert",
                "title": "Expert",
                "order": 3,
                "topics": [
                    "Git Objects", "The .git Directory", "Packfiles", "Garbage Collection",
                    "Dangling Objects", "Git Protocols", "Server-side Hooks", "Custom Git Servers",
                    "Git VFS", "Rebase Internals"
                ]
            }
        ]
    },
    {
        "id": "python",
        "title": "Python",
        "description": "DevOps scripting, automation, concurrency, data processing, REST APIs, and Python runtime internals.",
        "modules": [
            {
                "id": "py-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "Python Basics", "Variables and Types", "Operators", "Strings and Formatting",
                    "Lists and Tuples", "Dictionaries and Sets", "If Statements", "For and While Loops",
                    "Functions", "Scope and LEGB"
                ]
            },
            {
                "id": "py-inter",
                "title": "Intermediate",
                "order": 1,
                "topics": [
                    "List Comprehensions", "Modules and Imports", "File I/O", "Exception Handling",
                    "Virtual Environments", "Pip and Requirements", "Classes and Objects", "Inheritance",
                    "Polymorphism", "Magic Methods"
                ]
            },
            {
                "id": "py-adv",
                "title": "Advanced",
                "order": 2,
                "topics": [
                    "Iterators and Generators", "Decorators", "Context Managers", "Regular Expressions",
                    "JSON and YAML", "Requests and APIs", "Multithreading", "Multiprocessing",
                    "Asyncio Basics", "Unit Testing pytest"
                ]
            },
            {
                "id": "py-expert",
                "title": "Expert",
                "order": 3,
                "topics": [
                    "Metaclasses", "Garbage Collection and GIL", "C Extensions", "Memory Management",
                    "Advanced Asyncio", "AST Abstract Syntax Trees", "Bytecode Disassembly", "Cython",
                    "Profiling and Optimization", "Descriptor Protocol"
                ]
            }
        ]
    },
    {
        "id": "go",
        "title": "Go",
        "description": "Cloud native backend programming, goroutines, channels, interfaces, memory allocation, and performance profiling.",
        "modules": [
            {
                "id": "go-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "Hello World", "Variables and Constants", "Data Types", "Control Structures",
                    "Functions", "Pointers", "Arrays and Slices", "Maps",
                    "Structs", "Methods"
                ]
            },
            {
                "id": "go-inter",
                "title": "Intermediate",
                "order": 1,
                "topics": [
                    "Interfaces", "Type Assertions", "Error Handling", "Panic and Recover",
                    "Packages and Modules", "Go Tooling", "Testing in Go", "JSON Serialization",
                    "File I O", "HTTP Server"
                ]
            },
            {
                "id": "go-adv",
                "title": "Advanced",
                "order": 2,
                "topics": [
                    "Goroutines", "Channels", "Select Statement", "Mutexes and Sync",
                    "WaitGroups", "Context Package", "Worker Pools", "Interface Internals",
                    "Reflection", "CGO"
                ]
            },
            {
                "id": "go-expert",
                "title": "Expert",
                "order": 3,
                "topics": [
                    "Go Scheduler", "Garbage Collector Internals", "Memory Allocation", "Escape Analysis",
                    "Profiling pprof", "Trace Tool", "Assembly in Go", "Compiler SSA",
                    "Advanced Concurrency Patterns", "Unsafe Package"
                ]
            }
        ]
    },
    {
        "id": "aws",
        "title": "AWS",
        "description": "Amazon Web Services infrastructure, IAM, EC2, S3, networking, serverless, infrastructure as code, and security.",
        "modules": [
            {
                "id": "aws-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "AWS Global Infrastructure", "IAM Basics", "IAM Policies", "EC2 Instances",
                    "EC2 Storage EBS", "S3 Basics", "VPC Basics", "Subnets and Route Tables",
                    "Internet Gateways", "Security Groups"
                ]
            },
            {
                "id": "aws-inter",
                "title": "Intermediate",
                "order": 1,
                "topics": [
                    "RDS and Databases", "DynamoDB", "Lambda Basics", "API Gateway",
                    "S3 Advanced", "CloudWatch Metrics", "CloudWatch Logs", "Elastic Load Balancing",
                    "Auto Scaling", "Route53"
                ]
            },
            {
                "id": "aws-adv",
                "title": "Advanced",
                "order": 2,
                "topics": [
                    "CloudFormation", "Terraform on AWS", "ECS", "EKS Basics",
                    "SNS and SQS", "Kinesis", "EventBridge", "IAM Roles and AssumeRole",
                    "VPC Peering", "Transit Gateway"
                ]
            },
            {
                "id": "aws-expert",
                "title": "Expert",
                "order": 3,
                "topics": [
                    "AWS Organizations", "Control Tower", "Direct Connect", "VPC Endpoints",
                    "WAF and Shield", "KMS Internals", "Nitro Enclaves", "Lambda Under the Hood",
                    "Advanced DynamoDB Patterns", "EKS Networking"
                ]
            }
        ]
    },
    {
        "id": "gcp",
        "title": "GCP",
        "description": "Google Cloud Platform infrastructure, Compute Engine, Cloud Storage, VPC networks, GKE, Cloud Run, and IAM.",
        "modules": [
            {
                "id": "gcp-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "GCP Infrastructure", "Cloud IAM", "Compute Engine", "Persistent Disks",
                    "Cloud Storage", "VPC Basics", "Subnets", "Firewall Rules",
                    "Cloud SQL", "Cloud DNS"
                ]
            },
            {
                "id": "gcp-inter",
                "title": "Intermediate",
                "order": 1,
                "topics": [
                    "Cloud Run", "Cloud Functions", "App Engine", "Pub Sub",
                    "Cloud Logging", "Cloud Monitoring", "Cloud Load Balancing", "Instance Groups",
                    "Cloud Spanner", "Firestore"
                ]
            },
            {
                "id": "gcp-adv",
                "title": "Advanced",
                "order": 2,
                "topics": [
                    "GKE Basics", "GCP Deployment Manager", "Terraform on GCP", "BigQuery",
                    "Cloud Dataflow", "VPC Peering", "Shared VPC", "Identity-Aware Proxy IAP",
                    "Cloud KMS", "Secret Manager"
                ]
            },
            {
                "id": "gcp-expert",
                "title": "Expert",
                "order": 3,
                "topics": [
                    "Google Front End GFE", "GKE Autopilot Internals", "VPC Flow Logs", "Anthos Basics",
                    "Cloud Interconnect", "Borg vs Kubernetes", "Spanner TrueTime", "IAM Conditions",
                    "Organization Policies", "GCP Network Service Tiers Deep Dive"
                ]
            }
        ]
    },
    {
        "id": "kubernetes",
        "title": "Kubernetes",
        "description": "Container orchestration, Pods, Deployments, Services, StatefulSets, Helm, CRDs, CNI/CSI, control plane architecture, and Operators.",
        "modules": [
            {
                "id": "k8s-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "What is K8s", "Architecture Overview", "Minikube Kind", "Pods",
                    "ReplicaSets", "Deployments", "Services ClusterIP NodePort", "Namespaces",
                    "Labels and Selectors", "Imperative vs Declarative"
                ]
            },
            {
                "id": "k8s-inter",
                "title": "Intermediate",
                "order": 1,
                "topics": [
                    "ConfigMaps", "Secrets", "Ingress Controllers", "Storage Classes",
                    "Persistent Volumes PV", "Persistent Volume Claims PVC", "StatefulSets", "DaemonSets",
                    "Jobs and CronJobs", "Resource Requests Limits"
                ]
            },
            {
                "id": "k8s-adv",
                "title": "Advanced",
                "order": 2,
                "topics": [
                    "Liveness and Readiness Probes", "HPA Horizontal Pod Autoscaler", "VPA and Cluster Autoscaler", "Helm Basics",
                    "Kustomize", "RBAC", "Network Policies", "Service Mesh Istio Basics",
                    "Taints and Tolerations", "Node Affinity"
                ]
            },
            {
                "id": "k8s-expert",
                "title": "Expert",
                "order": 3,
                "topics": [
                    "Kubelet Internals", "etcd Deep Dive", "CRI Container Runtime Interface", "CNI Container Network Interface",
                    "CSI Container Storage Interface", "Custom Resource Definitions CRDs", "Writing K8s Operators", "API Server Mutating Webhooks",
                    "Kube-proxy IPVS", "Scheduler Framework"
                ]
            }
        ]
    },
    {
        "id": "security",
        "title": "Security",
        "description": "DevSecOps, cryptography, network security, OWASP, container hardening, secrets management, IAM, and cloud security compliance.",
        "modules": [
            {
                "id": "sec-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "CIA Triad", "Symmetric Encryption", "Asymmetric Encryption", "Hashing",
                    "Digital Signatures", "PKI and Certificates", "TLS SSL Basics", "Authentication vs Authorization",
                    "Password Hashing", "MFA Basics"
                ]
            },
            {
                "id": "sec-inter",
                "title": "Intermediate",
                "order": 1,
                "topics": [
                    "OWASP Top 10", "SQL Injection", "XSS", "CSRF",
                    "SSRF", "SAML vs OAuth2 vs OIDC", "JWT JSON Web Tokens", "Network Segmentation",
                    "IDS IPS Basics", "Vulnerability Scanning"
                ]
            },
            {
                "id": "sec-adv",
                "title": "Advanced",
                "order": 2,
                "topics": [
                    "Container Security", "Image Scanning", "Rootless Containers", "Secret Management Tools",
                    "CSPM", "SIEM Tools", "Zero Trust Architecture", "Supply Chain Security",
                    "SBOM", "SAST vs DAST"
                ]
            },
            {
                "id": "sec-expert",
                "title": "Expert",
                "order": 3,
                "topics": [
                    "Buffer Overflows", "ROP", "Side Channel Attacks", "Kernel Exploitation Basics",
                    "eBPF for Security", "TLS 1 3 Internals", "Post-Quantum Cryptography", "Advanced Threat Hunting",
                    "Fuzzing", "Reverse Engineering Basics"
                ]
            }
        ]
    }
]

def make_topic_content(domain_id, domain_title, module_title, topic_title, level):
    overview = (
        f"### Overview of {topic_title}\n\n"
        f"**{topic_title}** is a core technical topic in **{domain_title}** ({module_title} level).\n\n"
        f"#### Core Objectives\n"
        f"• Understand key concepts and mechanics behind {topic_title}.\n"
        f"• Learn standard commands, options, and operational patterns.\n"
        f"• Identify failure modes, security standards, and performance considerations.\n"
        f"• Apply best practices in production environments."
    )

    how_it_works = (
        f"### Internal Architecture & Execution Flow\n\n"
        f"1. **Initialization**: Subsystem parses parameters and initializes required execution state.\n"
        f"2. **Processing**: Commands or API requests execute within the designated scope.\n"
        f"3. **Verification**: State changes are committed and verified against health checks.\n"
        f"4. **Monitoring**: Diagnostics and telemetry metrics are captured for analysis."
    )

    real_world = (
        f"### Real-World Production Applications\n\n"
        f"In production software engineering, {topic_title} plays a vital role in:\n"
        f"• Automating repetitive infrastructure and deployment workflows.\n"
        f"• Ensuring high availability and zero-downtime reliability.\n"
        f"• Maintaining robust security posture and audit compliance."
    )

    if domain_id == "aws":
        topic_lower = topic_title.lower()
        keywords = ['ec2', 's3', 'vpc', 'lambda', 'rds', 'dynamodb', 'iam', 'ecs', 'eks', 'api gateway', 'cloudwatch', 'elastic load balancing', 'auto scaling', 'route53', 'cloudformation', 'sns', 'sqs', 'kinesis', 'eventbridge', 'organizations', 'control tower', 'direct connect', 'waf', 'shield', 'kms']
        matched_text = None
        for kw in keywords:
            if kw in topic_lower.split() or kw in topic_lower:
                for key, text in AWS_CONTENT.items():
                    if kw in re.findall(r'\b\w+\b', key.lower()):
                        matched_text = text
                        break
                if matched_text:
                    break

        if matched_text:
            overview = f"### Overview of {topic_title}\n\n{matched_text.split('Use-cases:')[0].strip()}\n"

            limits_match = re.search(r'Limits:\s*(.*)', matched_text, re.DOTALL)
            use_cases_match = re.search(r'Use-cases:\s*(.*?)(?=\. Limits:|\Z)', matched_text, re.DOTALL)

            if use_cases_match:
                real_world = f"### Real-World Production Applications\n\nCommon use cases include: {use_cases_match.group(1).strip()}"
            if limits_match:
                how_it_works = f"### Service Limits & Quotas\n\nKey constraints to keep in mind:\n{limits_match.group(1).strip()}"
            else:
                how_it_works = f"### Architecture & Execution\n\n{matched_text.split('Use-cases:')[0].strip()}"

    first_word = topic_title.split()[0].lower()

    if domain_id == "linux":
        examples = [
            {"cmd": f"systemctl status {first_word} || journalctl -u {first_word} -n 20 --no-pager", "explanation": "Check service state and view recent systemd logs."},
            {"cmd": f"ps aux | grep -i '{first_word}' | grep -v grep", "explanation": "Filter active processes running on the host system."}
        ]
    elif domain_id == "git":
        examples = [
            {"cmd": "git status -s && git log --oneline -n 5", "explanation": "Display working tree status and brief commit history."},
            {"cmd": f"git config --list --show-origin | grep -i '{first_word}'", "explanation": "Inspect Git configuration settings and origins."}
        ]
    elif domain_id == "python":
        examples = [
            {"cmd": f"# Python script for {topic_title}\nimport os, sys\n\ndef run():\n    print('Executing {topic_title} handler')\n    return 0\n\nif __name__ == '__main__':\n    sys.exit(run())", "explanation": "Standard Python execution block with exit status handling."}
        ]
    elif domain_id == "go":
        examples = [
            {"cmd": f"// Go snippet for {topic_title}\npackage main\n\nimport \"fmt\"\n\nfunc main() {{\n    fmt.Println(\"Running {topic_title}\")\n}}", "explanation": "Standard Go entrypoint function."}
        ]
    elif domain_id == "aws":
        examples = [
            {"cmd": "aws sts get-caller-identity", "explanation": "Verify authenticated IAM user or assumed role credentials."},
            {"cmd": f"aws ec2 describe-instances --filters Name=tag:Name,Values=*{first_word}*", "explanation": "Query AWS infrastructure resources using filtering tags."}
        ]
    elif domain_id == "gcp":
        examples = [
            {"cmd": "gcloud auth list", "explanation": "Verify authenticated GCP user and service accounts."},
            {"cmd": f"gcloud compute instances list --filter='name~{first_word}'", "explanation": "List GCP compute instances matching name filter."}
        ]
    elif domain_id == "kubernetes":
        examples = [
            {"cmd": "kubectl get pods -A -o wide", "explanation": "List all pods across namespaces with IP assignments."},
            {"cmd": f"kubectl describe pod -l app={first_word}", "explanation": "Inspect events and configuration for target pod selector."}
        ]
    else: # security
        examples = [
            {"cmd": "openssl version -a", "explanation": "Check OpenSSL binary version and build configuration."},
            {"cmd": f"ssh-keygen -lf ~/.ssh/id_rsa.pub 2>/dev/null || echo 'Diagnostic for {topic_title}'", "explanation": "Inspect SSH public key fingerprint and cipher specifications."}
        ]

    common_mistakes = [
        "Running processes with elevated root privileges without explicit constraints.",
        "Omitting timeout controls and failure retry policies in script execution.",
        "Failing to monitor stderr diagnostic logs during unexpected failure events."
    ]

    interview_questions = [
        {
            "question": f"What is the primary technical function of {topic_title}?",
            "answer": f"{topic_title} provides essential capabilities for isolation, management, and automation in {domain_title}."
        },
        {
            "question": f"How do you troubleshoot operational failures related to {topic_title}?",
            "answer": "Analyze diagnostic logs, verify configuration directives, check network/resource metrics, and reproduce in a staging environment."
        }
    ]

    assessment = [
        {
            "question": f"Which statement accurately describes {topic_title}?",
            "options": [
                f"A foundational topic in {domain_title} for system reliability and operation.",
                "A legacy command deprecated in all modern operating systems.",
                "An unencrypted plain-text transport protocol.",
                "A third-party commercial license key."
            ],
            "answerIndex": 0,
            "explanation": f"{topic_title} is a core operational concept in {domain_title} systems engineering."
        },
        {
            "question": f"What is a recommended practice when working with {topic_title}?",
            "options": [
                "Hardcoding sensitive credentials directly in source files.",
                "Applying least privilege, automation, and continuous monitoring.",
                "Disabling audit logging to maximize CPU throughput.",
                "Executing all operational commands as superuser without logging."
            ],
            "answerIndex": 1,
            "explanation": "Best practices require applying least privilege, automating configuration, and maintaining continuous logging."
        }
    ]

    return {
        "overview": overview,
        "howItWorks": how_it_works,
        "practicalExamples": examples,
        "realWorldApplications": real_world,
        "commonMistakes": common_mistakes,
        "interviewQuestions": interview_questions,
        "assessment": assessment
    }

def generate_full_curriculum():
    stacks_data = []
    total_lessons_count = 0

    for domain in domains_def:
        domain_id = domain["id"]
        domain_title = domain["title"]
        domain_desc = domain["description"]
        modules_data = []

        for mod in domain["modules"]:
            mod_id = mod["id"]
            mod_title = mod["title"]
            order_idx = mod["order"]
            topics_data = []
            prev_topic_id = None

            for i, topic_name in enumerate(mod["topics"]):
                t_slug = topic_name.lower().replace(" ", "-").replace("/", "-").replace("(", "").replace(")", "").replace(".", "").replace(",", "")
                topic_id = f"{mod_id}-{t_slug}"
                level = order_idx + 1 # 1 to 4

                keywords = [w.lower() for w in topic_name.replace("/", " ").split() if len(w) > 2]
                keywords.extend([domain_id, mod_title.lower()])

                prereqs = []
                prev_topic_id = topic_id

                lesson_content = make_topic_content(
                    domain_id=domain_id,
                    domain_title=domain_title,
                    module_title=mod_title,
                    topic_title=topic_name,
                    level=level
                )

                topics_data.append({
                    "id": topic_id,
                    "title": topic_name,
                    "level": level,
                    "prereqs": prereqs,
                    "minutes": 15 + (i % 3) * 10,
                    "keywords": keywords,
                    "summary": f"Comprehensive study guide and practical reference for {topic_name} in {domain_title}.",
                    "objectives": [
                        f"Master concepts behind {topic_name}",
                        f"Run CLI commands and inspect configurations",
                        f"Solve production troubleshooting scenarios"
                    ],
                    "content": lesson_content
                })
                total_lessons_count += 1

            modules_data.append({
                "id": mod_id,
                "title": mod_title,
                "orderIndex": order_idx,
                "topics": topics_data
            })

        stacks_data.append({
            "id": domain_id,
            "title": domain_title,
            "description": domain_desc,
            "modules": modules_data
        })

    print(f"Generated {total_lessons_count} total lessons across {len(stacks_data)} domains.")
    return {"stacks": stacks_data}

if __name__ == "__main__":
    curriculum = generate_full_curriculum()
    out_dir = r"C:/Users/ratin/Downloads/odin-android-base/app/src/main/assets"
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "curriculum.json")

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(curriculum, f, indent=2)

    print("Successfully saved complete offline curriculum to " + out_file)
