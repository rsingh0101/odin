import json
import os

OUT_DIR = "app/src/main/assets/handbook"
os.makedirs(OUT_DIR, exist_ok=True)

# ==============================================================================
# 1. TERRAFORM HANDBOOK
# ==============================================================================
def build_terraform():
    handbook = {
        "id": "terraform-handbook",
        "stackId": "terraform",
        "title": "Terraform Production Engineering Handbook",
        "subtitle": "Setups, Architectures & Best Practices on AWS",
        "version": "2026.2.0",
        "description": "Source-faithful, production-grade reference covering Mental Model, Stack Architecture, State Surgery, Module Craft, Language Patterns, Worked Network & OIDC Setups, Multi-Account, Secrets, Testing, and Field Wisdom from Terraform-Production-Booklet.pdf.",
        "parts": [
            {
                "id": "tf-part-1",
                "partNumber": 1,
                "title": "Part 1 — Mental Model & Repository Architecture",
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
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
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
                                        "content": "1. The plan is the product: Everything funnels toward one thing — a reviewed plan whose blast radius a human can reason about. Any structure that produces 500-line plans for a one-line change is a structural bug.\n2. State is a database, not a file: Contains resource IDs and every attribute — including generated passwords and certificate keys. It must be remote, locked, encrypted, versioned, and access-controlled like a secrets store.\n3. apply is non-transactional: A mid-apply failure leaves partial infrastructure with consistent state; the fix is almost always fix-and-re-apply, not manual surgery.\n4. State scope: Terraform only manages what is recorded in state — hand-created resources are invisible until imported, and manual edits show as drift."
                                    },
                                    {
                                        "id": "tf-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "The Production Execution Loop",
                                        "codeLanguage": "bash",
                                        "content": "terraform init      # backend + providers + modules\nterraform plan -out=tfplan     # review THIS plan file\nterraform apply tfplan         # apply EXACTLY the reviewed plan (not a fresh diff)\nterraform state list | head    # what does TF think it owns?"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "tf-ch-2-repo-arch",
                        "chapterNumber": "Chapter 2",
                        "title": "Repository & Stack Architecture",
                        "sections": [
                            {
                                "id": "tf-sec-2-1-layout",
                                "sectionNumber": "2.1",
                                "title": "Layered Stack Architecture & Blast Radius Control",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "tf-blk-2-1-exp",
                                        "blockType": "explanation",
                                        "title": "State Boundaries as Blast Radius Boundaries",
                                        "content": "Rule: state boundaries = blast-radius boundaries. One monolithic state means every plan risks everything and every apply locks everyone. Split infrastructure by rate of change and risk into separate layered stacks."
                                    },
                                    {
                                        "id": "tf-blk-2-1-arch",
                                        "blockType": "architecture",
                                        "title": "Directory & Stack Layout Standard",
                                        "content": "infrastructure/\n├── modules/                        # reusable building blocks (no state!)\n│   ├── vpc/\n│   ├── ecs-service/\n│   └── eks-cluster/\n├── stacks/                         # deployable units — each dir = one state\n│   ├── bootstrap/                  # L0: state bucket, OIDC providers (chicken-egg layer)\n│   ├── network/                    # L1: VPC, subnets, endpoints, TGW attach\n│   ├── platform/                   # L2: EKS cluster / ECS cluster, shared IAM, ALB\n│   └── services/\n│       ├── orders/                 # L3: one state per service = teams don't collide\n│       └── payments/"
                                    },
                                    {
                                        "id": "tf-blk-2-1-code",
                                        "blockType": "code_example",
                                        "title": "Per-Environment Stack Execution",
                                        "codeLanguage": "bash",
                                        "content": "cd stacks/network\nterraform init -backend-config=\"key=network/prod.tfstate\"\nterraform plan -var-file=envs/prod.tfvars -out=tfplan"
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-2-2-comparison",
                                "sectionNumber": "2.2",
                                "title": "Directory-per-Stack vs Workspaces vs Terragrunt",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 2,
                                "blocks": [
                                    {
                                        "id": "tf-blk-2-2-comp",
                                        "blockType": "comparison",
                                        "title": "Stack Structuring Alternatives",
                                        "content": "1. Directory-per-Stack + tfvars per env (RECOMMENDED): One code path with explicit, reviewable per-env differences.\n2. Copy-pasted env directories: Danger — prod gets the fix while staging drifts silently.\n3. Workspaces as environments: Discouraged — workspaces share one backend and code path, making 'which env am I in?' invisible (official docs warn against workspaces-as-environments for serious workloads).\n4. Terragrunt: Automates directory-per-stack layout by generating backend config per directory when raw Terraform becomes repetitive."
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-2-3-data-sharing",
                                "sectionNumber": "2.3",
                                "title": "Inter-Stack Data Sharing Patterns",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 2,
                                "blocks": [
                                    {
                                        "id": "tf-blk-2-3-exp",
                                        "blockType": "explanation",
                                        "title": "Decoupling Stacks via Data Sources",
                                        "content": "Stacks consume each other via data sources, not merged state files. Prefer plain data sources (aws_subnets, aws_ssm_parameter) over terraform_remote_state — remote_state couples consumers to the producer's exact state layout and exposes all its outputs."
                                    },
                                    {
                                        "id": "tf-blk-2-3-code",
                                        "blockType": "code_example",
                                        "title": "Remote State vs Native Tag Lookups",
                                        "codeLanguage": "hcl",
                                        "content": "# Option A: Remote state read (tight coupling)\ndata \"terraform_remote_state\" \"network\" {\n  backend = \"s3\"\n  config = {\n    bucket = \"org-tfstate\"\n    key    = \"network/${var.environment}.tfstate\"\n    region = \"ap-south-1\"\n  }\n}\nlocals { private_subnets = data.terraform_remote_state.network.outputs.private_subnet_ids }\n\n# Option B: Plain data source lookup by tags (loose coupling - PREFERRED)\ndata \"aws_subnets\" \"private\" {\n  filter {\n    name   = \"vpc-id\"\n    values = [data.aws_vpc.main.id]\n  }\n  tags = { Tier = \"private\" }\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "tf-part-2",
                "partNumber": 2,
                "title": "Part 2 — Production State Management & Module Craft",
                "subtitle": "State Surgery, Declarative Refactoring, Module Mechanics & Standards",
                "chapters": [
                    {
                        "id": "tf-ch-3-state-surgery",
                        "chapterNumber": "Chapter 3",
                        "title": "State Management & Surgery",
                        "sections": [
                            {
                                "id": "tf-sec-3-1-backend",
                                "sectionNumber": "3.1",
                                "title": "Production S3 Remote Backend Configuration",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 2,
                                "blocks": [
                                    {
                                        "id": "tf-blk-3-1-code",
                                        "blockType": "code_example",
                                        "title": "Production S3 Backend Definition",
                                        "codeLanguage": "hcl",
                                        "content": "# stacks/*/backend.tf\nterraform {\n  required_version = \"~> 1.9\"\n  backend \"s3\" {\n    bucket       = \"org-tfstate-123456789012\"\n    key          = \"platform/prod.tfstate\"    # unique per stack+env\n    region       = \"ap-south-1\"\n    encrypt      = true\n    use_lockfile = true          # S3-native locking (TF >=1.10); older: dynamodb_table = \"tf-locks\"\n  }\n  required_providers {\n    aws = { source = \"hashicorp/aws\", version = \"~> 5.70\" }\n  }\n}"
                                    },
                                    {
                                        "id": "tf-blk-3-1-mech",
                                        "blockType": "mechanism",
                                        "title": "S3 Backend Governance & Security Rules",
                                        "content": "1. Bucket Creation: Created in the bootstrap stack with versioning enabled (state history = undo capability).\n2. Security: SSE-KMS encryption, Block Public Access, bucket policy restricting access strictly to CI roles and break-glass context.\n3. Lifecycle: Keep noncurrent versions ~90 days.\n4. Lock File: Commit .terraform.lock.hcl (provider checksums for reproducible CI); never commit .tfstate or .terraform/."
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-3-2-surgery",
                                "sectionNumber": "3.2",
                                "title": "State Surgery & Declarative Refactoring Commands",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "tf-blk-3-2-cmd",
                                        "blockType": "code_example",
                                        "title": "State Inspection & Emergency Surgery Commands",
                                        "codeLanguage": "bash",
                                        "content": "terraform state list                                  # State inventory\nterraform state show aws_db_instance.main             # Full recorded attributes\nterraform plan -refresh-only                          # Drift report (changes nothing)\nterraform apply -refresh-only                         # Accept reality into state\nterraform force-unlock <LOCK_ID>                      # Emergency unlock (confirm no live run first)"
                                    },
                                    {
                                        "id": "tf-blk-3-2-code",
                                        "blockType": "code_example",
                                        "title": "Declarative Import, Moved, and Removed Blocks",
                                        "codeLanguage": "hcl",
                                        "content": "# Adopt existing resource (TF >= 1.5)\nimport {\n  to = aws_s3_bucket.legacy\n  id = \"legacy-data-bucket\"\n}\n\n# Refactor without destroy/recreate (TF >= 1.1)\nmoved {\n  from = aws_instance.app\n  to   = module.app.aws_instance.this\n}\n\n# Remove from state WITHOUT destroying real resource (TF >= 1.7)\nremoved {\n  from = aws_dynamodb_table.handed_to_other_team\n  lifecycle { destroy = false }\n}"
                                    },
                                    {
                                        "id": "tf-blk-3-2-mech",
                                        "blockType": "mechanism",
                                        "title": "Declarative Blocks vs Imperative Commands",
                                        "content": "Declarative import, moved, and removed blocks show up in the plan, allowing refactors to be reviewed in pull requests like any change. Targeted applies (-target) are incident tools, not workflow defaults."
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "tf-ch-4-module-craft",
                        "chapterNumber": "Chapter 4",
                        "title": "Module Craft & Quality Engineering",
                        "sections": [
                            {
                                "id": "tf-sec-4-1-doctrine",
                                "sectionNumber": "4.1",
                                "title": "Module Design Doctrine & Input Validation",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "tf-blk-4-1-code",
                                        "blockType": "code_example",
                                        "title": "Typed Variables with Custom Validation Blocks",
                                        "codeLanguage": "hcl",
                                        "content": "# modules/ecs-service/variables.tf\nvariable \"name\" {\n  type        = string\n  description = \"Service name; becomes the family/ALB TG prefix.\"\n  validation {\n    condition     = can(regex(\"^[a-z][a-z0-9-]{2,28}$\", var.name))\n    error_message = \"Lowercase, digits, hyphens, 3-29 chars.\"\n  }\n}\n\nvariable \"container\" {\n  type = object({\n    image  = string\n    port   = number\n    cpu    = optional(number, 256)       # optional() with default value\n    memory = optional(number, 512)\n    env    = optional(map(string), {})\n  })\n}\n\nvariable \"desired_count\" {\n  type    = number\n  default = 2\n  validation {\n    condition     = var.desired_count >= 2\n    error_message = \"Production services must run at least 2 tasks (HA).\"\n  }\n}"
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-4-2-ecs-module",
                                "sectionNumber": "4.2",
                                "title": "Worked ECS Web Service Module Implementation",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "tf-blk-4-2-code",
                                        "blockType": "code_example",
                                        "title": "ECS Task Definition & Log Configuration",
                                        "codeLanguage": "hcl",
                                        "content": "# modules/ecs-service/main.tf\nlocals {\n  common_tags = {\n    Service     = var.name\n    Environment = var.environment\n    ManagedBy   = \"terraform\"\n  }\n}\n\nresource \"aws_ecs_task_definition\" \"this\" {\n  family                   = \"${var.name}-${var.environment}\"\n  requires_compatibilities = [\"FARGATE\"]\n  cpu                      = var.container.cpu\n  memory                   = var.container.memory\n  network_mode             = \"awsvpc\"\n  execution_role_arn       = aws_iam_role.execution.arn\n  task_role_arn            = aws_iam_role.task.arn\n  container_definitions = jsonencode([{\n    name         = var.name\n    image        = var.container.image\n    portMappings = [{ containerPort = var.container.port }]\n    environment  = [for k, v in var.container.env : { name = k, value = v }]\n    logConfiguration = {\n      logDriver = \"awslogs\"\n      options = {\n        awslogs-group         = aws_cloudwatch_log_group.this.name\n        awslogs-region        = data.aws_region.current.name\n        awslogs-stream-prefix = var.name\n      }\n    }\n  }])\n  tags = local.common_tags\n}"
                                    },
                                    {
                                        "id": "tf-blk-4-2-exp",
                                        "blockType": "explanation",
                                        "title": "Module Output Strategy",
                                        "content": "Only export attributes consumers wire into other resources (e.g. task_role_arn, target_group_arn, security_group_id). Avoid exporting entire resource objects, which couples callers to provider schemas."
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-4-3-versioning",
                                "sectionNumber": "4.3",
                                "title": "Module Versioning & Provider Isolation Standard",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "tf-blk-4-3-mech",
                                        "blockType": "mechanism",
                                        "title": "Module Abstraction & Versioning Rules",
                                        "content": "1. Abstraction Sizing: Wrap a clear purpose (e.g. ECS web service with logging, roles, alarms), not a single resource or a mega-environment.\n2. Software Versioning: Version modules using Git tags (git::https://github.com/org/tf-modules.git//ecs-service?ref=v2.3.1) or private registries.\n3. Provider Isolation: Never configure provider blocks inside reusable modules. Declare required_providers and let root modules pass providers."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "tf-part-3",
                "partNumber": 3,
                "title": "Part 3 — Language Patterns & Production Infrastructure Setups",
                "subtitle": "for_each, Dynamic Blocks, CIDR Math, Worked VPC & OIDC Infrastructure",
                "chapters": [
                    {
                        "id": "tf-ch-5-language-patterns",
                        "chapterNumber": "Chapter 5",
                        "title": "Advanced Language Patterns",
                        "sections": [
                            {
                                "id": "tf-sec-5-1-foreach",
                                "sectionNumber": "5.1",
                                "title": "for_each vs count & Index Churn Avoidance",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "tf-blk-5-1-exp",
                                        "blockType": "explanation",
                                        "title": "Why for_each Beats count for Collections",
                                        "content": "count identifies resources by array position [0, 1, 2]. Removing element 0 renames every subsequent resource, causing Terraform to plan destroy/recreate for all items. for_each keys resources by stable string name."
                                    },
                                    {
                                        "id": "tf-blk-5-1-code",
                                        "blockType": "code_example",
                                        "title": "Map-Based for_each Pattern",
                                        "codeLanguage": "hcl",
                                        "content": "variable \"buckets\" {\n  type = map(object({ versioning = optional(bool, true) }))\n  default = { logs = {}, artifacts = {}, backups = { versioning = true } }\n}\n\nresource \"aws_s3_bucket\" \"this\" {\n  for_each = var.buckets\n  bucket   = \"org-${each.key}-${var.environment}\"\n  tags     = { Name = each.key }\n}\n# Address: aws_s3_bucket.this[\"logs\"] (stable when \"artifacts\" is removed)"
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-5-2-dynamic",
                                "sectionNumber": "5.2",
                                "title": "Conditionals, Enable Patterns & Dynamic Blocks",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "tf-blk-5-2-code",
                                        "blockType": "code_example",
                                        "title": "Dynamic Blocks & Security Group Pattern",
                                        "codeLanguage": "hcl",
                                        "content": "resource \"aws_security_group\" \"app\" {\n  name_prefix = \"${var.name}-\"\n  vpc_id      = var.vpc_id\n  dynamic \"ingress\" {\n    for_each = var.ingress_rules\n    content {\n      from_port   = ingress.value.port\n      to_port     = ingress.value.port\n      protocol    = \"tcp\"\n      cidr_blocks = ingress.value.cidr_blocks\n    }\n  }\n  lifecycle { create_before_destroy = true }\n}"
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-5-3-cidr-math",
                                "sectionNumber": "5.3",
                                "title": "Expressions, Functions & CIDR Subnet Math",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "tf-blk-5-3-code",
                                        "blockType": "code_example",
                                        "title": "Deterministic Subnet Allocation via cidrsubnet",
                                        "codeLanguage": "hcl",
                                        "content": "resource \"aws_subnet\" \"private\" {\n  for_each          = { for i, az in var.azs : az => i }\n  vpc_id            = aws_vpc.main.id\n  availability_zone = each.key\n  cidr_block        = cidrsubnet(var.vpc_cidr, 4, each.value + 8)   # deterministic subnetting\n}"
                                    },
                                    {
                                        "id": "tf-blk-5-3-exp",
                                        "blockType": "explanation",
                                        "title": "Everyday Function Belt",
                                        "content": "Core functions: merge(), lookup(), try(), coalesce(), one(), toset(), jsonencode(), templatefile(), cidrsubnet(), format(), join(), split(), can()."
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-5-4-lifecycle",
                                "sectionNumber": "5.4",
                                "title": "Lifecycle Meta-Arguments & Safety Rails",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "tf-blk-5-4-code",
                                        "blockType": "code_example",
                                        "title": "Lifecycle Rails & Preconditions",
                                        "codeLanguage": "hcl",
                                        "content": "resource \"aws_db_instance\" \"main\" {\n  # ...\n  lifecycle {\n    prevent_destroy = true                     # Plan ERRORS instead of destroying prod DB\n    ignore_changes  = [password]               # Managed outside TF (rotation)\n    precondition {\n      condition     = var.multi_az || var.environment != \"prod\"\n      error_message = \"Production databases must be multi_az.\"\n    }\n  }\n}"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "tf-ch-6-worked-setups",
                        "chapterNumber": "Chapter 6",
                        "title": "Worked Infrastructure Setups",
                        "sections": [
                            {
                                "id": "tf-sec-6-1-network-stack",
                                "sectionNumber": "6.1",
                                "title": "Worked Setup A — The Network Stack",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "tf-blk-6-1-code",
                                        "blockType": "code_example",
                                        "title": "Production Network Stack Definition",
                                        "codeLanguage": "hcl",
                                        "content": "# stacks/network/main.tf\nmodule \"vpc\" {\n  source  = \"terraform-aws-modules/vpc/aws\"\n  version = \"5.13.0\"\n  name = \"core-${var.environment}\"\n  cidr = var.vpc_cidr\n  azs  = var.azs\n  private_subnets  = [for i in range(3) : cidrsubnet(var.vpc_cidr, 4, i)]\n  public_subnets   = [for i in range(3) : cidrsubnet(var.vpc_cidr, 8, i + 48)]\n  database_subnets = [for i in range(3) : cidrsubnet(var.vpc_cidr, 8, i + 56)]\n  enable_nat_gateway     = true\n  one_nat_gateway_per_az = var.environment == \"prod\"\n  single_nat_gateway     = var.environment != \"prod\"\n  enable_dns_hostnames   = true\n  enable_flow_log        = true\n  private_subnet_tags = {\n    Tier                              = \"private\"\n    \"kubernetes.io/role/internal-elb\" = \"1\"\n  }\n}\n\n# Gateway Endpoint for S3 (Eliminates NAT Gateway data charges)\nresource \"aws_vpc_endpoint\" \"s3\" {\n  vpc_id          = module.vpc.vpc_id\n  service_name    = \"com.amazonaws.${var.region}.s3\"\n  route_table_ids = module.vpc.private_route_table_ids\n}"
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-6-2-oidc-setup",
                                "sectionNumber": "6.2",
                                "title": "Worked Setup B — OIDC & Deploy Roles (Bootstrap)",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "tf-blk-6-2-code",
                                        "blockType": "code_example",
                                        "title": "OIDC Provider & CI/CD Role Generation",
                                        "codeLanguage": "hcl",
                                        "content": "# stacks/bootstrap/oidc.tf\nresource \"aws_iam_openid_connect_provider\" \"github\" {\n  url             = \"https://token.actions.githubusercontent.com\"\n  client_id_list  = [\"sts.amazonaws.com\"]\n  thumbprint_list = [\"6938fd4d98bab03faadb97b34396831e3780aea1\"]\n}\n\nmodule \"tf_roles\" {\n  source   = \"../../modules/tf-ci-role\"\n  for_each = { network = \"infra/network\", platform = \"infra/platform\" }\n  name        = \"tf-${each.key}\"\n  repo        = \"org/infrastructure\"\n  environment = \"infra-prod\"\n  plan_policy_arns  = [\"arn:aws:iam::aws:policy/ReadOnlyAccess\"]\n  apply_policy_json = file(\"${path.module}/policies/${each.key}-apply.json\")\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "tf-part-4",
                "partNumber": 4,
                "title": "Part 4 — Multi-Account, Secrets & Security",
                "subtitle": "Provider Aliasing, AssumeRole, Secrets Manager Slot Pattern & Drift Control",
                "chapters": [
                    {
                        "id": "tf-ch-7-multi-account",
                        "chapterNumber": "Chapter 7",
                        "title": "Multi-Account & Multi-Region Architecture",
                        "sections": [
                            {
                                "id": "tf-sec-7-1-providers",
                                "sectionNumber": "7.1",
                                "title": "Multi-Account Provider Aliasing & RAM Resource Sharing",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "tf-blk-7-1-code",
                                        "blockType": "code_example",
                                        "title": "Multi-Account & Multi-Region Provider Aliases",
                                        "codeLanguage": "hcl",
                                        "content": "provider \"aws\" {\n  region = var.region\n  assume_role { role_arn = \"arn:aws:iam::${var.workload_account_id}:role/tf-apply\" }\n  default_tags {\n    tags = { ManagedBy = \"terraform\", Environment = var.environment }\n  }\n}\n\nprovider \"aws\" {\n  alias  = \"network\"\n  region = var.region\n  assume_role { role_arn = \"arn:aws:iam::${var.network_account_id}:role/tf-apply\" }\n}\n\nprovider \"aws\" {\n  alias  = \"us\"\n  region = \"us-east-1\"\n}"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "tf-ch-8-secrets",
                        "chapterNumber": "Chapter 8",
                        "title": "Secrets Management & Sensitive Data",
                        "sections": [
                            {
                                "id": "tf-sec-8-1-rules",
                                "sectionNumber": "8.1",
                                "title": "Secrets Management & State Protection Rules",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "tf-blk-8-1-code",
                                        "blockType": "code_example",
                                        "title": "Secrets Manager Slot Pattern",
                                        "codeLanguage": "hcl",
                                        "content": "resource \"random_password\" \"db\" { length = 24; special = false }\nresource \"aws_secretsmanager_secret\" \"db\" { name = \"prod/orders/db\" }\nresource \"aws_secretsmanager_secret_version\" \"db\" {\n  secret_id     = aws_secretsmanager_secret.db.id\n  secret_string = random_password.db.result\n}\nresource \"aws_db_instance\" \"main\" {\n  manage_master_user_password = true      # Best: RDS native secret, password never enters state\n}"
                                    },
                                    {
                                        "id": "tf-blk-8-1-mech",
                                        "blockType": "mechanism",
                                        "title": "Secrets Protection Doctrine",
                                        "content": "1. Assume state contains secrets: Sensitive attributes appear in plaintext inside state files regardless of sensitive = true (sensitive only redacts CLI outputs).\n2. Slot Pattern: Terraform provisions the secret container slot, and services consume secrets at runtime via ARN.\n3. Prohibited Practices: Never commit .tfvars with secrets to version control or print secrets in CI logs."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "tf-part-5",
                "partNumber": 5,
                "title": "Part 5 — Testing, Pipelines & Field Wisdom",
                "subtitle": "Native HCL Testing, CI/CD Pipeline, Gotchas & One-Page Doctrine",
                "chapters": [
                    {
                        "id": "tf-ch-9-testing-pipeline",
                        "chapterNumber": "Chapter 9",
                        "title": "Testing, Policy & Pipeline Integration",
                        "sections": [
                            {
                                "id": "tf-sec-9-1-ladder",
                                "sectionNumber": "9.1",
                                "title": "The Quality Ladder & Native HCL Testing",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "tf-blk-9-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Validation & Policy Checks",
                                        "codeLanguage": "bash",
                                        "content": "terraform fmt -check -recursive      # Code formatting check\nterraform validate                   # Syntax and type validation\ntflint --recursive                   # Provider-aware linting\ncheckov -d . --quiet                 # Security policy-as-code"
                                    },
                                    {
                                        "id": "tf-blk-9-1-code",
                                        "blockType": "code_example",
                                        "title": "Native HCL Tests (tests/ecs_service.tftest.hcl)",
                                        "codeLanguage": "hcl",
                                        "content": "run \"prod_requires_two_tasks\" {\n  command = plan\n  variables {\n    name = \"t\"; environment = \"prod\"\n    desired_count = 1\n    container = { image = \"nginx\", port = 80 }\n  }\n  expect_failures = [var.desired_count]\n}\n\nrun \"creates_log_group\" {\n  command = plan\n  variables { name = \"t\"; environment = \"dev\"; container = { image = \"nginx\", port = 80 } }\n  assert {\n    condition     = aws_cloudwatch_log_group.this.retention_in_days >= 30\n    error_message = \"log retention must be set\"\n  }\n}"
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-9-2-pipeline",
                                "sectionNumber": "9.2",
                                "title": "CI/CD Pipeline Integration & Nightly Drift Detection",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "tf-blk-9-2-exp",
                                        "blockType": "explanation",
                                        "title": "Pipeline Integration & Drift Alarms",
                                        "content": "Wire all quality checks into the PR pipeline. Post generated plans as comments on PRs for team review. Gate applies behind protected environment approvals. Schedule a nightly 'terraform plan -detailed-exitcode' to detect drift (exit code 2 indicates drift)."
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "tf-ch-10-field-wisdom",
                        "chapterNumber": "Chapter 10",
                        "title": "Gotchas, Field Wisdom & Core Doctrine",
                        "sections": [
                            {
                                "id": "tf-sec-10-1-gotchas",
                                "sectionNumber": "10.1",
                                "title": "Terraform Field Wisdom & Destructive Warnings",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "tf-blk-10-1-trouble",
                                        "blockType": "troubleshooting",
                                        "title": "Field Gotchas Checklist",
                                        "content": "1. Watch for -/+ (forces replacement) in plans: Renaming RDS identifiers or changing EBS AZs forces recreation. Use create_before_destroy when intentional.\n2. Avoid explicit depends_on: It breaks implicit dependency graph optimizations and delays data source evaluations.\n3. Lock provider versions: Pin provider majors (~> 5.0) and commit .terraform.lock.hcl.\n4. Avoid null vs empty string confusion: null removes an argument; \"\" sets it empty."
                                    }
                                ]
                            },
                            {
                                "id": "tf-sec-10-2-doctrine",
                                "sectionNumber": "10.2",
                                "title": "The One-Page Production Doctrine & Health Metrics",
                                "sourceDocument": "Terraform-Production-Booklet.pdf",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "tf-blk-10-2-checklist",
                                        "blockType": "production_checklist",
                                        "title": "The Four Health Metrics of Terraform",
                                        "content": "1. Plan size for a typical change (small = well-cut stack boundaries).\n2. Time-to-apply duration (long = stack is too large).\n3. Drift incidents per month (lower = better operational discipline).\n4. Percentage of total infrastructure managed by Terraform."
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
    print("Built terraform_handbook.json")

# ==============================================================================
# 2. PYTHON HANDBOOK
# ==============================================================================
def build_python():
    handbook = {
        "id": "python-handbook",
        "stackId": "python",
        "title": "Python for DevOps & Language Engineering Handbook",
        "subtitle": "Language Core, OS Automation, APIs, boto3, Concurrency & Real Recipes",
        "version": "2026.2.0",
        "description": "Source-faithful, production-grade reference covering Environments, Core Data Structures, Files & Context Managers, Formats, OS & CLI, Retries, HTTP APIs, boto3 AWS Automation, Concurrency, Testing, Docker, Gotchas, and 5 Real-World Recipes from Python-for-DevOps-Booklet.pdf.",
        "parts": [
            {
                "id": "py-part-1",
                "partNumber": 1,
                "title": "Part 1 — The DevOps Toolkit",
                "subtitle": "Environments, Language Core, File System, Formats, OS, CLI & boto3",
                "chapters": [
                    {
                        "id": "py-ch-1-env",
                        "chapterNumber": "Chapter 1",
                        "title": "Environments, Dependencies & Project Hygiene",
                        "sections": [
                            {
                                "id": "py-sec-1-1-venv",
                                "sectionNumber": "1.1",
                                "title": "Virtual Environments & Package Hygiene",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "py-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Virtual Environment Setup & Fast Tooling",
                                        "codeLanguage": "bash",
                                        "content": "python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\\Scripts\\activate\npip install requests boto3\npip freeze > requirements.txt        # Pin exact versions for reproducible installs\npip install -r requirements.txt     # Restore anywhere\n# Modern fast alternative: uv (uv venv, uv pip install, uv run)"
                                    },
                                    {
                                        "id": "py-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "Environment Isolation Doctrine",
                                        "content": "Never install packages directly into system Python. One virtual environment per project guarantees independence. Distinguish loose version ranges in pyproject.toml (compatibility bounds) from lock files / frozen requirements.txt (exact reproducible deployments in CI/CD)."
                                    }
                                ]
                            },
                            {
                                "id": "py-sec-1-2-script-guard",
                                "sectionNumber": "1.2",
                                "title": "Script Execution, Shebangs & Guard Patterns",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "py-blk-1-2-code",
                                        "blockType": "code_example",
                                        "title": "Entry-Point Guard & Module Execution",
                                        "codeLanguage": "python",
                                        "content": "#!/usr/bin/env python3\nimport sys\n\ndef main():\n    print(f\"Running on Python {sys.version_info.major}.{sys.version_info.minor}\")\n\nif __name__ == \"__main__\":   # Runs when executed directly, not when imported\n    main()\n\n# CLI shortcut: python -m module (e.g. python -m http.server 8080, python -m json.tool f.json)"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-2-core",
                        "chapterNumber": "Chapter 2",
                        "title": "Language Core — The 20% You Use Constantly",
                        "sections": [
                            {
                                "id": "py-sec-2-1-data-structures",
                                "sectionNumber": "2.1",
                                "title": "Essential Data Structures & Selection Criteria",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "py-blk-2-1-exp",
                                        "blockType": "explanation",
                                        "title": "Core Data Structures Overview",
                                        "content": "1. list: Ordered, mutable sequence.\n2. tuple: Immutable sequence (used for dict keys, immutable records).\n3. dict: Insertion-ordered key-value map (O(1) lookup, workhorse of Python).\n4. set: Unordered collection of unique items (O(1) membership tests via 'in')."
                                    },
                                    {
                                        "id": "py-blk-2-1-code",
                                        "blockType": "code_example",
                                        "title": "Comprehensions & Unpacking Patterns",
                                        "codeLanguage": "python",
                                        "content": "servers = [\"web1\", \"web2\", \"db1\"]\ntags = {\"env\": \"prod\", \"team\": \"platform\"}\n\n# Comprehensions — idiomatic transform & filter\nweb = [s for s in servers if s.startswith(\"web\")]\nupper_tags = {k: v.upper() for k, v in tags.items()}\nunique_ips = {line.split()[0] for line in log_lines}   # Set comprehension dedupes\n\n# Unpacking & swapping\nhost, port = \"10.0.0.1:22\".split(\":\")\nfirst, *rest = servers\na, b = b, a"
                                    }
                                ]
                            },
                            {
                                "id": "py-sec-2-2-dicts-fstrings",
                                "sectionNumber": "2.2",
                                "title": "Dictionary Patterns, f-strings & Type Hints",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "py-blk-2-2-code",
                                        "blockType": "code_example",
                                        "title": "Safe Dict Manipulations & Formatting",
                                        "codeLanguage": "python",
                                        "content": "# Safe dict access\nenv = tags.get(\"env\", \"dev\")            # Default instead of KeyError\ntags.setdefault(\"owner\", \"unknown\")      # Insert default if missing\nmerged = {**defaults, **overrides}       # Merge dicts (or defaults | overrides in 3.9+)\n\n# f-strings formatting\nprint(f\"{host}:{port}\")\nprint(f\"{pct:.1f}%\")                      # Floating point precision\nprint(f\"{count=}\")                       # Debug shorthand: count=42\nprint(f\"{name:<20}{status:>8}\")          # Table column alignment\n\n# Iteration & generator helpers\nfor i, s in enumerate(servers, start=1): ...\nfor host, ip in zip(hosts, ips): ...\nif any(s.startswith(\"db\") for s in servers): ...     # Short-circuit evaluation\ntotal_size = sum(x[\"size\"] for x in objects)         # Generator expression (tiny RAM)"
                                    },
                                    {
                                        "id": "py-blk-2-2-code2",
                                        "blockType": "code_example",
                                        "title": "Dataclasses for Structured Records",
                                        "codeLanguage": "python",
                                        "content": "from dataclasses import dataclass, field\n\n@dataclass\nclass Instance:\n    id: str\n    state: str\n    tags: dict = field(default_factory=dict)   # NEVER tags: dict = {} (shared default bug!)"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-3-files-paths",
                        "chapterNumber": "Chapter 3",
                        "title": "Files, Paths & Context Managers",
                        "sections": [
                            {
                                "id": "py-sec-3-1-pathlib",
                                "sectionNumber": "3.1",
                                "title": "Path Operations with pathlib & Context Managers",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "py-blk-3-1-code",
                                        "blockType": "code_example",
                                        "title": "pathlib Usage & Line-by-Line Streaming",
                                        "codeLanguage": "python",
                                        "content": "from pathlib import Path\n\ncfg = Path(\"/etc/myapp\") / \"config.yaml\"       # Joining with /\nif cfg.exists() and cfg.is_file():\n    text = cfg.read_text()                      # One-liner for small files\n\n# Stream large files line-by-line (10 GB file in tiny RAM)\nwith open(\"/var/log/app.log\") as f:\n    for line in f:\n        if \"ERROR\" in line:\n            print(line, end=\"\")"
                                    }
                                ]
                            },
                            {
                                "id": "py-sec-3-2-atomic-writes",
                                "sectionNumber": "3.2",
                                "title": "Atomic File Writes & shutil Utilities",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "py-blk-3-2-code",
                                        "blockType": "code_example",
                                        "title": "Atomic Write Pattern & shutil Operations",
                                        "codeLanguage": "python",
                                        "content": "import os, tempfile, shutil\n\ndef atomic_write(path, data):\n    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))\n    with os.fdopen(fd, \"w\") as f:\n        f.write(data)\n        f.flush(); os.fsync(f.fileno())\n    os.replace(tmp, path)   # Atomic replace on same filesystem\n\n# Useful shutil tools: copy2 (preserves metadata), rmtree, disk_usage, which"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-4-formats",
                        "chapterNumber": "Chapter 4",
                        "title": "Data Formats — JSON, YAML, CSV, TOML, INI",
                        "sections": [
                            {
                                "id": "py-sec-4-1-formats",
                                "sectionNumber": "4.1",
                                "title": "JSON, YAML, CSV & TOML Processing Rules",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "py-blk-4-1-code",
                                        "blockType": "code_example",
                                        "title": "JSON & PyYAML Safe Loading",
                                        "codeLanguage": "python",
                                        "content": "import json, yaml, csv\n\n# JSON\ndata = json.loads(response_text)\nprint(json.dumps(data, indent=2, sort_keys=True))\n\n# YAML — ALWAYS use safe_load (load executes arbitrary code!)\nwith open(\"deploy.yaml\") as f:\n    docs = list(yaml.safe_load_all(f))    # Handles multi-document '---' K8s manifests\n\n# CSV — dict reader\nwith open(\"inventory.csv\", newline=\"\") as f:\n    for row in csv.DictReader(f):\n        print(row[\"hostname\"], row[\"ip\"])"
                                    },
                                    {
                                        "id": "py-blk-4-1-trouble",
                                        "blockType": "troubleshooting",
                                        "title": "YAML Parsing Gotchas",
                                        "content": "Watch out for unquoted boolean values: country codes like 'no' become False (the Norway problem). Quotes around strings like 'no', 'yes', 'on', 'off' are mandatory in YAML 1.1."
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-5-os-sys",
                        "chapterNumber": "Chapter 5",
                        "title": "OS Interaction — subprocess, os, sys, signals",
                        "sections": [
                            {
                                "id": "py-sec-5-1-subprocess",
                                "sectionNumber": "5.1",
                                "title": "Subprocess Execution & Security",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "py-blk-5-1-code",
                                        "blockType": "code_example",
                                        "title": "Safe subprocess.run Execution Pattern",
                                        "codeLanguage": "python",
                                        "content": "import subprocess, json\n\n# PASS A LIST, NOT A STRING (prevents shell=True injection vulnerabilities)\nresult = subprocess.run(\n    [\"kubectl\", \"get\", \"pods\", \"-n\", \"prod\", \"-o\", \"json\"],\n    capture_output=True, text=True, timeout=30, check=False\n)\n\nif result.returncode != 0:\n    raise RuntimeError(f\"kubectl failed: {result.stderr.strip()}\")\n\npods = json.loads(result.stdout)"
                                    },
                                    {
                                        "id": "py-blk-5-1-code2",
                                        "blockType": "code_example",
                                        "title": "Signal Handling for Graceful Container Shutdown",
                                        "codeLanguage": "python",
                                        "content": "import signal, sys, logging\n\ndef shutdown(signum, frame):\n    logging.info(\"SIGTERM received; draining active connections...\")\n    sys.exit(0)\n\nsignal.signal(signal.SIGTERM, shutdown)\nsignal.signal(signal.SIGINT, shutdown)     # Ctrl-C"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-6-cli-logging",
                        "chapterNumber": "Chapter 6",
                        "title": "Building Real CLI Tools — argparse & logging",
                        "sections": [
                            {
                                "id": "py-sec-6-1-argparse-logging",
                                "sectionNumber": "6.1",
                                "title": "argparse Subcommands & Structured Logging",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "py-blk-6-1-code",
                                        "blockType": "code_example",
                                        "title": "argparse & Logging Infrastructure",
                                        "codeLanguage": "python",
                                        "content": "import argparse, logging\n\nlogging.basicConfig(\n    level=logging.INFO,\n    format=\"%(asctime)s %(levelname)s %(name)s: %(message)s\"\n)\nlog = logging.getLogger(\"deployer\")\n\nparser = argparse.ArgumentParser(description=\"Deployment CLI\")\nsub = parser.add_subparsers(dest=\"cmd\", required=True)\nd = sub.add_parser(\"deploy\")\nd.add_argument(\"service\")\nd.add_argument(\"--env\", choices=[\"dev\", \"staging\", \"prod\"], default=\"dev\")\nd.add_argument(\"--dry-run\", action=\"store_true\")\n\nargs = parser.parse_args()\nlog.info(\"deploying %s to %s (dry_run=%s)\", args.service, args.env, args.dry_run)"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-7-retries",
                        "chapterNumber": "Chapter 7",
                        "title": "Errors, Retries & Robustness",
                        "sections": [
                            {
                                "id": "py-sec-7-1-exponential-backoff",
                                "sectionNumber": "7.1",
                                "title": "Exponential Backoff + Jitter Retry Algorithm",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "py-blk-7-1-code",
                                        "blockType": "code_example",
                                        "title": "Robust Retry Snippet with Backoff & Jitter",
                                        "codeLanguage": "python",
                                        "content": "import time, random, logging\n\ndef retry(fn, attempts=5, base=0.5, exc=(Exception,)):\n    for i in range(attempts):\n        try:\n            return fn()\n        except exc as e:\n            if i == attempts - 1:\n                raise\n            sleep = base * (2 ** i) + random.uniform(0, 0.3)   # Exponential backoff + jitter\n            logging.warning(\"attempt %d failed (%s); retrying in %.1fs\", i + 1, e, sleep)\n            time.sleep(sleep)"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-8-http-boto3",
                        "chapterNumber": "Chapter 8",
                        "title": "HTTP, APIs & boto3 AWS Automation",
                        "sections": [
                            {
                                "id": "py-sec-8-1-requests",
                                "sectionNumber": "8.1",
                                "title": "Production HTTP Requests with Sessions & Timeouts",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "py-blk-8-1-code",
                                        "blockType": "code_example",
                                        "title": "requests Session & Exception Rules",
                                        "codeLanguage": "python",
                                        "content": "import requests\n\ns = requests.Session()                      # Reuses underlying TCP connections\ns.headers[\"Authorization\"] = f\"Bearer {token}\"\n\n# Non-negotiable rules: ALWAYS set timeout, ALWAYS call raise_for_status()\nr = s.get(\"https://api.github.com/repos/org/app/deployments\", timeout=(3, 10))\nr.raise_for_status()                        # Raises HTTPError on 4xx/5xx\ndeployments = r.json()"
                                    }
                                ]
                            },
                            {
                                "id": "py-sec-8-2-boto3",
                                "sectionNumber": "8.2",
                                "title": "boto3 AWS Automation, Pagination & Errors",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "py-blk-8-2-code",
                                        "blockType": "code_example",
                                        "title": "boto3 Paginator & ClientError Handling",
                                        "codeLanguage": "python",
                                        "content": "import boto3\nfrom botocore.config import Config\nfrom botocore.exceptions import ClientError\n\nsession = boto3.Session(region_name=\"ap-south-1\")\nec2 = session.client(\"ec2\", config=Config(retries={\"mode\": \"adaptive\", \"max_attempts\": 8}))\n\n# Paginator pattern — never trust single API calls\npaginator = ec2.get_paginator(\"describe_instances\")\nfor page in paginator.paginate(Filters=[{\"Name\": \"instance-state-name\", \"Values\": [\"running\"]}]):\n    for res in page[\"Reservations\"]:\n        for inst in res[\"Instances\"]:\n            print(inst[\"InstanceId\"])"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-9-concurrency-testing",
                        "chapterNumber": "Chapter 9",
                        "title": "Concurrency, Testing & Dockerization",
                        "sections": [
                            {
                                "id": "py-sec-9-1-concurrency",
                                "sectionNumber": "9.1",
                                "title": "ThreadPoolExecutor & Asyncio Decisions",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "py-blk-9-1-code",
                                        "blockType": "code_example",
                                        "title": "ThreadPoolExecutor Parallel Probing",
                                        "codeLanguage": "python",
                                        "content": "from concurrent.futures import ThreadPoolExecutor, as_completed\nimport requests\n\ndef check(host):\n    return host, requests.get(f\"https://{host}/health\", timeout=5).ok\n\nwith ThreadPoolExecutor(max_workers=20) as pool:\n    futures = {pool.submit(check, h): h for h in hosts}\n    for fut in as_completed(futures):\n        host, ok = fut.result()\n        print(f\"{host}: {'UP' if ok else 'DOWN'}\")"
                                    }
                                ]
                            },
                            {
                                "id": "py-sec-9-2-testing-docker",
                                "sectionNumber": "9.2",
                                "title": "pytest, Mocking & Production Dockerfile",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "py-blk-9-2-code",
                                        "blockType": "code_example",
                                        "title": "Production Multi-Stage Dockerfile",
                                        "codeLanguage": "dockerfile",
                                        "content": "FROM python:3.12-slim\nENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY src/ ./src/\nRUN useradd -m app\nUSER app\nCMD [\"python\", \"-m\", \"mytool.cli\"]   # JSON array exec-form passes signals to PID 1"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "py-part-2",
                "partNumber": 2,
                "title": "Part 2 — Recipes, Q&A & Production Checklist",
                "subtitle": "5 Pocket Recipes, DevOps Interview Q&A & Code Readiness Checklist",
                "chapters": [
                    {
                        "id": "py-ch-10-recipes",
                        "chapterNumber": "Chapter 10",
                        "title": "Five Practical DevOps Recipes",
                        "sections": [
                            {
                                "id": "py-sec-10-1-recipes-all",
                                "sectionNumber": "10.1",
                                "title": "Production DevOps Recipes",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 11,
                                "blocks": [
                                    {
                                        "id": "py-blk-10-1-code",
                                        "blockType": "code_example",
                                        "title": "Log Summarizer Recipe (sys.stdin & Counter)",
                                        "codeLanguage": "python",
                                        "content": "import re, sys\nfrom collections import Counter\n\npat = re.compile(r'^(?P<ip>\\S+) .* \"(?P<method>\\w+) (?P<path>\\S+).*\" (?P<code>\\d{3})')\ncodes, paths = Counter(), Counter()\n\nfor line in sys.stdin:\n    if m := pat.match(line):\n        codes[m[\"code\"]] += 1\n        if m[\"code\"].startswith(\"5\"):\n            paths[m[\"path\"]] += 1\n\nprint(\"status:\", dict(codes.most_common()))\nprint(\"top failing paths:\", paths.most_common(5))"
                                    },
                                    {
                                        "id": "py-blk-10-2-code",
                                        "blockType": "code_example",
                                        "title": "Snapshot Janitor Recipe (boto3 & Age Math)",
                                        "codeLanguage": "python",
                                        "content": "import boto3\nfrom datetime import datetime, timedelta, timezone\n\ncutoff = datetime.now(timezone.utc) - timedelta(days=30)\nec2 = boto3.client(\"ec2\")\nfor page in ec2.get_paginator(\"describe_snapshots\").paginate(OwnerIds=[\"self\"]):\n    for snap in page[\"Snapshots\"]:\n        if snap[\"StartTime\"] < cutoff:\n            print(f\"Deleting old snapshot {snap['SnapshotId']}\")\n            # ec2.delete_snapshot(SnapshotId=snap[\"SnapshotId\"])"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "py-ch-11-interview",
                        "chapterNumber": "Chapter 11",
                        "title": "DevOps Python Interview Masterclass",
                        "sections": [
                            {
                                "id": "py-sec-11-1-qa",
                                "sectionNumber": "11.1",
                                "title": "DevOps Interview Questions & Core Engineering Answers",
                                "sourceDocument": "Python-for-DevOps-Booklet.pdf",
                                "sourcePage": 12,
                                "blocks": [
                                    {
                                        "id": "py-blk-11-1-q1",
                                        "blockType": "interview_question",
                                        "title": "subprocess.run list vs string with shell=True",
                                        "content": "Why pass a list to subprocess.run instead of a string with shell=True?",
                                        "metadataJson": json.dumps({
                                            "question": "Why pass a list to subprocess.run instead of a string with shell=True?",
                                            "answer": "A list execs the binary directly with argv without shell parsing, preventing command injection attacks when handling external variables. shell=True routes input through /bin/sh, exposing the script to metacharacter injection (; rm -rf)."
                                        })
                                    },
                                    {
                                        "id": "py-blk-11-1-q2",
                                        "blockType": "interview_question",
                                        "title": "Graceful Shutdown in Kubernetes Containers",
                                        "content": "How do you handle graceful shutdown for a Python app running in Kubernetes?",
                                        "metadataJson": json.dumps({
                                            "question": "How do you handle graceful shutdown for a Python app running in Kubernetes?",
                                            "answer": "Register a SIGTERM signal handler using signal.signal(signal.SIGTERM, handler). Upon receiving SIGTERM, stop accepting new requests, complete or safely abort in-flight work, flush logs, and exit 0 within the pod terminationGracePeriodSeconds before SIGKILL arrives."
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
    with open(os.path.join(OUT_DIR, "python_handbook.json"), "w", encoding="utf-8") as f:
        json.dump(handbook, f, indent=2)
    print("Built python_handbook.json")

# ==============================================================================
# 3. JAVA HANDBOOK
# ==============================================================================
def build_java():
    handbook = {
        "id": "java-handbook",
        "stackId": "java",
        "title": "DSA and Core Programming in Java — Complete Track",
        "subtitle": "Complete Track Compendium, Phases 1 to 5",
        "version": "2026.2.0",
        "description": "Complete track compendium covering JVM Memory Model, Bytecode Execution, Generics & Type Erasure, Contiguous Memory & Cache Locality, ArrayList vs LinkedList, Stacks & Queues, Hashing & HashDoS defenses, Trees, Balanced Rotations, Heaps, Tries, Graphs, Sorting & JDK TimSort, Binary Search, Divide & Conquer, Dynamic Programming, Greedy, Concurrency & JMM, Amortized Analysis, Space-Time Trade-offs, Capstone LRU Cache & Token-Bucket Rate Limiter, and Big-O Quick Reference from DSA-Java-Complete-Track-Phases1-5.pdf.",
        "parts": [
            {
                "id": "java-part-1",
                "partNumber": 1,
                "title": "Phase 1 — Core Programming Foundations",
                "subtitle": "JVM Memory Layout, Bytecode Execution, Recursion, OOP & Generics Erasure",
                "chapters": [
                    {
                        "id": "java-ch-1-foundations",
                        "chapterNumber": "Phase 1",
                        "title": "JVM Memory Model & Execution Mechanics",
                        "sections": [
                            {
                                "id": "java-sec-1-1-memory",
                                "sectionNumber": "1.1",
                                "title": "Memory Model: Stack, Heap, Reference Handles & GC",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "java-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "JVM Process Memory Architecture",
                                        "content": "One JVM process contains per-thread stacks holding stack frames (local variables, freed on return, controlled via -Xss) and one shared heap holding every object (header of mark word + class pointer, followed by fields; -Xmx, managed by Garbage Collection). Primitives hold raw bits; reference variables hold handles to heap objects. Java always passes arguments by value — mutating an object through a copied reference modifies the shared object, while reassigning the reference variable does not."
                                    },
                                    {
                                        "id": "java-blk-1-1-mech",
                                        "blockType": "mechanism",
                                        "title": "Container OOMKilled Risks",
                                        "content": "Heap memory (-Xmx) is NOT total JVM memory. Metaspace, thread stacks, JIT code caches, and native buffers occupy additional memory. Setting -Xmx equal to a Kubernetes pod limit results in container OOMKilled incidents."
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-1-2-execution",
                                "sectionNumber": "1.2",
                                "title": "Bytecode Execution & JIT Compiler Mechanics",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "java-blk-1-2-exp",
                                        "blockType": "explanation",
                                        "title": "Bytecode & JIT Tiering",
                                        "content": "javac compiles Java source into portable bytecode. At runtime, the JVM interprets bytecode, profiles execution, and JIT-compiles hot paths into native machine code (tiered compilation C1/C2 with deoptimization rollback)."
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-1-5-generics",
                                "sectionNumber": "1.5",
                                "title": "Generics, Type Erasure & Primitive Memory Inflation",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "java-blk-1-5-code",
                                        "blockType": "code_example",
                                        "title": "Generics & Bounded Type Parameters",
                                        "codeLanguage": "java",
                                        "content": "List<PodSpec> specs = new ArrayList<>();          // Diamond infers type\nspecs.add(new PodSpec(\"api\", 8080));\nPodSpec first = specs.get(0);                     // No cast needed\n\n// Bounded type parameter\nstatic <T extends Comparable<T>> T max(List<T> xs) {\n    T best = xs.get(0);\n    for (T x : xs) if (x.compareTo(best) > 0) best = x;\n    return best;\n}"
                                    },
                                    {
                                        "id": "java-blk-1-5-mech",
                                        "blockType": "mechanism",
                                        "title": "Type Erasure & Primitive Boxed Memory Inflation",
                                        "content": "The compiler checks generic constraints and erases type parameters into raw types with checkcast bytecode. Because primitive type parameters are disallowed (List<int> is illegal), List<Integer> holds wrapper objects. Each Integer object incurs 16 bytes of header/padding overhead for 4 bytes of data payload scattered across heap memory. An int[] of 1,000,000 items requires 4 MB contiguous memory; List<Integer> requires 20 MB+ fragmented across the heap."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "java-part-2",
                "partNumber": 2,
                "title": "Phase 2 — Foundational Data Structures",
                "subtitle": "Contiguous Memory, ArrayList vs LinkedList, Ring Buffers & Hashing",
                "chapters": [
                    {
                        "id": "java-ch-2-arrays-lists",
                        "chapterNumber": "Phase 2",
                        "title": "Arrays, Dynamic Lists & Cache Locality",
                        "sections": [
                            {
                                "id": "java-sec-2-1-arrays",
                                "sectionNumber": "2.1",
                                "title": "Arrays, Strings & CPU Cache Locality",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "java-blk-2-1-exp",
                                        "blockType": "explanation",
                                        "title": "Contiguous Memory & 64-Byte Cache Lines",
                                        "content": "An array is a single contiguous heap block. Reading a[i] calculates base address + i * width in O(1) arithmetic. CPUs fetch memory in 64-byte cache lines and prefetch sequential access, making array iteration 10x-100x faster in wall-clock time than chasing scattered node pointers."
                                    },
                                    {
                                        "id": "java-blk-2-1-code",
                                        "blockType": "code_example",
                                        "title": "StringBuilder vs String Concatenation",
                                        "codeLanguage": "java",
                                        "content": "// BAD: s += x in loop copies whole string every pass -> O(n^2)\n// GOOD: StringBuilder growable array -> O(n)\nStringBuilder sb = new StringBuilder();\nfor (String line : lines) sb.append(line).append('\\n');\nString report = sb.toString();"
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-2-2-arraylist",
                                "sectionNumber": "2.2",
                                "title": "ArrayList vs LinkedList Mechanics",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "java-blk-2-2-code",
                                        "blockType": "code_example",
                                        "title": "Simplified DynamicArray Implementation",
                                        "codeLanguage": "java",
                                        "content": "final class DynamicArray {\n    private int[] data = new int[8];\n    private int size = 0;\n    void add(int v) {\n        if (size == data.length) {           // Full: grow by 1.5x and copy\n            int[] bigger = new int[data.length + (data.length >> 1)];\n            System.arraycopy(data, 0, bigger, 0, size);\n            data = bigger;\n        }\n        data[size++] = v;\n    }\n    int get(int i) { return data[i]; }\n}"
                                    },
                                    {
                                        "id": "java-blk-2-2-comp",
                                        "blockType": "comparison",
                                        "title": "ArrayList vs LinkedList Verdict",
                                        "content": "ArrayList: O(1) get, O(1) amortized add at end. High cache locality.\nLinkedList: Doubly linked nodes (24 extra bytes pointer overhead per element). Indexed access is an O(n) cache-miss pointer walk.\nVerdict: ArrayList wins nearly always in production."
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-2-3-queues",
                                "sectionNumber": "2.3",
                                "title": "Stacks, Queues & Ring Buffers",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "java-blk-2-3-code",
                                        "blockType": "code_example",
                                        "title": "ArrayDeque Stack & Queue Operations",
                                        "codeLanguage": "java",
                                        "content": "// Deque as LIFO Stack\nDeque<String> stack = new ArrayDeque<>();\nstack.push(\"a\"); stack.push(\"b\");\nstack.pop();                                    // \"b\"\n\n// Deque as FIFO Queue\nDeque<String> queue = new ArrayDeque<>();\nqueue.offer(\"job1\"); queue.offer(\"job2\");\nqueue.poll();                                   // \"job1\""
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-2-4-hashing",
                                "sectionNumber": "2.4",
                                "title": "Hashing Mechanics & HashMap Internals",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "java-blk-2-4-exp",
                                        "blockType": "explanation",
                                        "title": "HashMap Indexing & Java 8 Red-Black Tree Treeification",
                                        "content": "HashMap uses an array of buckets sized to powers of two, indexing via (n - 1) & hash. Collisions use chaining. In Java 8+, chains exceeding length 8 convert into Red-Black trees, capping worst-case bucket lookups at O(log n) as a HashDoS defense."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "java-part-3",
                "partNumber": 3,
                "title": "Phase 3 — Trees and Graphs",
                "subtitle": "BST Traversals, AVL/Red-Black Rotations, Heaps, Tries & Graph Algorithms",
                "chapters": [
                    {
                        "id": "java-ch-3-trees",
                        "chapterNumber": "Phase 3",
                        "title": "Trees, Heaps, Tries & Graph Search",
                        "sections": [
                            {
                                "id": "java-sec-3-1-bst",
                                "sectionNumber": "3.1",
                                "title": "Binary Trees, BSTs & Rotations",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "java-blk-3-1-exp",
                                        "blockType": "explanation",
                                        "title": "BST Invariant & Degraded Trees",
                                        "content": "BST Invariant: Left subtree keys < Node key < Right subtree keys. In-order traversal yields sorted order. Sorted inputs degrade unbalanced BSTs into O(n) right-skewed chains, necessitating balanced trees (AVL / Red-Black) with rotations."
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-3-3-heaps",
                                "sectionNumber": "3.3",
                                "title": "Heaps, Priority Queues & Top-K Pattern",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "java-blk-3-3-code",
                                        "blockType": "code_example",
                                        "title": "Array-Backed MinHeap Implementation",
                                        "codeLanguage": "java",
                                        "content": "final class MinHeap {\n    private final int[] a = new int[1024]; private int size = 0;\n    void offer(int v) {\n        a[size] = v; int i = size++;\n        while (i > 0 && a[i] < a[(i - 1) / 2]) { swap(i, (i - 1) / 2); i = (i - 1) / 2; }\n    }\n    int poll() {\n        int top = a[0]; a[0] = a[--size]; int i = 0;\n        while (true) {\n            int l = 2 * i + 1, r = l + 1, m = i;\n            if (l < size && a[l] < a[m]) m = l;\n            if (r < size && a[r] < a[m]) m = r;\n            if (m == i) return top;\n            swap(i, m); i = m;\n        }\n    }\n    private void swap(int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }\n}"
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-3-5-graphs",
                                "sectionNumber": "3.5",
                                "title": "Graphs: BFS, DFS, Dijkstra & Topological Sort",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "java-blk-3-5-code",
                                        "blockType": "code_example",
                                        "title": "Topological Sort (Kahn's In-Degree Queue Algorithm)",
                                        "codeLanguage": "java",
                                        "content": "static List<String> topoOrder(Map<String, List<String>> deps) {\n    Map<String, Integer> inDeg = new HashMap<>();\n    Map<String, List<String>> dependents = new HashMap<>();\n    for (String s : deps.keySet()) { inDeg.putIfAbsent(s, 0); dependents.putIfAbsent(s, new ArrayList<>()); }\n    for (var e : deps.entrySet())\n        for (String d : e.getValue()) {\n            dependents.get(d).add(e.getKey());\n            inDeg.merge(e.getKey(), 1, Integer::sum);\n        }\n    Deque<String> ready = new ArrayDeque<>();\n    inDeg.forEach((s, d) -> { if (d == 0) ready.offer(s); });\n    List<String> order = new ArrayList<>();\n    while (!ready.isEmpty()) {\n        String s = ready.poll(); order.add(s);\n        for (String dep : dependents.get(s))\n            if (inDeg.merge(dep, -1, Integer::sum) == 0) ready.offer(dep);\n    }\n    if (order.size() < inDeg.size()) throw new IllegalStateException(\"cycle detected\");\n    return order;\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "java-part-4",
                "partNumber": 4,
                "title": "Phase 4 — Algorithm Techniques",
                "subtitle": "Sorting, Binary Search, Divide & Conquer, Dynamic Programming & Greedy",
                "chapters": [
                    {
                        "id": "java-ch-4-algos",
                        "chapterNumber": "Phase 4",
                        "title": "Sorting, Binary Search & Dynamic Programming",
                        "sections": [
                            {
                                "id": "java-sec-4-1-sort",
                                "sectionNumber": "4.1",
                                "title": "Sorting Algorithms & JDK Architecture",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 10,
                                "blocks": [
                                    {
                                        "id": "java-blk-4-1-exp",
                                        "blockType": "explanation",
                                        "title": "JDK Dual-Pivot Quicksort vs TimSort",
                                        "content": "Arrays.sort(int[]) uses Dual-Pivot Quicksort (fast, unstable, primitives). Arrays.sort(Object[]) uses TimSort (stable Merge Sort variant detecting existing runs). For object sorting, stability ensures equal key ordering is preserved."
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-4-2-bsearch",
                                "sectionNumber": "4.2",
                                "title": "Binary Search & Invariant Discipline",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 10,
                                "blocks": [
                                    {
                                        "id": "java-blk-4-2-code",
                                        "blockType": "code_example",
                                        "title": "Lower-Bound Binary Search (firstAtLeast)",
                                        "codeLanguage": "java",
                                        "content": "static int firstAtLeast(int[] a, int target) {\n    int lo = 0, hi = a.length;\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;             // Overflow-safe midpoint\n        if (a[mid] >= target) hi = mid;\n        else lo = mid + 1;\n    }\n    return lo;\n}"
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-4-4-dp",
                                "sectionNumber": "4.4",
                                "title": "Dynamic Programming: Memoization & Tabulation",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 11,
                                "blocks": [
                                    {
                                        "id": "java-blk-4-4-code",
                                        "blockType": "code_example",
                                        "title": "Fibonacci Memoization vs Tabulation",
                                        "codeLanguage": "java",
                                        "content": "// Memoization (Top-Down)\nstatic final Map<Integer, Long> memo = new HashMap<>();\nstatic long fib(int n) {\n    if (n < 2) return n;\n    return memo.computeIfAbsent(n, k -> fib(k - 1) + fib(k - 2));\n}\n\n// Tabulation (Bottom-Up, O(1) space)\nstatic long fibTab(int n) {\n    long a = 0, b = 1;\n    for (int i = 2; i <= n; i++) { long c = a + b; a = b; b = c; }\n    return n == 0 ? 0 : b;\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "java-part-5",
                "partNumber": 5,
                "title": "Phase 5 — Advanced Systems & Capstone",
                "subtitle": "Concurrency, Amortized Analysis, Capstone LRU & Rate Limiter, Big-O Table",
                "chapters": [
                    {
                        "id": "java-ch-5-concurrency-capstone",
                        "chapterNumber": "Phase 5",
                        "title": "Concurrency, Amortized Analysis & Capstone Systems",
                        "sections": [
                            {
                                "id": "java-sec-5-1-concurrency",
                                "sectionNumber": "5.1",
                                "title": "Java Concurrency, CAS & Lock Ordering",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 13,
                                "blocks": [
                                    {
                                        "id": "java-blk-5-1-code",
                                        "blockType": "code_example",
                                        "title": "AtomicInteger CAS vs synchronized",
                                        "codeLanguage": "java",
                                        "content": "// Lock-Free Atomic Counter (Optimistic CAS)\nAtomicInteger hits = new AtomicInteger();\nhits.incrementAndGet();\n\n// Pessimistic Synchronization\nsynchronized void increment() { count++; }"
                                    }
                                ]
                            },
                            {
                                "id": "java-sec-5-4-capstone",
                                "sectionNumber": "5.4",
                                "title": "Capstone Project: LRU Cache & Rate Limiter",
                                "sourceDocument": "DSA-Java-Complete-Track-Phases1-5.pdf",
                                "sourcePage": 14,
                                "blocks": [
                                    {
                                        "id": "java-blk-5-4-code",
                                        "blockType": "code_example",
                                        "title": "LRU Cache Implementation (HashMap + Doubly Linked List)",
                                        "codeLanguage": "java",
                                        "content": "final class LRUCache<K, V> {\n    private final int capacity;\n    private final Map<K, Node<K, V>> index = new HashMap<>();\n    private final Node<K, V> head = new Node<>(null, null),\n                             tail = new Node<>(null, null);\n    V get(K k) {\n        Node<K, V> n = index.get(k);\n        if (n == null) return null;\n        unlink(n); linkFirst(n);\n        return n.val;\n    }\n    void put(K k, V v) {\n        Node<K, V> n = index.get(k);\n        if (n != null) { n.val = v; unlink(n); linkFirst(n); return; }\n        if (index.size() == capacity) {\n            Node<K, V> lru = tail.prev;\n            unlink(lru); index.remove(lru.key);\n        }\n        n = new Node<>(k, v); linkFirst(n); index.put(k, n);\n    }\n}"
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
    print("Built java_handbook.json")

# ==============================================================================
# 4. RUST HANDBOOK
# ==============================================================================
def build_rust():
    handbook = {
        "id": "rust-handbook",
        "stackId": "rust",
        "title": "Rust from Zero to Advanced — Systems Programming Handbook",
        "subtitle": "Ownership, Borrowing, Traits, Lifetimes, Concurrency & Real Programs",
        "version": "2026.2.0",
        "description": "Source-faithful, complete systems reference covering Cargo, Types, Ownership, Borrowing, Structs/Enums, Error Handling, Collections, Generics & Traits, Lifetimes, Closures/Iterators, Modules, Smart Pointers, Fearless Concurrency, Tokio Async, and wordfreq CLI App from Rust-Zero-to-Advanced-Booklet.pdf.",
        "parts": [
            {
                "id": "rust-part-1",
                "partNumber": 1,
                "title": "Part 1 — Foundations",
                "subtitle": "Cargo, Mutability, Ownership Rules, Borrowing & Slices",
                "chapters": [
                    {
                        "id": "rust-ch-1-setup",
                        "chapterNumber": "Chapter 1",
                        "title": "Setup, Cargo, and Your First Program",
                        "sections": [
                            {
                                "id": "rust-sec-1-1-cargo",
                                "sectionNumber": "1.1",
                                "title": "Toolchain Setup & Cargo Workflows",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "rust-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Cargo Scaffolding Commands",
                                        "codeLanguage": "bash",
                                        "content": "cargo new hello && cd hello      # Scaffolds new crate\ncargo run                        # Compile and execute\ncargo check                      # Fast type-check without binary generation\ncargo build --release            # Optimized production binary in target/release/"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "rust-ch-2-variables",
                        "chapterNumber": "Chapter 2",
                        "title": "Variables, Mutability, and Types",
                        "sections": [
                            {
                                "id": "rust-sec-2-1-mutability",
                                "sectionNumber": "2.1",
                                "title": "Immutability Default & Shadowing",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "rust-blk-2-1-code",
                                        "blockType": "code_example",
                                        "title": "Default Immutability & Shadowing",
                                        "codeLanguage": "rust",
                                        "content": "fn main() {\n    let x = 5;\n    // x = 6;            // ERROR: cannot assign twice to immutable variable\n    let mut y = 5;       // `mut` enables mutation\n    y = 6;\n\n    // Shadowing rebinds name and can change type\n    let input = \"42\";\n    let input: i32 = input.trim().parse().expect(\"not a number\");\n}"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "rust-ch-4-ownership",
                        "chapterNumber": "Chapter 4",
                        "title": "Ownership — The Core Mental Model",
                        "sections": [
                            {
                                "id": "rust-sec-4-1-rules",
                                "sectionNumber": "4.1",
                                "title": "The Three Inviolable Rules of Ownership",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "rust-blk-4-1-mech",
                                        "blockType": "mechanism",
                                        "title": "The Three Inviolable Rules of Ownership",
                                        "content": "1. Every value in Rust has exactly one owner variable.\n2. When the owner goes out of scope, the value is dropped (freed).\n3. Assigning or passing a value moves ownership (for heap data) — the original variable is invalidated."
                                    },
                                    {
                                        "id": "rust-blk-4-1-code",
                                        "blockType": "code_example",
                                        "title": "Move Semantics vs Deep Cloning",
                                        "codeLanguage": "rust",
                                        "content": "let s1 = String::from(\"hello\");\nlet s2 = s1;                      # MOVE: Ownership transfers to s2\n// println!(\"{s1}\");              # ERROR: borrow of moved value s1\n\nlet s3 = s2.clone();              # Deep copy allocated on heap\nprintln!(\"{s2} {s3}\");            # Both valid"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "rust-ch-5-borrowing",
                        "chapterNumber": "Chapter 5",
                        "title": "Borrowing & Slices",
                        "sections": [
                            {
                                "id": "rust-sec-5-1-borrow-rules",
                                "sectionNumber": "5.1",
                                "title": "Shared References, Mutable Borrows & Borrow Checker",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "rust-blk-5-1-mech",
                                        "blockType": "mechanism",
                                        "title": "The Borrowing Rules",
                                        "content": "At any point in time, you may have EITHER any number of shared references (&T) OR exactly one mutable reference (&mut T) — never both. References must always be valid and never outlive the data they point to."
                                    },
                                    {
                                        "id": "rust-blk-5-1-code",
                                        "blockType": "code_example",
                                        "title": "Shared and Mutable References",
                                        "codeLanguage": "rust",
                                        "content": "fn length(s: &String) -> usize { s.len() }   # Shared borrow (&T)\n\nlet mut s = String::from(\"hello\");\nlet r1 = &s;\nlet r2 = &s;                                 # Multiple readers ok\nprintln!(\"{r1} {r2}\");\n\nlet w = &mut s;                              # Mutable borrow (&mut T)\nw.push_str(\" world\");"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "rust-ch-7-error-handling",
                        "chapterNumber": "Chapter 7",
                        "title": "Option, Result & The ? Operator",
                        "sections": [
                            {
                                "id": "rust-sec-7-1-result",
                                "sectionNumber": "7.1",
                                "title": "Recoverable Errors with Result & The ? Operator",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "rust-blk-7-1-code",
                                        "blockType": "code_example",
                                        "title": "Error Propagation with ?",
                                        "codeLanguage": "rust",
                                        "content": "use std::fs;\n\nfn read_port(path: &str) -> Result<u16, String> {\n    let text = fs::read_to_string(path)\n        .map_err(|e| format!(\"reading {path}: {e}\"))?;   # ? unwraps Ok or returns Err\n    let port: u16 = text.trim().parse()\n        .map_err(|e| format!(\"bad port: {e}\"))?;\n    Ok(port)\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "rust-part-2",
                "partNumber": 2,
                "title": "Part 2 — The Abstraction Toolkit",
                "subtitle": "Generics, Traits, Lifetimes, Iterators & Smart Pointers",
                "chapters": [
                    {
                        "id": "rust-ch-9-traits",
                        "chapterNumber": "Chapter 9",
                        "title": "Generics & Traits",
                        "sections": [
                            {
                                "id": "rust-sec-9-1-traits",
                                "sectionNumber": "9.1",
                                "title": "Static Dispatch vs Dynamic Trait Objects",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "rust-blk-9-1-code",
                                        "blockType": "code_example",
                                        "title": "Static Dispatch (&impl Trait) vs Dynamic Dispatch (Box<dyn Trait>)",
                                        "codeLanguage": "rust",
                                        "content": "trait Notify { fn send(&self); }\n\n// Static Dispatch (Monomorphized at compile time)\nfn alert(n: &impl Notify) { n.send(); }\n\n// Dynamic Dispatch (vtable lookup at runtime)\nlet channels: Vec<Box<dyn Notify>> = vec![\n    Box::new(Email { to: \"ops@corp\".into() }),\n    Box::new(Slack { channel: \"alerts\".into() }),\n];"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "rust-ch-11-iterators",
                        "chapterNumber": "Chapter 11",
                        "title": "Closures & Lazy Iterators",
                        "sections": [
                            {
                                "id": "rust-sec-11-1-pipelines",
                                "sectionNumber": "11.1",
                                "title": "Lazy Iterator Pipelines & Zero-Cost Abstraction",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 10,
                                "blocks": [
                                    {
                                        "id": "rust-blk-11-1-code",
                                        "blockType": "code_example",
                                        "title": "Functional Iterator Chains",
                                        "codeLanguage": "rust",
                                        "content": "let nums = vec![1, 2, 3, 4, 5, 6];\nlet even_squares: Vec<i32> = nums.iter()\n    .filter(|n| *n % 2 == 0)\n    .map(|n| n * n)\n    .collect();   # Computes in single pass: [4, 16, 36]"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "rust-part-3",
                "partNumber": 3,
                "title": "Part 3 — Advanced Territory",
                "subtitle": "Fearless Concurrency, Tokio Async & Wordfreq Project",
                "chapters": [
                    {
                        "id": "rust-ch-13-concurrency",
                        "chapterNumber": "Chapter 13",
                        "title": "Fearless Concurrency",
                        "sections": [
                            {
                                "id": "rust-sec-13-1-threads",
                                "sectionNumber": "13.1",
                                "title": "Send/Sync Auto-Traits & Shared State (Arc + Mutex)",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 12,
                                "blocks": [
                                    {
                                        "id": "rust-blk-13-1-code",
                                        "blockType": "code_example",
                                        "title": "Arc + Mutex Thread-Safe Counter",
                                        "codeLanguage": "rust",
                                        "content": "use std::sync::{Arc, Mutex};\nuse std::thread;\n\nlet counter = Arc::new(Mutex::new(0));\nlet mut handles = vec![];\nfor _ in 0..8 {\n    let counter = Arc::clone(&counter);\n    handles.push(thread::spawn(move || {\n        let mut n = counter.lock().unwrap();\n        *n += 1;\n    }));\n}\nfor h in handles { h.join().unwrap(); }"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "rust-ch-15-wordfreq",
                        "chapterNumber": "Chapter 15",
                        "title": "Complete Program — wordfreq CLI Tool",
                        "sections": [
                            {
                                "id": "rust-sec-15-1-code",
                                "sectionNumber": "15.1",
                                "title": "Complete Word Frequency Application",
                                "sourceDocument": "Rust-Zero-to-Advanced-Booklet.pdf",
                                "sourcePage": 13,
                                "blocks": [
                                    {
                                        "id": "rust-blk-15-1-code",
                                        "blockType": "code_example",
                                        "title": "wordfreq Application Implementation",
                                        "codeLanguage": "rust",
                                        "content": "use anyhow::{Context, Result};\nuse std::collections::HashMap;\nuse std::{env, fs};\n\nfn count_words(text: &str) -> HashMap<String, usize> {\n    let mut counts = HashMap::new();\n    for word in text.split_whitespace() {\n        let cleaned: String = word.chars()\n            .filter(|c| c.is_alphanumeric())\n            .collect::<String>()\n            .to_lowercase();\n        if !cleaned.is_empty() {\n            *counts.entry(cleaned).or_insert(0) += 1;\n        }\n    }\n    counts\n}\n\nfn main() -> Result<()> {\n    let path = env::args().nth(1).context(\"usage: wordfreq <file>\")?;\n    let text = fs::read_to_string(&path).with_context(|| format!(\"reading {path}\"))?;\n    let counts = count_words(&text);\n    println!(\"{} unique words\", counts.len());\n    Ok(())\n}"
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
    print("Built rust_handbook.json")

# ==============================================================================
# 5. CI/CD HANDBOOK
# ==============================================================================
def build_cicd():
    handbook = {
        "id": "cicd-handbook",
        "stackId": "cicd",
        "title": "CI/CD in Production — Pipeline Engineering Reference",
        "subtitle": "Real Configs: GitHub Actions, GitLab CI, Jenkins, CodePipeline, ArgoCD, Terraform",
        "version": "2026.2.0",
        "description": "Source-faithful production reference covering GitHub Actions Workflows, OIDC Keyless Cloud Auth, Container Build Hygiene & Signing, GitLab CI, Jenkins Declarative Pipelines, AWS CodePipeline/CodeDeploy Blue-Green, ArgoCD GitOps, Argo Rollouts Canaries, Terraform Infrastructure CD, and 10 Production Commandments from CICD-Production-Booklet.pdf.",
        "parts": [
            {
                "id": "cicd-part-1",
                "partNumber": 1,
                "title": "Part 1 — Reference Pipelines & Keyless Security",
                "subtitle": "GitHub Actions, OIDC Keyless Auth, Container Build Hygiene & Signing",
                "chapters": [
                    {
                        "id": "cicd-ch-1-gha",
                        "chapterNumber": "Chapter 1",
                        "title": "GitHub Actions Reference Production Workflow",
                        "sections": [
                            {
                                "id": "cicd-sec-1-1-workflow",
                                "sectionNumber": "1.1",
                                "title": "GitHub Actions Reference Production Workflow",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-1-1-code",
                                        "blockType": "code_example",
                                        "title": "Production GitHub Actions Pipeline (.github/workflows/ci-cd.yml)",
                                        "codeLanguage": "yaml",
                                        "content": "name: ci-cd\non:\n  pull_request:\n  push:\n    branches: [main]\npermissions:\n  contents: read\n  id-token: write          # REQUIRED for OIDC keyless authentication\nconcurrency:\n  group: ${{ github.workflow }}-${{ github.ref }}\n  cancel-in-progress: true\nenv:\n  AWS_REGION: ap-south-1\n  ECR_REPO: 123456789012.dkr.ecr.ap-south-1.amazonaws.com/myapp\njobs:\n  test:\n    runs-on: ubuntu-latest\n    strategy:\n      matrix: { python: [\"3.11\", \"3.12\"] }\n    steps:\n      - uses: actions/checkout@v4\n      - uses: actions/setup-python@v5\n        with: { python-version: ${{ matrix.python }}, cache: pip }\n      - run: pip install -r requirements.txt -r requirements-dev.txt\n      - run: ruff check . && pytest -q --cov\n  build:\n    needs: test\n    if: github.ref == 'refs/heads/main'\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - uses: aws-actions/configure-aws-credentials@v4\n        with:\n          role-to-assume: arn:aws:iam::123456789012:role/gha-myapp-ci\n          aws-region: ${{ env.AWS_REGION }}\n      - uses: aws-actions/amazon-ecr-login@v2\n      - uses: docker/build-push-action@v6\n        with:\n          push: true\n          tags: ${{ env.ECR_REPO }}:${{ github.sha }}\n          cache-from: type=gha\n          cache-to: type=gha,mode=max\n  deploy-prod:\n    needs: build\n    runs-on: ubuntu-latest\n    environment: production    # Reviewer approval gate in UI\n    steps:\n      - uses: aws-actions/configure-aws-credentials@v4\n        with:\n          role-to-assume: arn:aws:iam::123456789012:role/gha-myapp-deploy-prod\n          aws-region: ${{ env.AWS_REGION }}\n      - run: ./scripts/deploy.sh prod ${{ github.sha }}"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "cicd-ch-2-oidc",
                        "chapterNumber": "Chapter 2",
                        "title": "Keyless Cloud Authentication with OIDC",
                        "sections": [
                            {
                                "id": "cicd-sec-2-1-oidc-setup",
                                "sectionNumber": "2.1",
                                "title": "OIDC Identity Federation Setup in Terraform",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-2-1-code",
                                        "blockType": "code_example",
                                        "title": "AWS OIDC Provider & GitHub AssumeRole Policy",
                                        "codeLanguage": "hcl",
                                        "content": "resource \"aws_iam_openid_connect_provider\" \"github\" {\n  url             = \"https://token.actions.githubusercontent.com\"\n  client_id_list  = [\"sts.amazonaws.com\"]\n  thumbprint_list = [\"6938fd4d98bab03faadb97b34396831e3780aea1\"]\n}\n\nresource \"aws_iam_role\" \"gha_deploy\" {\n  name = \"gha-myapp-deploy-prod\"\n  assume_role_policy = jsonencode({\n    Version = \"2012-10-17\"\n    Statement = [{\n      Effect    = \"Allow\"\n      Principal = { Federated = aws_iam_openid_connect_provider.github.arn }\n      Action    = \"sts:AssumeRoleWithWebIdentity\"\n      Condition = {\n        StringEquals = { \"token.actions.githubusercontent.com:aud\" = \"sts.amazonaws.com\" }\n        StringLike   = { \"token.actions.githubusercontent.com:sub\" = \"repo:org/myapp:environment:production\" }\n      }\n    }]\n  })\n}"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "cicd-ch-3-container-hygiene",
                        "chapterNumber": "Chapter 3",
                        "title": "Container Build Hygiene & Supply-Chain Security",
                        "sections": [
                            {
                                "id": "cicd-sec-3-1-dockerfile",
                                "sectionNumber": "3.1",
                                "title": "Production Multi-Stage Dockerfile & Image Signing",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-3-1-code",
                                        "blockType": "code_example",
                                        "title": "Multi-Stage Dockerfile",
                                        "codeLanguage": "dockerfile",
                                        "content": "FROM python:3.12-slim AS builder\nWORKDIR /app\nCOPY requirements.txt .\nRUN --mount=type=cache,target=/root/.cache/pip \\\n    pip install --prefix=/install -r requirements.txt\nCOPY src/ ./src/\n\nFROM python:3.12-slim\nENV PYTHONUNBUFFERED=1\nCOPY --from=builder /install /usr/local\nCOPY --from=builder /app/src /app/src\nRUN useradd -r -u 10001 app\nUSER 10001                          # Non-root user execution\nENTRYPOINT [\"python\", \"-m\", \"src.main\"]"
                                    },
                                    {
                                        "id": "cicd-blk-3-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Supply Chain Steps: SBOM, Scan & Cosign",
                                        "codeLanguage": "bash",
                                        "content": "syft ${IMAGE} -o spdx-json > sbom.json               # Generate SBOM\ntrivy image --exit-code 1 --severity CRITICAL ${IMAGE} # Vulnerability scan gate\ncosign sign --yes ${IMAGE}                            # Keyless image signing"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "cicd-part-2",
                "partNumber": 2,
                "title": "Part 2 — CI Engine Dialects",
                "subtitle": "GitLab CI, Jenkins Pipelines & AWS-Native Delivery",
                "chapters": [
                    {
                        "id": "cicd-ch-4-gitlab",
                        "chapterNumber": "Chapter 4",
                        "title": "GitLab CI Reference Pipelines",
                        "sections": [
                            {
                                "id": "cicd-sec-4-1-gitlab-yaml",
                                "sectionNumber": "4.1",
                                "title": "GitLab CI Pipeline (.gitlab-ci.yml)",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-4-1-code",
                                        "blockType": "code_example",
                                        "title": "GitLab CI Configuration",
                                        "codeLanguage": "yaml",
                                        "content": "stages: [test, build, deploy]\nvariables:\n  IMAGE: $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA\n\nbuild:\n  stage: build\n  image: gcr.io/kaniko-project/executor:v1.23.0-debug\n  script:\n    - /kaniko/executor --context . --dockerfile Dockerfile --destination $IMAGE\n\ndeploy-prod:\n  stage: deploy\n  id_tokens:\n    AWS_TOKEN: { aud: sts.amazonaws.com }\n  script:\n    - ./scripts/deploy.sh prod $IMAGE\n  rules:\n    - if: $CI_COMMIT_BRANCH == \"main\"\n      when: manual"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "cicd-ch-5-jenkins",
                        "chapterNumber": "Chapter 5",
                        "title": "Jenkins Declarative Pipelines",
                        "sections": [
                            {
                                "id": "cicd-sec-5-1-jenkinsfile",
                                "sectionNumber": "5.1",
                                "title": "Declarative Jenkinsfile & Ephemeral Pod Agents",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-5-1-code",
                                        "blockType": "code_example",
                                        "title": "Declarative Jenkinsfile Definition",
                                        "codeLanguage": "groovy",
                                        "content": "pipeline {\n  agent { kubernetes { yaml '''...''' } }\n  options { timeout(time: 30, unit: 'MINUTES'); disableConcurrentBuilds() }\n  stages {\n    stage('Test') { steps { container('python') { sh 'pytest' } } }\n    stage('Approve') {\n      steps { timeout(time: 24, unit: 'HOURS') { input message: 'Promote to prod?' } }\n    }\n  }\n}"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "cicd-ch-6-aws-native",
                        "chapterNumber": "Chapter 6",
                        "title": "AWS-Native Delivery: CodePipeline & CodeDeploy",
                        "sections": [
                            {
                                "id": "cicd-sec-6-1-aws-delivery",
                                "sectionNumber": "6.1",
                                "title": "CodeBuild & CodeDeploy Canary Blue/Green Contract",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-6-1-code",
                                        "blockType": "code_example",
                                        "title": "CodeDeploy ECS appspec.yaml Definition",
                                        "codeLanguage": "yaml",
                                        "content": "version: 0.0\nResources:\n  - TargetService:\n      Type: AWS::ECS::Service\n      Properties:\n        TaskDefinition: <TASK_DEFINITION>\n        LoadBalancerInfo:\n          ContainerName: app\n          ContainerPort: 8080\nHooks:\n  - AfterAllowTestTraffic: \"arn:aws:lambda:...:function:smoke-test\""
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "cicd-part-3",
                "partNumber": 3,
                "title": "Part 3 — GitOps, Progressive Delivery & Infrastructure CD",
                "subtitle": "ArgoCD GitOps, Argo Rollouts Canaries, Terraform Pipelines & Production Commandments",
                "chapters": [
                    {
                        "id": "cicd-ch-7-argocd",
                        "chapterNumber": "Chapter 7",
                        "title": "GitOps Delivery with ArgoCD",
                        "sections": [
                            {
                                "id": "cicd-sec-7-1-app-manifest",
                                "sectionNumber": "7.1",
                                "title": "ArgoCD Application CRD & Kustomize Promotion",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-7-1-code",
                                        "blockType": "code_example",
                                        "title": "ArgoCD Application Manifest",
                                        "codeLanguage": "yaml",
                                        "content": "apiVersion: argoproj.io/v1alpha1\nkind: Application\nmetadata:\n  name: myapp-prod\n  namespace: argocd\nspec:\n  project: platform\n  source:\n    repoURL: https://github.com/org/deploy-config\n    targetRevision: main\n    path: apps/myapp/overlays/prod\n  destination:\n    server: https://kubernetes.default.svc\n    namespace: myapp\n  syncPolicy:\n    automated: { prune: true, selfHeal: true }"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "cicd-ch-8-rollouts",
                        "chapterNumber": "Chapter 8",
                        "title": "Progressive Delivery with Argo Rollouts",
                        "sections": [
                            {
                                "id": "cicd-sec-8-1-canary",
                                "sectionNumber": "8.1",
                                "title": "Canary Rollout & Automated Metric Analysis",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-8-1-code",
                                        "blockType": "code_example",
                                        "title": "Argo Rollout & AnalysisTemplate",
                                        "codeLanguage": "yaml",
                                        "content": "apiVersion: argoproj.io/v1alpha1\nkind: Rollout\nmetadata: { name: myapp }\nspec:\n  strategy:\n    canary:\n      steps:\n        - setWeight: 10\n        - pause: { duration: 5m }\n        - analysis: { templates: [{ templateName: error-rate }] }\n        - setWeight: 100\n---\napiVersion: argoproj.io/v1alpha1\nkind: AnalysisTemplate\nmetadata: { name: error-rate }\nspec:\n  metrics:\n    - name: 5xx-ratio\n      provider:\n        prometheus:\n          address: http://prometheus.monitoring:9090\n          query: sum(rate(http_requests_total{status=~\"5..\"}[2m])) / sum(rate(http_requests_total[2m]))\n      successCondition: result[0] < 0.01"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "cicd-ch-9-tf-pipeline",
                        "chapterNumber": "Chapter 9",
                        "title": "Infrastructure CD with Terraform",
                        "sections": [
                            {
                                "id": "cicd-sec-9-1-tf-workflow",
                                "sectionNumber": "9.1",
                                "title": "Terraform Plan-on-PR & Apply-on-Merge Pipeline",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 10,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-9-1-code",
                                        "blockType": "code_example",
                                        "title": "Terraform GitHub Actions Workflow",
                                        "codeLanguage": "yaml",
                                        "content": "name: terraform\non:\n  pull_request: { paths: [\"infra/**\"] }\n  push: { branches: [main], paths: [\"infra/**\"] }\njobs:\n  plan:\n    if: github.event_name == 'pull_request'\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - uses: aws-actions/configure-aws-credentials@v4\n        with: { role-to-assume: \"arn:aws:iam::123456789012:role/tf-plan-readonly\", aws-region: ap-south-1 }\n      - run: terraform init && terraform plan -out=tfplan\n  apply:\n    if: github.ref == 'refs/heads/main'\n    runs-on: ubuntu-latest\n    environment: infra-prod\n    steps:\n      - uses: actions/checkout@v4\n      - uses: aws-actions/configure-aws-credentials@v4\n        with: { role-to-assume: \"arn:aws:iam::123456789012:role/tf-apply\", aws-region: ap-south-1 }\n      - run: terraform init && terraform apply -auto-approve"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "id": "cicd-ch-10-commandments",
                        "chapterNumber": "Chapter 10",
                        "title": "The 10 Production Commandments & Tool Selection",
                        "sections": [
                            {
                                "id": "cicd-sec-10-1-list",
                                "sectionNumber": "10.1",
                                "title": "The 10 Commandments of Production CI/CD",
                                "sourceDocument": "CICD-Production-Booklet.pdf",
                                "sourcePage": 10,
                                "blocks": [
                                    {
                                        "id": "cicd-blk-10-1-checklist",
                                        "blockType": "production_checklist",
                                        "title": "The 10 Commandments Audit Checklist",
                                        "content": "1. Immutable artifacts built once — SHA/digest addressed across envs.\n2. OIDC keyless cloud auth everywhere — zero stored credentials.\n3. Machine-first automated gates — unit tests, linting, scanning, policy-as-code.\n4. Progressive exposure with automatic rollback — canary weight steps + metric evaluation.\n5. Concurrency control — cancel superseded CI runs, serialize deployments.\n6. Lockfile-keyed caching for rapid build times.\n7. Job timeouts & artifact retention limits.\n8. Decoupled DB migrations (expand-and-contract pattern).\n9. Supply chain security — SBOM generation, vulnerability gates, image signing.\n10. Pipeline-as-code versioned and reviewed in Git."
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
    print("Built cicd_handbook.json")

if __name__ == "__main__":
    build_terraform()
    build_python()
    build_java()
    build_rust()
    build_cicd()
    print("All 5 module handbooks built successfully!")
