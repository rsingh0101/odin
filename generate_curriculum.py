import json
import os
import re

# Parse AWS content from the Markdown file if available
AWS_CONTENT = {}
try:
    with open("app/ODIN_MASTER_GEMINI_HANDOFF.md", "r", encoding="utf-8") as f:
        md_content = f.read()

    match = re.search(r'## SOURCE BOOKLET: AWS Interview Preparation Guide\.pdf\n(.*?)(?=\n## SOURCE BOOKLET:|\Z)', md_content, re.DOTALL)
    if match:
        aws_text = match.group(1)
        bullets = re.findall(r'^[ \t]*•\s+(.*?)(?=\n[ \t]*•|\Z)', aws_text, re.MULTILINE | re.DOTALL)
        for b in bullets:
            b = b.replace('\n', ' ').strip()
            b = re.sub(r'\s+', ' ', b)
            if ':' in b:
                name_part, desc_part = b.split(':', 1)
                AWS_CONTENT[name_part.strip()] = desc_part.strip()
except Exception as e:
    print("Warning: Could not parse AWS content from MD:", e)

domains_def = [
    {
        "id": "terraform",
        "title": "Terraform",
        "description": "Infrastructure as Code, HCL language, state management, module design, multi-account architecture, and production engineering.",
        "modules": [
            {
                "id": "tf-foundations",
                "title": "Foundations",
                "order": 0,
                "topics": [
                    "Mental Model", "State Strategy", "Directory Layout", "Terraform Commands"
                ]
            },
            {
                "id": "tf-modules",
                "title": "Modules & Language",
                "order": 1,
                "topics": [
                    "Module Craft", "Type Validations", "for_each vs count", "Conditionals and Functions"
                ]
            },
            {
                "id": "tf-advanced",
                "title": "Enterprise & Testing",
                "order": 2,
                "topics": [
                    "Declarative Refactoring", "Multi-Account Provider Aliases", "Secrets Slot Pattern", "Native HCL Testing"
                ]
            }
        ]
    },
    {
        "id": "python",
        "title": "Python",
        "description": "DevOps automation, scripting, data processing, boto3 AWS SDK, concurrency, testing, and production recipes.",
        "modules": [
            {
                "id": "py-basics",
                "title": "Fundamentals",
                "order": 0,
                "topics": [
                    "Virtual Environments", "Data Structures", "f-strings", "pathlib and Files"
                ]
            },
            {
                "id": "py-automation",
                "title": "Automation & SDKs",
                "order": 1,
                "topics": [
                    "JSON and YAML", "subprocess and OS", "Exponential Backoff Retries", "boto3 AWS SDK"
                ]
            },
            {
                "id": "py-advanced",
                "title": "Concurrency & Testing",
                "order": 2,
                "topics": [
                    "Threads Processes Asyncio", "pytest and Mocking", "Docker Packaging", "Production Recipes"
                ]
            }
        ]
    },
    {
        "id": "java",
        "title": "Java & DSA",
        "description": "Core Java programming, JVM internals, memory model, generics, foundational data structures, tree & graph algorithms, DP, concurrency, and LRU/Rate Limiter capstone.",
        "modules": [
            {
                "id": "java-foundations",
                "title": "Phase 1 Core",
                "order": 0,
                "topics": [
                    "JVM Memory Model", "Bytecode Execution", "Recursion and Frames", "Generics and Type Erasure"
                ]
            },
            {
                "id": "java-structures",
                "title": "Phases 2-3 Structures",
                "order": 1,
                "topics": [
                    "Arrays and Cache Locality", "ArrayList vs LinkedList", "HashMap Internals", "BSTs and Heaps", "Graph BFS DFS Dijkstra"
                ]
            },
            {
                "id": "java-advanced",
                "title": "Phases 4-5 Algorithms",
                "order": 2,
                "topics": [
                    "Dual Pivot Quicksort", "Binary Search Invariants", "Dynamic Programming Recipe", "Java Concurrency JMM", "Capstone LRU Cache Rate Limiter"
                ]
            }
        ]
    },
    {
        "id": "rust",
        "title": "Rust",
        "description": "Systems programming, Cargo, ownership, borrowing, lifetimes, traits, generics, async/await with Tokio, fearless concurrency, and wordfreq CLI.",
        "modules": [
            {
                "id": "rust-foundations",
                "title": "Foundations",
                "order": 0,
                "topics": [
                    "Cargo and Tooling", "Variables and Types", "Ownership Rules", "Borrowing and References"
                ]
            },
            {
                "id": "rust-abstractions",
                "title": "Abstraction Toolkit",
                "order": 1,
                "topics": [
                    "Structs and Enums", "Result and Question Mark", "Generics and Traits", "Lifetimes Demystified", "Closures and Iterators"
                ]
            },
            {
                "id": "rust-advanced",
                "title": "Advanced Concurrency",
                "order": 2,
                "topics": [
                    "Fearless Concurrency Send Sync", "Tokio Async Await", "Smart Pointers Box Rc RefCell", "Word Frequency CLI Project"
                ]
            }
        ]
    },
    {
        "id": "cicd",
        "title": "CI/CD",
        "description": "Production pipeline engineering, GitHub Actions, OIDC keyless auth, container signing with cosign, GitLab CI, Jenkins, CodePipeline, ArgoCD GitOps, and Argo Rollouts canaries.",
        "modules": [
            {
                "id": "cicd-gha",
                "title": "Reference Pipeline",
                "order": 0,
                "topics": [
                    "GitHub Actions Production Workflow", "OIDC Keyless Cloud Auth", "Container Build Hygiene and Cosign"
                ]
            },
            {
                "id": "cicd-platforms",
                "title": "Platforms & GitOps",
                "order": 1,
                "topics": [
                    "GitLab CI Pipelines", "Jenkins Declarative Pipelines", "AWS CodePipeline CodeDeploy", "ArgoCD GitOps Reconciliation"
                ]
            },
            {
                "id": "cicd-progressive",
                "title": "Progressive Delivery",
                "order": 2,
                "topics": [
                    "Argo Rollouts Canary Analysis", "Terraform Infrastructure Pipelines", "10 Cross Cutting Production Commandments"
                ]
            }
        ]
    },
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
                    "git status and log", "git diff", "Branching", "Merging"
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
                    "Functions", "Pointers", "Arrays and Slices", "Maps", "Structs", "Methods"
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
                    "EC2 Storage EBS", "S3 Basics", "VPC Basics", "Subnets and Route Tables"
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
                    "GCP Infrastructure", "Cloud IAM", "Compute Engine", "Persistent Disks", "Cloud Storage"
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
                    "What is K8s", "Architecture Overview", "Minikube Kind", "Pods", "Deployments", "Services"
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
                    "CIA Triad", "Symmetric Encryption", "Asymmetric Encryption", "Hashing", "Digital Signatures"
                ]
            }
        ]
    }
]

def make_topic_content(domain_id, domain_title, module_title, topic_title, level):
    overview = f"Core operational paradigm for {topic_title} in {domain_title} ({module_title} level)."
    how_it_works = f"Configured and managed within {domain_title} environment for execution and runtime management."
    real_world = f"Applied in production infrastructure automation, security hardening, and scalable systems."

    return {
        "overview": overview,
        "howItWorks": how_it_works,
        "practicalExamples": [{"cmd": f"# {topic_title}", "explanation": f"Usage for {topic_title}"}],
        "realWorldApplications": real_world,
        "commonMistakes": [],
        "interviewQuestions": [],
        "assessment": []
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

            for i, topic_name in enumerate(mod["topics"]):
                t_slug = topic_name.lower().replace(" ", "-").replace("/", "-").replace("(", "").replace(")", "").replace(".", "").replace(",", "")
                topic_id = f"{mod_id}-{t_slug}"
                level = order_idx + 1

                keywords = [w.lower() for w in topic_name.replace("/", " ").split() if len(w) > 2]
                keywords.extend([domain_id, mod_title.lower()])

                topics_data.append({
                    "id": topic_id,
                    "title": topic_name,
                    "level": level,
                    "prereqs": [],
                    "minutes": 15,
                    "keywords": keywords,
                    "summary": f"Study guide and practical reference for {topic_name} in {domain_title}.",
                    "objectives": [f"Master concepts behind {topic_name}"],
                    "content": make_topic_content(domain_id, domain_title, mod_title, topic_name, level)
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
