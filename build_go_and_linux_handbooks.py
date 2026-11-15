import json
import os
import shutil

OUT_DIR = os.path.join("app", "src", "main", "assets", "handbook")
PACK_DIR = os.path.join("app", "odin-handbook-pack", "handbook")

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PACK_DIR, exist_ok=True)

VERSION = "2026.11.2"

def build_go_handbook():
    print("Building Go Handbook (go_handbook.json)...")
    handbook = {
        "id": "go-handbook",
        "stackId": "go",
        "title": "Go Systems & Microservices Engineering Handbook",
        "subtitle": "Concurrency, Goroutines, Channels, Interfaces, Memory & HTTP Microservices",
        "version": VERSION,
        "description": "Comprehensive Go systems and microservices handbook covering Toolchain, Modules, Language Fundamentals, Composite Types, Methods & Interfaces, Error Handling, Generics, Concurrency & Scheduler, Standard Library Essentials, Tooling & Layout, Performance & Iterators, and Idioms & Pitfalls Checklist.",
        "parts": [
            {
                "id": "go-part-1",
                "partNumber": 1,
                "title": "Getting Started & Project Layout",
                "subtitle": "Toolchain, Modules, Program Structure & Package Organization",
                "chapters": [
                    {
                        "id": "go-ch-1-toolchain",
                        "chapterNumber": "Chapter 1",
                        "title": "Toolchain & Module Management",
                        "sections": [
                            {
                                "id": "go-sec-1-1-toolchain",
                                "sectionNumber": "1.1",
                                "title": "The Go Toolchain in Five Commands",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "go-blk-1-1-exp",
                                        "blockType": "explanation",
                                        "title": "Unified Toolchain Architecture",
                                        "content": "Go delivers a single self-contained binary toolchain (`go`). It eliminates external build systems by integrating compilation (`go build`), test execution (`go test`), static analysis (`go vet`), and strict canonical code formatting (`gofmt`). `gofmt` is mandatory in Go culture, eliminating code formatting debates entirely."
                                    },
                                    {
                                        "id": "go-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Essential Toolchain Workflow Commands",
                                        "codeLanguage": "bash",
                                        "content": "go run main.go                     # Compile to temporary directory and execute\ngo build ./...                     # Compile all packages in the current module\ngo test -race -cover ./...         # Run tests with data race detector and code coverage\ngo vet ./...                      # Static analysis for correctness and subtle bugs\ngofmt -w .                         # Formats all Go source files recursively in place"
                                    },
                                    {
                                        "id": "go-blk-1-1-chk",
                                        "blockType": "production_checklist",
                                        "title": "Toolchain CI Integration Checklist",
                                        "content": "1. Run `gofmt -l .` or `goimports -l .` in CI; fail if any files require formatting.\n2. Always pass `-race` to `go test` in CI to catch concurrent memory corruption.\n3. Execute `go vet ./...` and `staticcheck ./...` on every pull request."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-1-2-modules",
                                "sectionNumber": "1.2",
                                "title": "Modules, Dependency Locking & Workspaces",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "go-blk-1-2-exp",
                                        "blockType": "explanation",
                                        "title": "Go Modules & Integrity Verification",
                                        "content": "A Go module is a versioned tree of packages defined by a `go.mod` file at its root. `go.sum` contains cryptographic hashes of dependencies to guarantee reproducible builds. Major version releases (`v2+`) change the import path itself (e.g. `example.com/lib/v2`), allowing multiple major versions to coexist safely within a single build graph. `go work` enables multi-module local development without modifying `go.mod` files."
                                    },
                                    {
                                        "id": "go-blk-1-2-code",
                                        "blockType": "code_example",
                                        "title": "Module Commands & Multi-Module Workspace",
                                        "codeLanguage": "bash",
                                        "content": "go mod init example.com/hello      # Initialize new module\ngo get github.com/google/uuid      # Add dependency, update go.mod and go.sum\ngo mod tidy                        # Prune unused dependencies and sync go.mod/go.sum\ngo work init ./app ./lib           # Local workspace linking ./app to local ./lib"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-1-3-structure",
                                "sectionNumber": "1.3",
                                "title": "Program Structure & Package Export Rules",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "go-blk-1-3-exp",
                                        "blockType": "explanation",
                                        "title": "Package Declaration & Export Visibility",
                                        "content": "Executable binaries require `package main` and an explicit `func main()`. Export visibility is determined strictly by identifier capitalization: identifiers starting with an uppercase letter (`User`, `GetName`) are public/exported; lowercase identifiers (`user`, `getName`) are package-private. Code within `internal/` subdirectories is compiler-enforced private to the parent directory tree."
                                    },
                                    {
                                        "id": "go-blk-1-3-code",
                                        "blockType": "code_example",
                                        "title": "Idiomatic Main Package Scaffolding",
                                        "codeLanguage": "go",
                                        "content": "package main\n\nimport (\n\t\"fmt\"\n\t\"example.com/hello/internal/config\"\n)\n\nfunc main() {\n\tcfg := config.Load()\n\tfmt.Println(\"Server starting on port:\", cfg.Port)\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-2",
                "partNumber": 2,
                "title": "Language Fundamentals",
                "subtitle": "Variables, Types, Control Flow, Functions & Defer Mechanics",
                "chapters": [
                    {
                        "id": "go-ch-2-fundamentals",
                        "chapterNumber": "Chapter 2",
                        "title": "Variables, Flow & Defer",
                        "sections": [
                            {
                                "id": "go-sec-2-1-variables",
                                "sectionNumber": "2.1",
                                "title": "Variables, Zero Values, Constants & iota",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "go-blk-2-1-exp",
                                        "blockType": "explanation",
                                        "title": "Zero Value Guarantee & iota Enumerations",
                                        "content": "Go guarantees every declared variable is initialized to its type's zero value (`0`, `false`, `\"\"`, or `nil`). Short variable declaration (`:=`) infers type inside functions. `const` declarations can be typed or untyped (allowing high-precision arithmetic). `iota` provides sequential integer enumeration inside `const` blocks."
                                    },
                                    {
                                        "id": "go-blk-2-1-code",
                                        "blockType": "code_example",
                                        "title": "Zero Values & Bitwise iota Constants",
                                        "codeLanguage": "go",
                                        "content": "package main\n\ntype Flags int\n\nconst (\n\tRead Flags = 1 << iota // 1 << 0 == 1\n\tWrite                  // 1 << 1 == 2\n\tExec                   // 1 << 2 == 4\n)\n\nfunc main() {\n\tvar count int          // Zero value: 0\n\tvar name string        // Zero value: \"\"\n\tstatus := Read | Write // Short declaration\n\t_ = status\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-2-2-types",
                                "sectionNumber": "2.2",
                                "title": "Basic Types, Conversions & UTF-8 Runes",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "go-blk-2-2-exp",
                                        "blockType": "explanation",
                                        "title": "Type Safety & Unicode Rune Representation",
                                        "content": "Go requires explicit type conversions between numeric types (e.g. `int32` to `int64`). Strings are immutable byte slices (`[]byte`). A `rune` is an alias for `int32` representing a single Unicode code point. Iterating strings with `range` decodes UTF-8 runes automatically."
                                    },
                                    {
                                        "id": "go-blk-2-2-code",
                                        "blockType": "code_example",
                                        "title": "Rune Iteration vs Byte Indexing",
                                        "codeLanguage": "go",
                                        "content": "s := \"Hello, 世界\"\nfor i, r := range s {\n\t// r is a rune (int32), i is byte offset\n\tfmt.Printf(\"Character %c at byte %d\\n\", r, i)\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-2-3-controlflow",
                                "sectionNumber": "2.3",
                                "title": "Control Flow: If Init, Loops & Switch",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "go-blk-2-3-exp",
                                        "blockType": "explanation",
                                        "title": "Scoped Init Statements & Switch Evaluation",
                                        "content": "`if` and `switch` statements accept an optional initialization statement before the condition, scoping temporary variables to the block. `for` is Go's sole looping construct (handling standard 3-clause loops, while-style loops, and range iterations). Go `switch` cases break automatically without requiring explicit `break` keywords."
                                    },
                                    {
                                        "id": "go-blk-2-3-code",
                                        "blockType": "code_example",
                                        "title": "If Init & Switch Expressions",
                                        "codeLanguage": "go",
                                        "content": "if err := doWork(); err != nil {\n\treturn fmt.Errorf(\"failed: %w\", err)\n}\n\nswitch val := getValue(); {\ncase val < 0:\n\tfmt.Println(\"Negative\")\ncase val > 0:\n\tfmt.Println(\"Positive\")\ndefault:\n\tfmt.Println(\"Zero\")\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-2-4-functions",
                                "sectionNumber": "2.4",
                                "title": "Functions, Multiple Returns & Closures",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "go-blk-2-4-exp",
                                        "blockType": "explanation",
                                        "title": "Multiple Return Values & Lexical Closures",
                                        "content": "Go functions support multiple return values, enabling clean `(result, error)` tuples. Functions are first-class values and can capture state in anonymous closures. Variadic parameters (`...T`) receive slice instances of argument lists inside the function."
                                    },
                                    {
                                        "id": "go-blk-2-4-code",
                                        "blockType": "code_example",
                                        "title": "Closure State Capture",
                                        "codeLanguage": "go",
                                        "content": "func makeCounter() func() int {\n\tn := 0\n\treturn func() int {\n\t\tn++\n\t\treturn n\n\t}\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-2-5-defer",
                                "sectionNumber": "2.5",
                                "title": "Defer Mechanics & LIFO Execution Order",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "go-blk-2-5-exp",
                                        "blockType": "explanation",
                                        "title": "Deferred Execution & Argument Evaluation Timing",
                                        "content": "`defer` schedules a function call to execute immediately before the surrounding function returns. Multiple deferred calls execute in Last-In, First-Out (LIFO) order. Deferred function arguments are evaluated immediately when `defer` is called, not when the function executes. Deferred functions can modify named return values."
                                    },
                                    {
                                        "id": "go-blk-2-5-code",
                                        "blockType": "code_example",
                                        "title": "Safe File Operations with Defer",
                                        "codeLanguage": "go",
                                        "content": "func processFile(path string) (err error) {\n\tf, err := os.Open(path)\n\tif err != nil {\n\t\treturn err\n\t}\n\tdefer func() {\n\t\tif closeErr := f.Close(); err == nil {\n\t\t\terr = closeErr // Capture close error on return\n\t\t}\n\t}()\n\treturn process(f)\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-3",
                "partNumber": 3,
                "title": "Composite Types & Memory Layout",
                "subtitle": "Arrays, Slices, Maps, Structs & Pointers",
                "chapters": [
                    {
                        "id": "go-ch-3-composites",
                        "chapterNumber": "Chapter 3",
                        "title": "Slices, Maps & Pointers",
                        "sections": [
                            {
                                "id": "go-sec-3-1-slices",
                                "sectionNumber": "3.1",
                                "title": "Slices, Header Mechanics & Capacity Growth",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "go-blk-3-1-exp",
                                        "blockType": "explanation",
                                        "title": "Slice Header Anatomy & Sub-Slice Sharing",
                                        "content": "A Go slice is a 24-byte struct containing a pointer to an underlying array, length (`len`), and capacity (`cap`). Sub-slicing (`s[i:j]`) shares the same underlying memory array. `append` reuses the array if `len < cap`; when capacity is exhausted, it allocates a new larger array, leading to unexpected memory aliasing if slices are modified concurrently."
                                    },
                                    {
                                        "id": "go-blk-3-1-code",
                                        "blockType": "code_example",
                                        "title": "Preallocation & Three-Index Slicing",
                                        "codeLanguage": "go",
                                        "content": "s := make([]int, 0, 100) // Preallocate capacity to prevent reallocations\ns = append(s, 1, 2, 3)\n\n// 3-index slice clips capacity: s[low:high:max]\nsub := s[0:2:2] // cap(sub) == 2, appending to sub forces allocation!"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-3-2-maps",
                                "sectionNumber": "3.2",
                                "title": "Maps, Lookup Idiom & Concurrency Hazards",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "go-blk-3-2-exp",
                                        "blockType": "explanation",
                                        "title": "Map Hash Table Mechanics & Nil Map Panics",
                                        "content": "Go maps are hash tables stored as pointers to `hmap` structs. Reading a missing key returns the element type's zero value; the two-value lookup (`v, ok := m[k]`) distinguishes missing keys from stored zero values. Reading a `nil` map returns zero values, but writing to a `nil` map causes a fatal panic. Concurrent map read/write access crashes the process."
                                    },
                                    {
                                        "id": "go-blk-3-2-code",
                                        "blockType": "code_example",
                                        "title": "Thread-Safe Map Protection with Mutex",
                                        "codeLanguage": "go",
                                        "content": "type SafeMap struct {\n\tmu sync.RWMutex\n\tm  map[string]int\n}\n\nfunc (s *SafeMap) Get(k string) (int, bool) {\n\ts.mu.RLock()\n\tdefer s.mu.RUnlock()\n\tv, ok := s.m[k]\n\treturn v, ok\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-3-3-structs",
                                "sectionNumber": "3.3",
                                "title": "Structs, Embedding & Field Alignment",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 10,
                                "blocks": [
                                    {
                                        "id": "go-blk-3-3-exp",
                                        "blockType": "explanation",
                                        "title": "Struct Composition & Memory Padding",
                                        "content": "Go structs group named fields. Embedding a struct inside another promotes its fields and methods (composition over inheritance). Struct fields are memory-aligned according to target CPU architecture; ordering fields from largest to smallest minimizes padding byte overhead."
                                    },
                                    {
                                        "id": "go-blk-3-3-code",
                                        "blockType": "code_example",
                                        "title": "Struct Embedding & Tags",
                                        "codeLanguage": "go",
                                        "content": "type Base struct {\n\tID int64 `json:\"id\"`\n}\n\ntype User struct {\n\tBase        // Embedded struct\n\tName string `json:\"name\"`\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-3-4-pointers",
                                "sectionNumber": "3.4",
                                "title": "Pointers & Pass-By-Value Semantics",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 10,
                                "blocks": [
                                    {
                                        "id": "go-blk-3-4-exp",
                                        "blockType": "explanation",
                                        "title": "Value Copying vs Pointer Sharing",
                                        "content": "Go is strictly pass-by-value. Pointers (`*T`) pass memory addresses, allowing functions to mutate caller state. Small structs should be passed by value to avoid pointer indirection and keep allocations on the goroutine stack."
                                    },
                                    {
                                        "id": "go-blk-3-4-code",
                                        "blockType": "code_example",
                                        "title": "Pointer Receiver vs Value Copy",
                                        "codeLanguage": "go",
                                        "content": "func update(n *int) { *n += 10 }\n\nx := 5\nupdate(&x) // x is now 15"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-4",
                "partNumber": 4,
                "title": "Methods & Interfaces",
                "subtitle": "Receivers, Implicit Interfaces & Type Assertions",
                "chapters": [
                    {
                        "id": "go-ch-4-interfaces",
                        "chapterNumber": "Chapter 4",
                        "title": "Interfaces & Polymorphism",
                        "sections": [
                            {
                                "id": "go-sec-4-1-methods",
                                "sectionNumber": "4.1",
                                "title": "Methods & Receiver Type Rules",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 12,
                                "blocks": [
                                    {
                                        "id": "go-blk-4-1-exp",
                                        "blockType": "explanation",
                                        "title": "Value vs Pointer Receiver Guidelines",
                                        "content": "Methods attach functions to custom types. Use pointer receivers (`*T`) if the method mutates the receiver or if the struct is large. Maintain receiver consistency: if any method of a type requires a pointer receiver, all methods on that type should use pointer receivers."
                                    },
                                    {
                                        "id": "go-blk-4-1-code",
                                        "blockType": "code_example",
                                        "title": "Pointer Receiver Method",
                                        "codeLanguage": "go",
                                        "content": "type Counter struct{ n int }\nfunc (c *Counter) Inc() { c.n++ }"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-4-2-interfaces",
                                "sectionNumber": "4.2",
                                "title": "Implicit Interface Satisfaction & Small Interfaces",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 12,
                                "blocks": [
                                    {
                                        "id": "go-blk-4-2-exp",
                                        "blockType": "explanation",
                                        "title": "Implicit Satisfaction & Consumer-Side Definition",
                                        "content": "Interfaces are satisfied implicitly: a type implements an interface simply by possessing matching method signatures. Idiomatic Go defines small interfaces (1-2 methods) at the consumption site, accepting interfaces and returning concrete types."
                                    },
                                    {
                                        "id": "go-blk-4-2-code",
                                        "blockType": "code_example",
                                        "title": "Standard io.Reader Interface",
                                        "codeLanguage": "go",
                                        "content": "type Reader interface {\n\tRead(p []byte) (n int, err error)\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-4-3-nilinterface",
                                "sectionNumber": "4.3",
                                "title": "Interface Values & The Classic Typed Nil Trap",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 13,
                                "blocks": [
                                    {
                                        "id": "go-blk-4-3-exp",
                                        "blockType": "explanation",
                                        "title": "Interface Tuple Anatomy & Non-Nil Trap",
                                        "content": "An interface value is internally a 2-pointer tuple: `(type, value)`. An interface is `nil` ONLY if both type and value are `nil`. Storing a `nil` pointer of a concrete type (`*MyError`) inside an `error` interface results in a non-nil interface (`( *MyError, nil ) != nil`), causing subtle bugs."
                                    },
                                    {
                                        "id": "go-blk-4-3-code",
                                        "blockType": "code_example",
                                        "title": "The Typed Nil Bug & Fix",
                                        "codeLanguage": "go",
                                        "content": "func getErr() error {\n\tvar err *MyCustomErr = nil\n\treturn err // TRAP: Returns non-nil interface!\n}\n\n// Correct fix: Return explicit literal nil\nfunc getErrFixed() error {\n\treturn nil\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-4-4-typeswitches",
                                "sectionNumber": "4.4",
                                "title": "Type Assertions & Type Switches",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 13,
                                "blocks": [
                                    {
                                        "id": "go-blk-4-4-exp",
                                        "blockType": "explanation",
                                        "title": "Dynamic Type Inspection",
                                        "content": "Type assertions (`v, ok := i.(T)`) extract concrete types from interfaces. A type switch (`switch v := i.(type)`) dispatches dynamically based on the underlying interface type."
                                    },
                                    {
                                        "id": "go-blk-4-4-code",
                                        "blockType": "code_example",
                                        "title": "Type Switch Example",
                                        "codeLanguage": "go",
                                        "content": "switch v := i.(type) {\ncase int:\n\tfmt.Println(\"Integer:\", v)\ncase string:\n\tfmt.Println(\"String:\", v)\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-5",
                "partNumber": 5,
                "title": "Error Handling",
                "subtitle": "Errors as Values, Wrapping, Sentinel Checking & Recover",
                "chapters": [
                    {
                        "id": "go-ch-5-errors",
                        "chapterNumber": "Chapter 5",
                        "title": "Errors & Panics",
                        "sections": [
                            {
                                "id": "go-sec-5-1-errors",
                                "sectionNumber": "5.1",
                                "title": "Errors Are Values & Immediate Checking",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 14,
                                "blocks": [
                                    {
                                        "id": "go-blk-5-1-exp",
                                        "blockType": "explanation",
                                        "title": "Explicit Error Values",
                                        "content": "Errors in Go are ordinary values implementing the `error` interface (`Error() string`). Functions return errors as their final return value, and callers check them immediately (`if err != nil`)."
                                    },
                                    {
                                        "id": "go-blk-5-1-code",
                                        "blockType": "code_example",
                                        "title": "Idiomatic Error Check",
                                        "codeLanguage": "go",
                                        "content": "f, err := os.Open(\"file.txt\")\nif err != nil {\n\treturn fmt.Errorf(\"open failed: %w\", err)\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-5-2-wrapping",
                                "sectionNumber": "5.2",
                                "title": "Error Wrapping (%w), errors.Is & errors.As",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 14,
                                "blocks": [
                                    {
                                        "id": "go-blk-5-2-exp",
                                        "blockType": "explanation",
                                        "title": "Error Chains & Unwrapping Inspection",
                                        "content": "`fmt.Errorf(\"%w\", err)` wraps an error, building an error chain. `errors.Is` inspects the chain for target sentinel errors. `errors.As` finds and extracts specific custom error types from the chain."
                                    },
                                    {
                                        "id": "go-blk-5-2-code",
                                        "blockType": "code_example",
                                        "title": "errors.Is and errors.As",
                                        "codeLanguage": "go",
                                        "content": "if errors.Is(err, os.ErrNotExist) {\n\tfmt.Println(\"File missing\")\n}\n\nvar pathErr *os.PathError\nif errors.As(err, &pathErr) {\n\tfmt.Println(\"Path:\", pathErr.Path)\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-5-3-panic",
                                "sectionNumber": "5.3",
                                "title": "Panic, Recover & Recovery Middleware",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 15,
                                "blocks": [
                                    {
                                        "id": "go-blk-5-3-exp",
                                        "blockType": "explanation",
                                        "title": "Panic Semantics & Deferred Recover",
                                        "content": "`panic` stops normal flow for unrecoverable programmer errors. A deferred function calling `recover()` can intercept a panic and restore control flow, commonly used in HTTP server middleware to prevent server crashes."
                                    },
                                    {
                                        "id": "go-blk-5-3-code",
                                        "blockType": "code_example",
                                        "title": "Panic Recovery Middleware",
                                        "codeLanguage": "go",
                                        "content": "func recoverMiddleware(next http.Handler) http.Handler {\n\treturn http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {\n\t\tdefer func() {\n\t\t\tif err := recover(); err != nil {\n\t\t\t\thttp.Error(w, \"Internal Error\", 500)\n\t\t\t}\n\t\t}()\n\t\tnext.ServeHTTP(w, r)\n\t})\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-6",
                "partNumber": 6,
                "title": "Generics (Go 1.18+)",
                "subtitle": "Type Parameters, Constraints & Design Guidelines",
                "chapters": [
                    {
                        "id": "go-ch-6-generics",
                        "chapterNumber": "Chapter 6",
                        "title": "Generics & Constraints",
                        "sections": [
                            {
                                "id": "go-sec-6-1-typeparams",
                                "sectionNumber": "6.1",
                                "title": "Type Parameters, Constraints & ~T Approximation",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 16,
                                "blocks": [
                                    {
                                        "id": "go-blk-6-1-exp",
                                        "blockType": "explanation",
                                        "title": "Type Parameters & Type Sets",
                                        "content": "Generics allow functions and types to operate over sets of types using type parameters `[T Constraint]`. Predefined constraints include `any` and `comparable`. `~T` matches any type whose underlying type is `T`."
                                    },
                                    {
                                        "id": "go-blk-6-1-code",
                                        "blockType": "code_example",
                                        "title": "Generic Min Function",
                                        "codeLanguage": "go",
                                        "content": "type Number interface {\n\t~int | ~float64\n}\n\nfunc Min[T Number](a, b T) T {\n\tif a < b { return a }\n\treturn b\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-6-2-generictypes",
                                "sectionNumber": "6.2",
                                "title": "Generic Data Structures",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 16,
                                "blocks": [
                                    {
                                        "id": "go-blk-6-2-exp",
                                        "blockType": "explanation",
                                        "title": "Generic Containers",
                                        "content": "Generics enable type-safe reusable data structures like sets, trees, and worker channels without interface boxing or type assertion overhead."
                                    },
                                    {
                                        "id": "go-blk-6-2-code",
                                        "blockType": "code_example",
                                        "title": "Generic Set Type",
                                        "codeLanguage": "go",
                                        "content": "type Set[K comparable] map[K]struct{}\n\nfunc (s Set[K]) Add(k K) {\n\ts[k] = struct{}{}\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-6-3-genericguidelines",
                                "sectionNumber": "6.3",
                                "title": "Generic Usage Guidelines & Anti-Patterns",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 17,
                                "blocks": [
                                    {
                                        "id": "go-blk-6-3-exp",
                                        "blockType": "explanation",
                                        "title": "When to Use Generics",
                                        "content": "Use generics for data structures and utility functions operating on slice/map elements regardless of type. Do NOT use generics when interfaces or simple concrete types suffice."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-7",
                "partNumber": 7,
                "title": "Concurrency & Runtime Mechanics",
                "subtitle": "Goroutines, Channels, Select, Sync & Context",
                "chapters": [
                    {
                        "id": "go-ch-7-concurrency",
                        "chapterNumber": "Chapter 7",
                        "title": "Goroutines & Synchronization",
                        "sections": [
                            {
                                "id": "go-sec-1-1-goroutines",
                                "sectionNumber": "7.1",
                                "title": "M:N Go Scheduler & Stack Growth",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 18,
                                "blocks": [
                                    {
                                        "id": "go-blk-7-1-exp",
                                        "blockType": "explanation",
                                        "title": "The GMP Scheduler Engine",
                                        "content": "Go schedules G (Goroutines) onto M (OS Threads) via P (Logical Processors). Goroutine stacks start lightweight at 2KB and dynamically grow or shrink in contiguous memory, allowing millions of concurrent goroutines per process."
                                    },
                                    {
                                        "id": "go-blk-7-1-code",
                                        "blockType": "code_example",
                                        "title": "Worker Pool with Channels & Context Cancellation",
                                        "codeLanguage": "go",
                                        "content": "package main\n\nimport (\n\t\"context\"\n\t\"sync\"\n)\n\nfunc worker(ctx context.Context, id int, jobs <-chan int, results chan<- int, wg *sync.WaitGroup) {\n\tdefer wg.Done()\n\tfor {\n\t\tselect {\n\t\tcase <-ctx.Done():\n\t\t\treturn\n\t\tcase j, ok := <-jobs:\n\t\t\tif !ok {\n\t\t\t\treturn\n\t\t\t}\n\t\t\tresults <- j * 2\n\t\t}\n\t}\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-7-2-channels",
                                "sectionNumber": "7.2",
                                "title": "Channel Mechanics & Closed State Rules",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 18,
                                "blocks": [
                                    {
                                        "id": "go-blk-7-2-exp",
                                        "blockType": "explanation",
                                        "title": "Channel Types & Rules",
                                        "content": "Unbuffered channels synchronize sender and receiver instantly. Buffered channels queue values up to capacity. Closing a channel signals completion; receiving from a closed channel returns zero values immediately. Sending on or closing a closed channel causes a panic."
                                    },
                                    {
                                        "id": "go-blk-7-2-code",
                                        "blockType": "code_example",
                                        "title": "Channel Idiom",
                                        "codeLanguage": "go",
                                        "content": "ch := make(chan int, 10)\nch <- 42\nclose(ch)\nv, ok := <-ch // v == 42, ok == true\nv2, ok2 := <-ch // v2 == 0, ok2 == false"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-7-3-select",
                                "sectionNumber": "7.3",
                                "title": "Select Multiplexing & Non-Blocking I/O",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 19,
                                "blocks": [
                                    {
                                        "id": "go-blk-7-3-exp",
                                        "blockType": "explanation",
                                        "title": "Select Statement Mechanics",
                                        "content": "`select` waits on multiple channel operations simultaneously. If multiple cases are ready, one is chosen at random. A `default` case enables non-blocking channel operations."
                                    },
                                    {
                                        "id": "go-blk-7-3-code",
                                        "blockType": "code_example",
                                        "title": "Select with Timeout",
                                        "codeLanguage": "go",
                                        "content": "select {\ncase msg := <-ch:\n\tfmt.Println(msg)\ncase <-time.After(1 * time.Second):\n\tfmt.Println(\"Timeout\")\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-7-4-waitgroup",
                                "sectionNumber": "7.4",
                                "title": "WaitGroup & errgroup Concurrency Control",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 19,
                                "blocks": [
                                    {
                                        "id": "go-blk-7-4-exp",
                                        "blockType": "explanation",
                                        "title": "Goroutine Synchronization Utilities",
                                        "content": "`sync.WaitGroup` waits for a collection of goroutines to finish. `golang.org/x/sync/errgroup` manages subtask error propagation and bounded worker parallelism (`SetLimit`)."
                                    },
                                    {
                                        "id": "go-blk-7-4-code",
                                        "blockType": "code_example",
                                        "title": "errgroup Bounded Execution",
                                        "codeLanguage": "go",
                                        "content": "g, ctx := errgroup.WithContext(ctx)\ng.SetLimit(10) // Limit to 10 concurrent goroutines\nfor _, url := range urls {\n\turl := url\n\tg.Go(func() error {\n\t\treturn fetch(ctx, url)\n\t})\n}\nif err := g.Wait(); err != nil {\n\tlog.Fatal(err)\n}"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-7-5-sync",
                                "sectionNumber": "7.5",
                                "title": "Mutexes & Atomic Operations",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 19,
                                "blocks": [
                                    {
                                        "id": "go-blk-7-5-exp",
                                        "blockType": "explanation",
                                        "title": "Mutual Exclusion & Race Detector",
                                        "content": "`sync.Mutex` and `sync.RWMutex` protect shared memory state. Passing a struct containing a mutex by value copies its lock state, causing bugs; always pass pointers. `go test -race` detects data races at runtime."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-7-6-context",
                                "sectionNumber": "7.6",
                                "title": "Context Cancellation, Deadlines & Values",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 20,
                                "blocks": [
                                    {
                                        "id": "go-blk-7-6-exp",
                                        "blockType": "explanation",
                                        "title": "Context Propagation Guidelines",
                                        "content": "`context.Context` carries timeouts, cancellation signals, and request-scoped values down call chains. Always call the returned `cancel()` function (via `defer cancel()`) to prevent resource leaks."
                                    },
                                    {
                                        "id": "go-blk-7-6-code",
                                        "blockType": "code_example",
                                        "title": "Context Timeout Pattern",
                                        "codeLanguage": "go",
                                        "content": "ctx, cancel := context.WithTimeout(parentCtx, 2*time.Second)\ndefer cancel()\n\nreq, _ := http.NewRequestWithContext(ctx, \"GET\", url, nil)\nresp, err := client.Do(req)"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-7-7-patterns",
                                "sectionNumber": "7.7",
                                "title": "Pipeline, Fan-Out & Worker Pool Patterns",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 21,
                                "blocks": [
                                    {
                                        "id": "go-blk-7-7-exp",
                                        "blockType": "explanation",
                                        "title": "Production Concurrency Patterns",
                                        "content": "Pipelines connect stages via channels where each stage closes its output channel. Fan-out runs multiple goroutines reading from one channel; fan-in merges multiple input channels into a single output."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-8",
                "partNumber": 8,
                "title": "Standard Library Essentials",
                "subtitle": "Formatting, I/O, JSON, Time, HTTP, Slog & Testing",
                "chapters": [
                    {
                        "id": "go-ch-8-stdlib",
                        "chapterNumber": "Chapter 8",
                        "title": "Standard Library Packages",
                        "sections": [
                            {
                                "id": "go-sec-8-1-fmt",
                                "sectionNumber": "8.1",
                                "title": "Fmt Verbs & String Building",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 22,
                                "blocks": [
                                    {
                                        "id": "go-blk-8-1-exp",
                                        "blockType": "explanation",
                                        "title": "Fmt Verbs & strings.Builder",
                                        "content": "Use `%v` for default format, `%+v` for struct fields, `%#v` for Go syntax, `%T` for type, and `%w` for error wrapping. Use `strings.Builder` for efficient loop string concatenation instead of `+=` which copies memory $O(n^2)$."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-8-2-strings",
                                "sectionNumber": "8.2",
                                "title": "Streaming I/O: io.Reader & io.Writer Composition",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 22,
                                "blocks": [
                                    {
                                        "id": "go-blk-8-2-exp",
                                        "blockType": "explanation",
                                        "title": "Reader/Writer Interface Composition",
                                        "content": "`io.Reader` and `io.Writer` allow composable streaming across files, network sockets, HTTP bodies, and compression streams without loading full payloads into RAM."
                                    },
                                    {
                                        "id": "go-blk-8-2-code",
                                        "blockType": "code_example",
                                        "title": "Streaming Gzip Copy",
                                        "codeLanguage": "go",
                                        "content": "f, _ := os.Open(\"data.gz\")\ndefer f.Close()\nzr, _ := gzip.NewReader(f)\ndefer zr.Close()\nio.Copy(os.Stdout, zr)"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-8-3-json",
                                "sectionNumber": "8.3",
                                "title": "Data Serialization (encoding/json)",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 23,
                                "blocks": [
                                    {
                                        "id": "go-blk-8-3-exp",
                                        "blockType": "explanation",
                                        "title": "JSON Struct Tags & Unexported Trap",
                                        "content": "JSON tags configure key serialization (`json:\"name,omitempty\"`). Unexported fields are SILENTLY ignored by `json.Marshal` and `Unmarshal`. `json.Decoder` handles streaming payloads cleanly."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-8-4-time",
                                "sectionNumber": "8.4",
                                "title": "Time Package & Monotonic Clock Readings",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 24,
                                "blocks": [
                                    {
                                        "id": "go-blk-8-4-exp",
                                        "blockType": "explanation",
                                        "title": "Monotonic Clocks & Time Formatting",
                                        "content": "`time.Now()` carries a monotonic clock reading immune to system wall-clock adjustments. Go time formatting uses the reference date: `Mon Jan 2 15:04:05 MST 2006`."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-8-5-nethttp",
                                "sectionNumber": "8.5",
                                "title": "HTTP Microservices (net/http Go 1.22+)",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 24,
                                "blocks": [
                                    {
                                        "id": "go-blk-8-5-exp",
                                        "blockType": "explanation",
                                        "title": "Go 1.22 Routing & HTTP Server Best Practices",
                                        "content": "Go 1.22 enhanced `http.ServeMux` with method matching and path parameters (`GET /items/{id}`). HTTP servers must configure explicit header and read timeouts. Clients must drain and close `resp.Body` to reuse connections."
                                    },
                                    {
                                        "id": "go-blk-8-5-code",
                                        "blockType": "code_example",
                                        "title": "Go 1.22 HTTP Server",
                                        "codeLanguage": "go",
                                        "content": "mux := http.NewServeMux()\nmux.HandleFunc(\"GET /items/{id}\", func(w http.ResponseWriter, r *http.Request) {\n\tid := r.PathValue(\"id\")\n\tfmt.Fprintf(w, \"Item %s\", id)\n})\nsrv := &http.Server{Addr: \":8080\", Handler: mux, ReadHeaderTimeout: 5 * time.Second}\nlog.Fatal(srv.ListenAndServe())"
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-8-6-slog",
                                "sectionNumber": "8.6",
                                "title": "Structured Logging with log/slog",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 25,
                                "blocks": [
                                    {
                                        "id": "go-blk-8-6-exp",
                                        "blockType": "explanation",
                                        "title": "Structured Log Output",
                                        "content": "Go 1.21 introduced `log/slog` for fast structured JSON and text logging with context attributes."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-8-7-testing",
                                "sectionNumber": "8.7",
                                "title": "Testing, Benchmarks, Fuzzing & Synctest",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 25,
                                "blocks": [
                                    {
                                        "id": "go-blk-8-7-exp",
                                        "blockType": "explanation",
                                        "title": "Table-Driven Testing Framework",
                                        "content": "Go testing relies on table-driven test slices with `t.Run()` subtests. Benchmarks use `b.Loop()` (Go 1.24+). Fuzzing (`f.Fuzz()`) mutates inputs to discover panic crashes."
                                    },
                                    {
                                        "id": "go-blk-8-7-code",
                                        "blockType": "code_example",
                                        "title": "Table-Driven Unit Test",
                                        "codeLanguage": "go",
                                        "content": "func TestSquare(t *testing.T) {\n\ttests := []struct{ in, want int }{\n\t\t{2, 4},\n\t\t{3, 9},\n\t}\n\tfor _, tt := range tests {\n\t\tif got := tt.in * tt.in; got != tt.want {\n\t\t\tt.Errorf(\"got %d, want %d\", got, tt.want)\n\t\t}\n\t}\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-9",
                "partNumber": 9,
                "title": "Tooling & Project Practice",
                "subtitle": "Build Tags, Static Binaries, Embed & Directory Organization",
                "chapters": [
                    {
                        "id": "go-ch-9-practice",
                        "chapterNumber": "Chapter 9",
                        "title": "Project Organization & Build Flags",
                        "sections": [
                            {
                                "id": "go-sec-9-1-tooling",
                                "sectionNumber": "9.1",
                                "title": "Cross-Compilation, Static Binaries & Embed",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 27,
                                "blocks": [
                                    {
                                        "id": "go-blk-9-1-exp",
                                        "blockType": "explanation",
                                        "title": "Static Binaries & Asset Embedding",
                                        "content": "Cross-compilation is driven by environment variables: `GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go build`. `//go:embed` compiles assets directly into the output binary."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-9-2-layout",
                                "sectionNumber": "9.2",
                                "title": "Project Directory Layout & internal/ Packages",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 27,
                                "blocks": [
                                    {
                                        "id": "go-blk-9-2-exp",
                                        "blockType": "explanation",
                                        "title": "Standard Directory Layout",
                                        "content": "Organize code by domain capability. Place executable entry points in `cmd/app/` and internal non-exported libraries inside `internal/`."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-10",
                "partNumber": 10,
                "title": "Performance & Runtime Internals",
                "subtitle": "Escape Analysis, GC Pacing, pprof Profiling & Iterators",
                "chapters": [
                    {
                        "id": "go-ch-10-performance",
                        "chapterNumber": "Chapter 10",
                        "title": "Runtime Performance & Profiling",
                        "sections": [
                            {
                                "id": "go-sec-10-1-escape",
                                "sectionNumber": "10.1",
                                "title": "Stack vs Heap & Escape Analysis (-gcflags='-m')",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 29,
                                "blocks": [
                                    {
                                        "id": "go-blk-10-1-exp",
                                        "blockType": "explanation",
                                        "title": "Escape Analysis & Allocation Triggers",
                                        "content": "Go allocates on the goroutine stack when the compiler proves a value does not outlive the frame; otherwise it escapes to the heap. Inspect escapes via `go build -gcflags='-m'`."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-10-2-memorylayout",
                                "sectionNumber": "10.2",
                                "title": "Struct Alignment & sync.Pool",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 29,
                                "blocks": [
                                    {
                                        "id": "go-blk-10-2-exp",
                                        "blockType": "explanation",
                                        "title": "Allocation Recycling with sync.Pool",
                                        "content": "`sync.Pool` recycles temporary allocations across goroutines to diminish GC allocation pressure on hot paths."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-10-3-gc",
                                "sectionNumber": "10.3",
                                "title": "Scheduler & GC Pacing (GOMEMLIMIT)",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 29,
                                "blocks": [
                                    {
                                        "id": "go-blk-10-3-exp",
                                        "blockType": "explanation",
                                        "title": "Tri-Color GC & Soft Memory Ceilings",
                                        "content": "Go uses a concurrent tri-color mark-sweep garbage collector paced by `GOGC`. `GOMEMLIMIT` (Go 1.19+) sets a soft memory limit preventing OOM container kills."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-10-4-leaks",
                                "sectionNumber": "10.4",
                                "title": "Goroutine Leak Detection & Prevention",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 30,
                                "blocks": [
                                    {
                                        "id": "go-blk-10-4-exp",
                                        "blockType": "explanation",
                                        "title": "Goroutine Leak Mechanics",
                                        "content": "Goroutines blocked indefinitely on unbuffered channel sends or receives leak memory permanently. Test for leaks using `uber-go/goleak`."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-10-5-pprof",
                                "sectionNumber": "10.5",
                                "title": "Profiling with pprof & Execution Tracer",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 30,
                                "blocks": [
                                    {
                                        "id": "go-blk-10-5-exp",
                                        "blockType": "explanation",
                                        "title": "pprof Profiling & Flame Graphs",
                                        "content": "Import `_ \"net/http/pprof\"` to expose live CPU and heap profiles. Generate flame graphs via `go tool pprof -http=:8081`."
                                    }
                                ]
                            },
                            {
                                "id": "go-sec-10-6-iterators",
                                "sectionNumber": "10.6",
                                "title": "Custom Iterators (Go 1.23+ range over functions)",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 30,
                                "blocks": [
                                    {
                                        "id": "go-blk-10-6-exp",
                                        "blockType": "explanation",
                                        "title": "Go 1.23 Standard Iterators",
                                        "content": "Go 1.23 introduced range over yield functions (`iter.Seq[T]`), standardizing lazy sequence iteration without materializing temporary slices."
                                    },
                                    {
                                        "id": "go-blk-10-6-code",
                                        "blockType": "code_example",
                                        "title": "Custom Yield Iterator",
                                        "codeLanguage": "go",
                                        "content": "func Backward[T any](s []T) iter.Seq[T] {\n\treturn func(yield func(T) bool) {\n\t\tfor i := len(s) - 1; i >= 0; i-- {\n\t\t\tif !yield(s[i]) { return }\n\t\t}\n\t}\n}"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-11",
                "partNumber": 11,
                "title": "Idioms & Pitfalls Checklist",
                "subtitle": "15 Critical Go Pitfalls & Production Fixes",
                "chapters": [
                    {
                        "id": "go-ch-11-pitfalls",
                        "chapterNumber": "Chapter 11",
                        "title": "Go Pitfalls & Fixes",
                        "sections": [
                            {
                                "id": "go-sec-11-1-pitfalls",
                                "sectionNumber": "11.1",
                                "title": "Master Go Pitfalls & Remedies Checklist",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 32,
                                "blocks": [
                                    {
                                        "id": "go-blk-11-1-chk",
                                        "blockType": "production_checklist",
                                        "title": "The Top 15 Go Pitfalls & Root Causes",
                                        "content": "1. Variable Shadowing with `:=`: Inner block redeclarations mask outer variables.\n2. Slice Append Aliasing: Sub-slices mutate shared arrays until capacity overflows.\n3. Typed Nil Interface Trap: Storing a typed `nil` pointer inside an `error` interface returns non-nil.\n4. Unexported JSON Fields: Lowercase struct fields are silently ignored by `json.Marshal`.\n5. Nil Map Writes: Writing to a `nil` map panics immediately.\n6. Concurrent Map Access: Unsynchronized map reads/writes crash the process unrecoverably.\n7. Mutex Value Copying: Copying a struct containing a Mutex copies its locked state.\n8. Goroutine Leaks: Blocked sends without receivers hold memory permanently.\n9. Unclosed HTTP Response Bodies: Omitting `resp.Body.Close()` leaks TCP connections.\n10. Forgotten Handler Return: Omitting `return` after `http.Error()` executes trailing logic.\n11. Pre-1.22 Loop Variable Capture: Shared loop variables across goroutines process duplicate values.\n12. Timer Churn with `time.After`: Calling `time.After` in a loop accumulates uncollected timers.\n13. Defer inside Loops: Deferred calls accumulate until the whole function returns.\n14. Integer Division Truncation: `3 / 2` yields `1`; convert to float before dividing.\n15. Range Value Copying: `for _, v := range items` mutates local copies, not slice elements."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "go-part-12",
                "partNumber": 12,
                "title": "Quick Reference Card",
                "subtitle": "CLI Commands & Architecture Heuristics",
                "chapters": [
                    {
                        "id": "go-ch-12-ref",
                        "chapterNumber": "Chapter 12",
                        "title": "Quick Reference Card",
                        "sections": [
                            {
                                "id": "go-sec-12-1-quickref",
                                "sectionNumber": "12.1",
                                "title": "Go Production Quick Reference",
                                "sourceDocument": "go-programming-key-concepts.pdf",
                                "sourcePage": 33,
                                "blocks": [
                                    {
                                        "id": "go-blk-12-1-cs",
                                        "blockType": "cheat_sheet",
                                        "title": "Go Engineering Decision Matrix",
                                        "content": "- Data: Use slices and structs; maps for fast key lookup; pointers only for mutation, large struct efficiency, or explicit identity.\n- Interfaces: Accept small consumer-side interfaces; return concrete types.\n- Concurrency: Use `errgroup` with `SetLimit` for parallel tasks; Mutex for shared state; channels for transferring ownership; context everywhere."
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
    print("Generated go_handbook.json successfully.")

def build_linux_handbook():
    print("Building Linux Handbook (linux_handbook.json)...")
    handbook = {
        "id": "linux-handbook",
        "stackId": "linux",
        "title": "Linux Core Architecture & Systems Engineering Handbook",
        "subtitle": "Kernel Architecture, Task Scheduling, Virtual Memory, Storage, Networking, Security & Command Reference",
        "version": VERSION,
        "description": "Comprehensive Linux systems engineering reference covering Kernel Architecture & Syscalls, Boot Chain & Modules, Task Execution & CFS Scheduler, Namespaces & Cgroups v2, Virtual Memory & Buddy/Slab Allocators, Page Cache & Swap, VFS & Storage Schedulers, Mounts & OverlayFS, Network Stack & Netfilter, Container CNI & eBPF, Security Capabilities & Seccomp, Cross-Platform Command Matrix, and 25-Domain Systems Glossary.",
        "parts": [
            {
                "id": "linux-part-1",
                "partNumber": 1,
                "title": "Kernel Architecture & Boot Subsystem",
                "subtitle": "Monolithic Kernel, System Calls, Boot Chain & Loadable Modules",
                "chapters": [
                    {
                        "id": "linux-ch-1-kernel",
                        "chapterNumber": "Chapter 1",
                        "title": "Kernel Mode & Boot Architecture",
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
                                        "title": "CPU Ring 0 vs Ring 3 Privilege Levels & vDSO",
                                        "content": "Linux runs user applications in CPU Ring 3 (unprivileged) and the kernel in Ring 0 (privileged). System calls (`syscall` / `sysenter`) transition execution mode from Ring 3 to Ring 0 via the kernel vector table, saving registers and validating user pointers. The vDSO (virtual Dynamic Shared Object) maps kernel memory into user space to execute hot read-only calls (`clock_gettime`, `getcpu`) directly in user space without triggering syscall overhead."
                                    },
                                    {
                                        "id": "linux-blk-1-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Strace & vDSO Verification Commands",
                                        "codeLanguage": "bash",
                                        "content": "strace -c -p <PID>                  # System call frequency & latency summary\nstrace -f date 2>&1 | grep clock_gettime  # Verify absence of syscall (vDSO proof)\ncat /proc/self/maps | grep vdso     # Inspect vDSO memory mapping"
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-1-2-boot",
                                "sectionNumber": "1.2",
                                "title": "Boot Sequence: Firmware, GRUB, Initramfs to systemd",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "linux-blk-1-2-exp",
                                        "blockType": "explanation",
                                        "title": "The Boot Chain Architecture",
                                        "content": "1. UEFI Firmware initializes hardware, checks Secure Boot signatures, and executes GRUB from the EFI System Partition.\n2. GRUB loads `vmlinuz` (compressed kernel) and `initramfs` (cpio archive) into RAM and passes kernel parameters (`/proc/cmdline`).\n3. Kernel decompressor initializes early allocators (`memblock`) and spawns PID 1 (userspace init) and PID 2 (`kthreadd`).\n4. `initramfs` loads storage/network drivers, mounts the real root filesystem, and calls `switch_root`.\n5. `systemd` (PID 1) executes topological sort over unit dependency graphs (`Wants`/`After`) and activates services."
                                    },
                                    {
                                        "id": "linux-blk-1-2-cmd",
                                        "blockType": "code_example",
                                        "title": "Boot Diagnostics & Initialization Inspection",
                                        "codeLanguage": "bash",
                                        "content": "systemd-analyze critical-chain      # Analyze boot bottleneck dependency path\njournalctl -b -k | head -50          # Kernel init log sequence\ncat /proc/cmdline                    # Inspect GRUB boot parameters"
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-1-3-modules",
                                "sectionNumber": "1.3",
                                "title": "Kernel Modules & udev Hardware Discovery",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 2,
                                "blocks": [
                                    {
                                        "id": "linux-blk-1-3-exp",
                                        "blockType": "explanation",
                                        "title": "Loadable Kernel Modules (.ko) & Security Risks",
                                        "content": "Kernel modules are relocatable ELF objects loaded dynamically into Ring 0 via `finit_module(2)`. `insmod` loads single files; `modprobe` resolves dependency graphs via `modules.dep`. Hardware discovery triggers `udev` modalias events. In container environments, kernel modules are host-global: `CAP_SYS_MODULE` allows node takeover."
                                    },
                                    {
                                        "id": "linux-blk-1-3-cmd",
                                        "blockType": "code_example",
                                        "title": "Module Management Commands",
                                        "codeLanguage": "bash",
                                        "content": "lsmod                                # List active kernel modules and refcounts\nsudo modprobe overlay                # Load overlay filesystem module with dependencies\nls -l /sys/module/overlay/parameters # Inspect module runtime parameters"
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
                "title": "Process Subsystem, Scheduler & Container Isolation",
                "subtitle": "Tasks, Clone, Signals, CFS Scheduler, Namespaces & cgroups v2",
                "chapters": [
                    {
                        "id": "linux-ch-2-processes",
                        "chapterNumber": "Chapter 2",
                        "title": "Process Execution & Isolation Mechanics",
                        "sections": [
                            {
                                "id": "linux-sec-2-1-tasks",
                                "sectionNumber": "2.1",
                                "title": "Task Structure, Process States & Reparenting",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "linux-blk-2-1-exp",
                                        "blockType": "explanation",
                                        "title": "task_struct & Process State Machine",
                                        "content": "Every process and thread is represented in the kernel by a `task_struct`. States: `R` (Running/Runnable), `S` (Interruptible Sleep), `D` (Uninterruptible Sleep - I/O/Lock wait), `Z` (Zombie - terminated awaiting parent waitpid), `T` (Stopped). Orphans are reparented to PID 1 or subreapers."
                                    },
                                    {
                                        "id": "linux-blk-2-1-cmd",
                                        "blockType": "code_example",
                                        "title": "Process State Inspection",
                                        "codeLanguage": "bash",
                                        "content": "ps aux --sort=-%cpu                 # Top CPU consuming processes\ncat /proc/<PID>/status | grep State # Detailed task state\ncat /proc/<PID>/wchan               # Inspect kernel function where D-state is blocked"
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-2-2-clone",
                                "sectionNumber": "2.2",
                                "title": "Thread Execution & clone(2) Mechanics",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 3,
                                "blocks": [
                                    {
                                        "id": "linux-blk-2-2-exp",
                                        "blockType": "explanation",
                                        "title": "1:1 Task Threading & clone(2) Flags",
                                        "content": "Linux treats threads as ordinary `task_struct` objects created via `clone(2)`. Passing `CLONE_VM`, `CLONE_FS`, `CLONE_FILES`, and `CLONE_SIGHAND` shares virtual memory and file descriptors, creating a POSIX thread. `execve` replaces task memory space with a new binary image."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-2-3-signals",
                                "sectionNumber": "2.3",
                                "title": "Signal Dispatch Mechanics & Termination Rules",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "linux-blk-2-3-exp",
                                        "blockType": "explanation",
                                        "title": "SIGTERM vs SIGKILL & Signal Handlers",
                                        "content": "Signals are asynchronous kernel notifications. `SIGTERM` (15) allows graceful cleanup. `SIGKILL` (9) and `SIGSTOP` (19) cannot be caught or ignored, immediately ending execution without resource cleanup."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-2-4-cfs",
                                "sectionNumber": "2.4",
                                "title": "Completely Fair Scheduler (CFS) Mechanics",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "linux-blk-2-4-exp",
                                        "blockType": "explanation",
                                        "title": "vruntime & Red-Black Tree Scheduling",
                                        "content": "CFS tracks CPU time via virtual runtime (`vruntime`) scaled by task nice values. Tasks with the lowest `vruntime` are picked next from a red-black tree. Latency target (`sched_latency_ns`) and min granularity (`sched_min_granularity_ns`) prevent context switch churn."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-2-5-namespaces",
                                "sectionNumber": "2.5",
                                "title": "Kernel Namespaces Isolation Primitives",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 4,
                                "blocks": [
                                    {
                                        "id": "linux-blk-2-5-exp",
                                        "blockType": "explanation",
                                        "title": "nsproxy & 8 Namespace Types",
                                        "content": "Namespaces restrict what a task can see. Kernel `nsproxy` links 8 namespace types: Mount (`mnt`), PID (`pid`), Network (`net`), IPC (`ipc`), UTS (`uts`), User (`user`), Cgroup (`cgroup`), and Time (`time`). `unshare(2)` creates new namespaces; `setns(2)` joins existing ones."
                                    },
                                    {
                                        "id": "linux-blk-2-5-cmd",
                                        "blockType": "code_example",
                                        "title": "Namespace Debugging Commands",
                                        "codeLanguage": "bash",
                                        "content": "lsns -t net                         # List all active network namespaces\nnsenter -t <PID> -n ip addr         # Execute ip addr inside container network namespace"
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-2-6-cgroups",
                                "sectionNumber": "2.6",
                                "title": "Control Groups (cgroups v2) & Kubernetes Resource Limits",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "linux-blk-2-6-exp",
                                        "blockType": "explanation",
                                        "title": "cgroups v2 Single Unified Hierarchy",
                                        "content": "cgroups cap resource consumption (CPU, Memory, I/O). cgroups v2 enforces a single unified hierarchy. Kubernetes requests map to `cpu.weight` and `memory.min`; limits map to `cpu.max` and `memory.max`."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "linux-part-3",
                "partNumber": 3,
                "title": "Memory Subsystem & Storage Performance",
                "subtitle": "Virtual Memory, Page Cache, Swap, Ext4/XFS & Disk I/O",
                "chapters": [
                    {
                        "id": "linux-ch-3-memory",
                        "chapterNumber": "Chapter 3",
                        "title": "Virtual Memory & Storage Engineering",
                        "sections": [
                            {
                                "id": "linux-sec-3-1-virtmem",
                                "sectionNumber": "3.1",
                                "title": "Virtual Memory, Page Tables & Page Faults",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "linux-blk-3-1-exp",
                                        "blockType": "explanation",
                                        "title": "MMU Page Table Walk & Minor/Major Faults",
                                        "content": "Virtual memory maps virtual addresses to physical pages via 4-level/5-level page tables cached in TLB. Minor page faults allocate RAM frames; major page faults fetch missing data from disk block storage."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-3-2-buddy-slab",
                                "sectionNumber": "3.2",
                                "title": "Physical Memory: Buddy Allocator & SLAB/SLUB",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "linux-blk-3-2-exp",
                                        "blockType": "explanation",
                                        "title": "Page Frame Allocator & Kernel Object Caches",
                                        "content": "Buddy Allocator manages physical page frames in power-of-two orders. SLAB/SLUB allocators partition page frames into small object caches (`kmem_cache`) for kernel structs (`task_struct`, `dentry`, `inode`)."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-2-1-pagecache",
                                "sectionNumber": "3.3",
                                "title": "Page Cache, Dirty Pages & Flush Daemon (wb_work)",
                                "sourceDocument": "Linux Disk Engineering Booklet",
                                "sourcePage": 5,
                                "blocks": [
                                    {
                                        "id": "linux-blk-3-3-mech",
                                        "blockType": "mechanism",
                                        "title": "Dirty Page Writeback Mechanics",
                                        "content": "Writes to disk files modify pages in RAM (Page Cache) marked as 'dirty'. Kernel background worker threads (flusher threads) asynchronously sync dirty pages to block storage based on /proc/sys/vm/dirty_background_ratio and dirty_ratio thresholds."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-3-4-swap",
                                "sectionNumber": "3.4",
                                "title": "Anonymous Memory, Swapping & Page Reclaim",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "linux-blk-3-4-exp",
                                        "blockType": "explanation",
                                        "title": "Swappiness & LRU List Reclaim",
                                        "content": "Page reclaim moves inactive pages to swap storage. `vm.swappiness` controls the ratio of anonymous page swapping vs file page eviction."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-3-5-oom",
                                "sectionNumber": "3.5",
                                "title": "Memory Pressure (PSI) & OOM Killer Heuristics",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 6,
                                "blocks": [
                                    {
                                        "id": "linux-blk-3-5-exp",
                                        "blockType": "explanation",
                                        "title": "PSI & OOM Score Calculation",
                                        "content": "Pressure Stall Information (PSI `/proc/pressure/memory`) tracks memory stall percentages. When RAM is exhausted, the OOM Killer selects tasks with highest `oom_score` (adjusted by `oom_score_adj`) for `SIGKILL`."
                                    },
                                    {
                                        "id": "linux-blk-3-5-cmd",
                                        "blockType": "code_example",
                                        "title": "OOM Log Triage Commands",
                                        "codeLanguage": "bash",
                                        "content": "dmesg -T | grep -i 'killed process' # Inspect kernel OOM termination events\ncat /proc/pressure/memory            # Inspect current memory pressure stalls"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "linux-part-4",
                "partNumber": 4,
                "title": "VFS, Filesystems & Container Storage",
                "subtitle": "VFS, Ext4/XFS, Block I/O Schedulers & OverlayFS",
                "chapters": [
                    {
                        "id": "linux-ch-4-storage",
                        "chapterNumber": "Chapter 4",
                        "title": "Storage Layer & Filesystem Mechanics",
                        "sections": [
                            {
                                "id": "linux-sec-4-1-vfs",
                                "sectionNumber": "4.1",
                                "title": "Virtual Filesystem (VFS) Architecture",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "linux-blk-4-1-exp",
                                        "blockType": "explanation",
                                        "title": "VFS Objects: Dentry, Inode & File Tables",
                                        "content": "VFS provides a unified interface over concrete filesystems. Core objects: `dentry` (directory entry name cache), `inode` (filesystem metadata & block pointers), `file` (open file descriptor state)."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-4-2-filesystems",
                                "sectionNumber": "4.2",
                                "title": "Ext4 & XFS Storage Engineering",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 7,
                                "blocks": [
                                    {
                                        "id": "linux-blk-4-2-exp",
                                        "blockType": "explanation",
                                        "title": "Ext4 Extents & Journaling Modes",
                                        "content": "Ext4 organizes storage into block groups using extent trees. Journaling modes: `journal` (data + metadata), `ordered` (default: write data before metadata journal commit), `writeback`."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-4-3-blockio",
                                "sectionNumber": "4.3",
                                "title": "Block I/O Layer & Storage Schedulers",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "linux-blk-4-3-exp",
                                        "blockType": "explanation",
                                        "title": "bio Structures & Multi-Queue Block Layer",
                                        "content": "I/O requests are packaged in `bio` structures. Multi-queue (`blk-mq`) maps CPU submission queues to hardware dispatch queues. Schedulers: `none` (NVMe), `mq-deadline`, `bfq`."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-4-4-overlayfs",
                                "sectionNumber": "4.4",
                                "title": "Mounts, pivot_root & Container OverlayFS",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 8,
                                "blocks": [
                                    {
                                        "id": "linux-blk-4-4-exp",
                                        "blockType": "explanation",
                                        "title": "OverlayFS Composition & pivot_root",
                                        "content": "OverlayFS combines read-only `lowerdir` image layers with a writable `upperdir` layer into a `merged` view using Copy-on-Write (CoW). `pivot_root` swaps the container root filesystem cleanly."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "linux-part-5",
                "partNumber": 5,
                "title": "Network Stack & Container CNI",
                "subtitle": "sk_buff, Netfilter, iptables, nftables, veth & eBPF",
                "chapters": [
                    {
                        "id": "linux-ch-5-network",
                        "chapterNumber": "Chapter 5",
                        "title": "Kernel Networking & Packet Traversal",
                        "sections": [
                            {
                                "id": "linux-sec-5-1-netstack",
                                "sectionNumber": "5.1",
                                "title": "Kernel Network Architecture & sk_buff Traversal",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "linux-blk-5-1-exp",
                                        "blockType": "explanation",
                                        "title": "sk_buff Structure & NAPI Polling",
                                        "content": "Packets traverse the network stack inside `sk_buff` socket buffers. NAPI combines interrupt handling with polling under high load to prevent interrupt storms."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-5-2-netfilter",
                                "sectionNumber": "5.2",
                                "title": "Netfilter, Connection Tracking & nftables",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "linux-blk-5-2-exp",
                                        "blockType": "explanation",
                                        "title": "Netfilter Hooks & Conntrack",
                                        "content": "Netfilter exposes 5 packet hooks (PREROUTING, INPUT, FORWARD, OUTPUT, POSTROUTING). `conntrack` tracks TCP/UDP session states. `nftables` replaces iptables with a fast bytecode evaluation engine."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-5-3-podnet",
                                "sectionNumber": "5.3",
                                "title": "Pod Networking: veth, Bridges & Cilium eBPF",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 9,
                                "blocks": [
                                    {
                                        "id": "linux-blk-5-3-exp",
                                        "blockType": "explanation",
                                        "title": "veth Pairs & eBPF Datapath",
                                        "content": "Containers communicate via `veth` virtual ethernet pairs connected to host network namespaces or bridges. Advanced CNIs (Cilium) bypass netfilter using eBPF programs attached to XDP and tc hooks."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "linux-part-6",
                "partNumber": 6,
                "title": "Security, Isolation & Observability",
                "subtitle": "Capabilities, Seccomp, eBPF Tracing & Kernel Diagnostics",
                "chapters": [
                    {
                        "id": "linux-ch-6-observability",
                        "chapterNumber": "Chapter 6",
                        "title": "Kernel Security & Observability",
                        "sections": [
                            {
                                "id": "linux-sec-6-1-capabilities",
                                "sectionNumber": "6.1",
                                "title": "POSIX Capabilities Mechanics (~40 bits)",
                                "sourceDocument": "Linux Internals Definitions Glossary",
                                "sourcePage": 11,
                                "blocks": [
                                    {
                                        "id": "linux-blk-6-1-exp",
                                        "blockType": "explanation",
                                        "title": "Granular Root Privilege Division",
                                        "content": "Capabilities divide root privileges into ~40 discrete bits. Thread sets: Effective, Permitted, Bounding, Inheritable, Ambient. `privileged: true` grants all capabilities, bypassing container boundaries."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-6-2-seccomp",
                                "sectionNumber": "6.2",
                                "title": "Seccomp BPF System Call Filtering",
                                "sourceDocument": "Linux Internals Definitions Glossary",
                                "sourcePage": 11,
                                "blocks": [
                                    {
                                        "id": "linux-blk-6-2-exp",
                                        "blockType": "explanation",
                                        "title": "Syscall Filtering with no_new_privs",
                                        "content": "Seccomp evaluates BPF filters at every syscall entry. `no_new_privs` prevents setuid binaries from escalating privileges. The container `RuntimeDefault` profile blocks unsafe syscalls."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-6-3-ebpf",
                                "sectionNumber": "6.3",
                                "title": "Tracing & Profiling: strace, perf & eBPF",
                                "sourceDocument": "Linux Internals Complete Course",
                                "sourcePage": 11,
                                "blocks": [
                                    {
                                        "id": "linux-blk-6-3-exp",
                                        "blockType": "explanation",
                                        "title": "Observability Stack & eBPF Verifier",
                                        "content": "`strace` uses ptrace (high overhead). `perf` samples PMU counters. eBPF runs kernel-verified sandboxed bytecode attached to kprobes, tracepoints, and uprobes with zero overhead."
                                    }
                                ]
                            },
                            {
                                "id": "linux-sec-6-4-diagnostics",
                                "sectionNumber": "6.4",
                                "title": "Kernel Logs & Diagnostics Triage",
                                "sourceDocument": "Linux Internals Definitions Glossary",
                                "sourcePage": 12,
                                "blocks": [
                                    {
                                        "id": "linux-blk-6-4-exp",
                                        "blockType": "explanation",
                                        "title": "printk Ring Buffer & Hung Task Warnings",
                                        "content": "The kernel logs to a `printk` ring buffer inspectable via `dmesg`. Tasks blocked >120s trigger hung-task warnings with kernel stack traces."
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "linux-part-7",
                "partNumber": 7,
                "title": "Cross-Platform Command Reference Matrix",
                "subtitle": "Linux, macOS & PowerShell Side-by-Side Reference",
                "chapters": [
                    {
                        "id": "linux-ch-7-commands",
                        "chapterNumber": "Chapter 7",
                        "title": "Cross-Platform Command Reference",
                        "sections": [
                            {
                                "id": "linux-sec-7-1-cmd-matrix",
                                "sectionNumber": "7.1",
                                "title": "Comprehensive Cross-Platform Command Matrix",
                                "sourceDocument": "Linux-macOS-PowerShell-Command-Reference.pdf",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "linux-blk-7-1-ref",
                                        "blockType": "cheat_sheet",
                                        "title": "Files, Processes, Networking & Services Matrix",
                                        "content": "Task | Linux | macOS | PowerShell\n---|---|---|---\nList files | ls -la | ls -la | Get-ChildItem (ls, dir)\nFollow log | tail -f file | tail -f file | Get-Content file -Wait -Tail 10\nFind text | grep -ri 'pat' dir | grep -ri 'pat' dir | Get-ChildItem dir -Recurse | Select-String 'pat'\nProcess list | ps aux | ps aux | Get-Process\nListening ports | ss -tlnp | lsof -iTCP -sTCP:LISTEN | Get-NetTCPConnection -State Listen\nService status | systemctl status ssh | launchctl print system/ssh | Get-Service ssh\nDNS lookup | dig host | dig host | Resolve-DnsName host\nHTTP request | curl -s url | curl -s url | Invoke-RestMethod url"
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "linux-part-8",
                "partNumber": 8,
                "title": "Linux Systems Engineering Glossary",
                "subtitle": "25-Domain Kernel & Systems Engineering Definitions",
                "chapters": [
                    {
                        "id": "linux-ch-8-glossary",
                        "chapterNumber": "Chapter 8",
                        "title": "Master Systems Glossary",
                        "sections": [
                            {
                                "id": "linux-sec-8-1-glossary",
                                "sectionNumber": "8.1",
                                "title": "25-Domain Master Systems Glossary",
                                "sourceDocument": "Linux Internals Definitions Glossary",
                                "sourcePage": 1,
                                "blocks": [
                                    {
                                        "id": "linux-blk-8-1-glo",
                                        "blockType": "explanation",
                                        "title": "Master Kernel Glossary Definitions",
                                        "content": "1. Syscall Entry: Transition from CPU Ring 3 to Ring 0 via vector table.\n2. PID 1 & PID 2: PID 1 runs userspace init (systemd); PID 2 (`kthreadd`) is parent of all kernel threads.\n3. Module Vermagic: Version signature string ensuring module compatibility with running kernel.\n4. Process D-State: Uninterruptible sleep state waiting for hardware I/O or lock acquisition.\n5. CFS vruntime: Virtual runtime tracking CPU execution time scaled by nice level.\n6. Namespaces: Kernel isolation wrapper partitioning system resources across 8 types.\n7. cgroups v2: Unified hierarchy controlling CPU, Memory, and I/O resource limits.\n8. Page Fault: MMU exception handling unmapped (minor) or swapped/disk-backed (major) pages.\n9. Buddy Allocator: Kernel physical memory allocator managing power-of-two page frame orders.\n10. SLAB/SLUB: Kernel object allocator carving page frames into reusable struct caches.\n11. Page Cache: Kernel RAM cache storing disk file blocks for fast read/write operations.\n12. Dirty Page Writeback: Asynchronous flushing of modified RAM pages to block storage by flusher threads.\n13. Swappiness: Sysctl parameter balancing anonymous page swapping vs file page eviction.\n14. OOM Killer: Kernel algorithm terminating processes with highest `oom_score` under memory exhaustion.\n15. VFS: Abstraction layer presenting a unified interface over heterogeneous filesystems.\n16. Ext4 Extents: Contiguous block allocations replacing indirect block pointers in Ext4.\n17. OverlayFS: Union filesystem layering read-only `lowerdir` and writable `upperdir` with Copy-on-Write.\n18. bio Structure: Kernel block I/O request container representing in-flight I/O operations.\n19. sk_buff: Socket buffer structure carrying packet data through the network stack.\n20. Netfilter Hooks: 5 kernel entry points inspecting and filtering IP packets.\n21. Conntrack: Kernel stateful connection tracking table maintaining active connection states.\n22. Capabilities: POSIX bitmask partitioning root privileges into ~40 distinct permission bits.\n23. Seccomp BPF: Kernel syscall filter evaluating BPF programs at every syscall entry.\n24. eBPF: Sandboxed kernel bytecode engine executing verified programs at tracepoints and network hooks.\n25. PSI: Pressure Stall Information tracking CPU, Memory, and I/O resource starvation percentages."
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
    print("Generated linux_handbook.json successfully.")

def build_go_concepts():
    print("Building Go Concept Pack (go.json)...")
    pack = {
        "schema": 1,
        "pack": "go",
        "title": "Go",
        "version": VERSION,
        "concepts": [
            {
                "id": "go.basics", "title": "Go Toolchain & Module Basics", "tier": 1,
                "plain": "Go compiles to a single static binary with built-in tools for building, formatting, testing, and dependency tracking.",
                "why": "Fast build times and single-binary deployments make Go ideal for cloud infrastructure and services.",
                "how": ["go.mod defines module identity and dependencies.", "go build, go test -race, go vet, and gofmt come with the toolchain.", "Capitalized names are public/exported; lowercase names are package-private."],
                "try": "go mod init example.com/app && go test -race ./...",
                "gotchas": ["Unused variables and imports are compile-time errors."],
                "related": ["go.zero", "go.modules"],
                "check": {"q": "How does Go decide if a symbol is exported?", "a": "If its identifier starts with a capital letter."}
            },
            {
                "id": "go.zero", "title": "Zero Values & Short Declarations", "tier": 1,
                "plain": "Every variable starts with a safe zero default (0, false, empty string, nil), and := declares and infers types in one step.",
                "why": "Guaranteed zero values eliminate uninitialized memory bugs.",
                "how": ["var n int is 0; var s string is empty; pointers, maps, and slices default to nil.", ":= works inside functions.", "A nil slice can be appended to; a nil map write panics."],
                "try": "var n int; s := \"hi\"",
                "gotchas": ["Shadowing: using := in an inner block creates a new variable that hides an outer variable."],
                "related": ["go.maps", "go.slices"],
                "check": {"q": "What happens when you write to a nil map?", "a": "The runtime panics immediately."}
            },
            {
                "id": "go.slices", "title": "Slices & Capacity Growth", "tier": 1,
                "plain": "A slice is a 24-byte header: a pointer to an array, length, and capacity.",
                "why": "Slices provide dynamic arrays, but sub-slice memory sharing can cause aliasing bugs.",
                "how": ["append reuses the underlying array if capacity allows, otherwise it allocates a bigger array.", "make([]T, 0, n) preallocates capacity for n elements.", "Three-index slicing s[i:j:k] clips slice capacity to prevent accidental overwrites."],
                "try": "s := make([]int, 0, 10); s = append(s, 1)",
                "gotchas": ["Two slices sharing an array can silently overwrite each other's data; use slices.Clone when independence is needed."],
                "related": ["go.maps", "go.zero"],
                "check": {"q": "Why can appending to one slice modify another?", "a": "Both slices share the same underlying memory array until capacity is exceeded."}
            },
            {
                "id": "go.maps", "title": "Maps & Concurrency Rules", "tier": 1,
                "plain": "A map stores key-value pairs with O(1) average lookup; iteration order is randomized.",
                "why": "Maps are standard lookup tables with strict rules around nil state and concurrency.",
                "how": ["Use v, ok := m[k] to distinguish a stored zero value from a missing key.", "Reading a nil map returns zero values; writing to a nil map panics.", "Maps are not safe for concurrent writes."],
                "try": "m := map[string]int{}; v, ok := m[\"a\"]",
                "gotchas": ["Concurrent writes to a map crash the program unrecoverably; protect with sync.RWMutex."],
                "related": ["go.sync", "go.zero"],
                "check": {"q": "How do you check if a map key exists?", "a": "Use the second return value: v, ok := m[k]."}
            },
            {
                "id": "go.structs", "title": "Structs, Embedding & Pointers", "tier": 1,
                "plain": "A struct groups fields. Methods attach to types with value or pointer receivers.",
                "why": "Receiver selection decides whether a method can mutate caller state or pass a copy.",
                "how": ["Use pointer receivers (*T) when mutating state or for large structs.", "Maintain receiver consistency across a type.", "Struct embedding promotes fields and methods (composition over inheritance)."],
                "try": "func (c *Counter) Inc() { c.n++ }",
                "gotchas": ["Value receivers work on a copy; mutations inside a value receiver disappear."],
                "related": ["go.interfaces"],
                "check": {"q": "Which receiver type allows a method to mutate struct state?", "a": "A pointer receiver (*T)."}
            },
            {
                "id": "go.interfaces", "title": "Interfaces & The Typed Nil Trap", "tier": 1,
                "plain": "An interface specifies a method set; types satisfy it implicitly without explicit declarations.",
                "why": "Implicit interfaces promote loose coupling and testability.",
                "how": ["Keep interfaces small and define them at the consumption site.", "Accept interfaces, return concrete types.", "Interface values are (type, value) tuples."],
                "try": "type Reader interface { Read(p []byte) (int, error) }",
                "gotchas": ["An interface holding a typed nil pointer (e.g. *MyError(nil)) is NOT nil ((T, nil) != nil), causing return err != nil to evaluate to true!"],
                "related": ["go.structs", "go.errors"],
                "check": {"q": "Why is an interface holding a nil pointer not equal to nil?", "a": "Because its internal type field is populated, so (type, nil) != nil."}
            },
            {
                "id": "go.errors", "title": "Errors, Wrapping (%w) & As/Is", "tier": 1,
                "plain": "Errors are values returned explicitly; fmt.Errorf(\"%w\", err) wraps errors into inspectable chains.",
                "why": "Explicit error values enable typed error propagation and sentinel checking.",
                "how": ["if err != nil { return err }", "Wrap errors with fmt.Errorf(\"...: %w\", err).", "errors.Is checks sentinel errors; errors.As extracts custom error types."],
                "try": "if err != nil { return fmt.Errorf(\"read: %w\", err) }",
                "gotchas": ["Comparing wrapped errors with == fails; always use errors.Is or errors.As."],
                "related": ["go.defer", "go.interfaces"],
                "check": {"q": "What function checks if a wrapped error chain contains a sentinel error?", "a": "errors.Is(err, target)."}
            },
            {
                "id": "go.generics", "title": "Generics & Type Constraints", "tier": 1,
                "plain": "Generics ([T Constraint]) allow type-safe algorithms and data structures without runtime interface boxing.",
                "why": "Reduces boilerplate for collection utilities while maintaining compile-time type safety.",
                "how": ["Define generic functions: func Min[T constraints.Ordered](a, b T) T.", "Create generic types: type Set[K comparable] map[K]struct{}.", "~T matches underlying types."],
                "try": "func Map[T, U any](s []T, f func(T) U) []U",
                "gotchas": ["Do not use generics when simple interfaces or concrete types suffice."],
                "related": ["go.interfaces"],
                "check": {"q": "What constraint allows key equality checking in maps?", "a": "comparable."}
            },
            {
                "id": "go.goroutines", "title": "Goroutines & GMP Scheduler", "tier": 1,
                "plain": "A goroutine is a lightweight concurrent task managed by Go's GMP runtime scheduler.",
                "why": "Cheap goroutines (2KB initial stack) allow scaling to millions of concurrent operations.",
                "how": ["Start with go func().", "Stacks grow dynamically in contiguous memory.", "When main returns, all goroutines terminate instantly."],
                "try": "go func() { doWork() }()",
                "gotchas": ["Unbounded goroutine creation without worker pools can exhaust memory."],
                "related": ["go.channels", "go.sync"],
                "check": {"q": "Initial stack size of a Goroutine?", "a": "2KB."}
            },
            {
                "id": "go.channels", "title": "Channels & Select Multiplexing", "tier": 1,
                "plain": "Channels pass values safely between goroutines. select multiplexes channel operations.",
                "why": "Channels implement 'share memory by communicating' concurrency.",
                "how": ["Unbuffered channels synchronize sender and receiver; buffered channels queue values.", "Senders close channels; receivers detect closure via v, ok := <-ch.", "select waits on multiple channels."],
                "try": "ch := make(chan int, 1); ch <- 1; v := <-ch",
                "gotchas": ["Sending to or closing a closed channel panics."],
                "related": ["go.goroutines", "go.context"],
                "check": {"q": "What happens when receiving from a closed channel?", "a": "Returns the element zero value immediately with ok == false."}
            },
            {
                "id": "go.sync", "title": "Sync Primitives & Race Detector", "tier": 2,
                "plain": "Protect shared state with Mutex, atomic operations, or errgroup.",
                "why": "Data races cause undefined behavior and silent memory corruption.",
                "how": ["sync.Mutex protects critical sections.", "golang.org/x/sync/errgroup manages error propagation and concurrency limits.", "go test -race finds concurrent data races."],
                "try": "go test -race ./...",
                "gotchas": ["Copying a struct containing a Mutex copies its lock state; pass pointers."],
                "related": ["go.maps", "go.goroutines"],
                "check": {"q": "Which tool flag detects concurrent memory data races?", "a": "-race."}
            },
            {
                "id": "go.context", "title": "Context Cancellation & Deadlines", "tier": 2,
                "plain": "context.Context propagates deadlines, cancellation signals, and request values down call chains.",
                "why": "Prevents abandoned downstream tasks from wasting server CPU and memory.",
                "how": ["context.WithTimeout(ctx, 2*time.Second) sets deadlines.", "Pass ctx as first parameter.", "Always call defer cancel()."],
                "try": "ctx, cancel := context.WithTimeout(ctx, 2*time.Second); defer cancel()",
                "gotchas": ["Ignoring ctx.Done() in long-running loops prevents cancellation."],
                "related": ["go.channels", "go.defer"],
                "check": {"q": "Why defer cancel() immediately after creating a timeout context?", "a": "To release context timers even if work finishes early."}
            },
            {
                "id": "go.defer", "title": "Defer, Panic & Recover", "tier": 2,
                "plain": "defer guarantees cleanup execution before function return. panic stops normal flow; recover catches panics.",
                "why": "defer guarantees resource cleanup (file closes, mutex unlocks).",
                "how": ["Deferred calls run in LIFO order.", "Arguments evaluate immediately at defer declaration.", "recover() in a deferred function catches panics."],
                "try": "defer f.Close()",
                "gotchas": ["Calling defer inside a loop holds resources open until the entire surrounding function completes."],
                "related": ["go.errors", "go.context"],
                "check": {"q": "In what order do multiple deferred calls execute?", "a": "Last-In, First-Out (LIFO)."}
            },
            {
                "id": "go.stdlib", "title": "Standard Library: I/O, JSON & HTTP", "tier": 2,
                "plain": "Go stdlib provides io.Reader/Writer streaming, encoding/json, and net/http Go 1.22 routing.",
                "why": "High-performance production microservices require zero external dependencies.",
                "how": ["io.Copy streams between Readers and Writers.", "http.ServeMux in Go 1.22 supports method and path wildcards (GET /items/{id}).", "log/slog gives structured JSON logging."],
                "try": "mux.HandleFunc(\"GET /items/{id}\", handler)",
                "gotchas": ["Always drain and close resp.Body on HTTP clients to reuse TCP connections."],
                "related": ["go.interfaces", "go.context"],
                "check": {"q": "What happens if HTTP response body is not closed?", "a": "TCP connections cannot be reused (keep-alive leak)."}
            },
            {
                "id": "go.performance", "title": "Performance: Escape Analysis & pprof", "tier": 2,
                "plain": "Escape analysis decides stack vs heap allocation. pprof profiles CPU, heap, and goroutines.",
                "why": "Keeping allocations on the stack reduces GC pauses and memory footprint.",
                "how": ["Inspect escape decisions with go build -gcflags='-m'.", "GOMEMLIMIT sets soft container memory ceilings.", "Profile using go tool pprof http://localhost:6060/debug/pprof/profile."],
                "try": "go build -gcflags='-m' ./...",
                "gotchas": ["Returning pointers to local variables causes heap escape."],
                "related": ["go.goroutines", "go.zero"],
                "check": {"q": "Which environment variable sets a soft memory limit for Go in containers?", "a": "GOMEMLIMIT."}
            }
        ]
    }

    with open(os.path.join(OUT_DIR, "go.json"), "w", encoding="utf-8") as f:
        json.dump(pack, f, indent=2)
    with open(os.path.join(PACK_DIR, "go.json"), "w", encoding="utf-8") as f:
        json.dump(pack, f, indent=2)
    print("Generated go.json successfully.")

def build_linux_concepts():
    print("Building Linux Concept Pack (linux.json)...")
    pack = {
        "schema": 1,
        "pack": "linux",
        "title": "Linux",
        "version": VERSION,
        "concepts": [
            {
                "id": "linux.files", "title": "Filesystem Hierarchy & VFS", "tier": 1,
                "plain": "Linux organizes storage into a single root tree (/). VFS abstracts underlying filesystems.",
                "why": "System settings (/etc), logs (/var/log), and kernel parameters (/proc, /sys) live in predictable locations.",
                "how": ["/etc holds settings, /var/log holds logs, /proc and /sys are live kernel interfaces.", "dentry and inode structures track filesystem metadata.", "ls -la inspects files."],
                "try": "ls -la /etc | head; head /proc/cpuinfo",
                "gotchas": ["Linux filenames are strictly case-sensitive."],
                "related": ["linux.permissions", "linux.disks"],
                "check": {"q": "What virtual filesystems present live kernel state?", "a": "/proc and /sys."}
            },
            {
                "id": "linux.permissions", "title": "Permissions & POSIX Capabilities", "tier": 1,
                "plain": "File access relies on Owner/Group/Others permissions (rwx). Capabilities divide root power into ~40 bits.",
                "why": "Correct permissions prevent unauthorized access and privilege escalation.",
                "how": ["chmod sets rwx bits (r=4, w=2, x=1).", "chown changes owner/group.", "capsh inspects POSIX capabilities (e.g. CAP_NET_ADMIN)."],
                "try": "chmod 640 file; capsh --print",
                "gotchas": ["chmod 777 grants full world access, creating severe security vulnerabilities."],
                "related": ["linux.users", "linux.files"],
                "check": {"q": "Numeric value of chmod 640?", "a": "Owner read/write (6), Group read (4), Others nothing (0)."}
            },
            {
                "id": "linux.users", "title": "Users, Groups & sudo Privilege", "tier": 1,
                "plain": "Users run tasks, groups bundle users, and sudo elevates privileges securely.",
                "why": "Least privilege principles dictate running services under dedicated non-root users.",
                "how": ["Users listed in /etc/passwd; groups in /etc/group.", "visudo edits /etc/sudoers safely.", "id displays current UID/GID."],
                "try": "id; sudo -l",
                "gotchas": ["Adding a user to the docker group grants root-equivalent host access."],
                "related": ["linux.permissions"],
                "check": {"q": "Where are local user accounts defined?", "a": "/etc/passwd."}
            },
            {
                "id": "linux.processes", "title": "Processes, task_struct & Signals", "tier": 1,
                "plain": "A process is represented by task_struct in states R, S, D, Z, T. Signals send async control events.",
                "why": "Managing tasks and signals is fundamental for process lifecycle control.",
                "how": ["ps aux and top display running tasks.", "SIGTERM (15) requests clean exit; SIGKILL (9) forces immediate termination.", "Uninterruptible sleep (D-state) indicates pending disk/lock I/O."],
                "try": "ps aux --sort=-%mem | head; kill -15 <PID>",
                "gotchas": ["SIGKILL cannot be intercepted by signal handlers and leaves temporary locks behind."],
                "related": ["linux.systemd", "linux.memory"],
                "check": {"q": "Difference between SIGTERM (15) and SIGKILL (9)?", "a": "SIGTERM allows clean shutdown; SIGKILL forces immediate termination without cleanup."}
            },
            {
                "id": "linux.pipes", "title": "Pipes, Redirection & Streams", "tier": 1,
                "plain": "Processes connect standard input (0), stdout (1), and stderr (2) using shell pipes and redirects.",
                "why": "Chaining small utilities allows complex log and text processing.",
                "how": ["cmd1 | cmd2 pipes output.", "> overwrites; >> appends.", "2>&1 merges stderr into stdout."],
                "try": "journalctl -u ssh | grep -i failed | sort | uniq -c",
                "gotchas": ["Redirecting to a file being read in the same command (cmd < f > f) truncates it immediately."],
                "related": ["linux.processes"],
                "check": {"q": "What does 2>&1 do?", "a": "Redirects standard error (2) to standard output (1)."}
            },
            {
                "id": "linux.packages", "title": "Package Managers & Software Integrity", "tier": 1,
                "plain": "Package managers (apt, dnf, apk) install signed software packages with dependencies.",
                "why": "Ensures reproducible and secure software installation.",
                "how": ["apt update && apt upgrade on Debian/Ubuntu.", "dnf install on RHEL/Fedora.", "Packages verify GPG signatures."],
                "try": "apt update && apt list --upgradable",
                "gotchas": ["Piping curl directly to sudo bash executes unverified network code as root."],
                "related": ["linux.permissions"],
                "check": {"q": "Why prefer package managers over binary script installers?", "a": "They verify cryptographic signatures, manage dependencies, and support clean uninstalls."}
            },
            {
                "id": "linux.systemd", "title": "systemd, Units & Journalctl", "tier": 1,
                "plain": "systemd (PID 1) initializes systems and manages background services via declarative unit files.",
                "why": "Controls service lifecycle, boot order, socket activation, and logging.",
                "how": ["systemctl start/stop/enable/status manages units.", "enable configures service start on boot.", "journalctl -u service inspects service logs."],
                "try": "systemctl status ssh; journalctl -u ssh -n 50",
                "gotchas": ["Editing unit files requires running systemctl daemon-reload."],
                "related": ["linux.processes", "linux.boot"],
                "check": {"q": "What command reloads systemd unit configuration changes?", "a": "systemctl daemon-reload."}
            },
            {
                "id": "linux.boot", "title": "Boot Sequence: UEFI to PID 1", "tier": 2,
                "plain": "UEFI loads GRUB, GRUB loads vmlinuz and initramfs into RAM, kernel initializes and runs PID 1 (systemd).",
                "why": "Understanding boot stages helps diagnose unbootable systems.",
                "how": ["GRUB passes command line arguments (/proc/cmdline).", "initramfs loads storage drivers and switch_root mounts root RAM.", "PID 2 (kthreadd) parents kernel threads."],
                "try": "systemd-analyze critical-chain; cat /proc/cmdline",
                "gotchas": ["Syntax errors in /etc/fstab halt system boot."],
                "related": ["linux.systemd", "linux.disks"],
                "check": {"q": "What is PID 2 in Linux?", "a": "kthreadd, the parent task of all kernel threads."}
            },
            {
                "id": "linux.networking", "title": "Networking Stack, Netfilter & Sockets", "tier": 1,
                "plain": "Networking connects IP addresses and ports. Netfilter hooks inspect packets inside sk_buff buffers.",
                "why": "Network stack configuration underpins connectivity, firewalls, and containers.",
                "how": ["ip addr and ip route inspect network interfaces and routes.", "ss -tulpn lists listening ports.", "iptables/nftables manage Netfilter firewall rules."],
                "try": "ip a; ss -tulpn; dig example.com",
                "gotchas": ["'Connection refused' means no server is listening; timeout indicates dropped packets/firewall blocks."],
                "related": ["linux.containers"],
                "check": {"q": "What socket tool replaces netstat on modern Linux?", "a": "ss."}
            },
            {
                "id": "linux.ssh", "title": "SSH & Key Authentication", "tier": 1,
                "plain": "SSH provides encrypted shell access using public/private key pairs.",
                "why": "Public-key authentication secures remote server administration.",
                "how": ["ssh-keygen generates ed25519 key pairs.", "Public keys live in ~/.ssh/authorized_keys on the server.", "Permissions must be strictly 700 (~/.ssh) and 600 (private key)."],
                "try": "ssh-keygen -t ed25519; ssh user@host",
                "gotchas": ["SSH rejects private keys with loose permissions."],
                "related": ["linux.permissions"],
                "check": {"q": "Which key is placed on the remote server?", "a": "The public key."}
            },
            {
                "id": "linux.containers", "title": "Container Plumbing: Namespaces & cgroups v2", "tier": 2,
                "plain": "Containers are isolated host processes bounded by namespaces (visibility) and cgroups v2 (resource caps).",
                "why": "Containers share the host kernel while maintaining process, mount, and network isolation.",
                "how": ["Namespaces isolate Mount, PID, Net, IPC, UTS, User, Cgroup, Time.", "cgroups v2 limit CPU (cpu.max) and Memory (memory.max).", "OverlayFS layers container rootfs."],
                "try": "lsns; cat /proc/self/cgroup",
                "gotchas": ["Containers share the host kernel; kernel vulnerabilities expose all tenant containers."],
                "related": ["linux.memory", "linux.disks"],
                "check": {"q": "Difference between namespaces and cgroups?", "a": "Namespaces restrict what a process can see; cgroups restrict how much resources it can consume."}
            },
            {
                "id": "linux.memory", "title": "Memory, Page Cache, Swap & OOM Killer", "tier": 2,
                "plain": "Linux caches disk data in RAM (Page Cache). Low free RAM is normal. True RAM exhaustion triggers the OOM killer.",
                "why": "Misinterpreting memory counters causes false alarms; missing OOM kills hides crashes.",
                "how": ["Check 'available' RAM in free -h.", "Buddy Allocator & SLAB allocate physical pages and kernel objects.", "OOM Killer terminates tasks with highest oom_score under memory pressure."],
                "try": "free -h; dmesg -T | grep -i 'killed process'",
                "gotchas": ["Exit code 137 indicates a process was killed by SIGKILL, often by the OOM killer."],
                "related": ["linux.containers", "linux.processes"],
                "check": {"q": "Which column in free -h shows RAM available for applications?", "a": "available."}
            },
            {
                "id": "linux.disks", "title": "Disks, Inodes, Ext4/XFS & Block I/O", "tier": 1,
                "plain": "Disks hold filesystems (Ext4/XFS) mounted at directory paths. Each file consumes an inode.",
                "why": "Storage exhaustion or inode depletion causes server write failures.",
                "how": ["df -h shows disk space; df -i shows inode usage.", "lsblk lists block devices.", "Ext4 uses extent trees and dirty page writeback."],
                "try": "lsblk; df -h; df -i",
                "gotchas": ["'No space left on device' when df -h shows free space means inodes are exhausted (df -i)."],
                "related": ["linux.files", "linux.boot"],
                "check": {"q": "What check should be run if disk writes fail despite free disk space?", "a": "Check inode exhaustion with df -i."}
            },
            {
                "id": "linux.observability", "title": "Observability: strace, perf & eBPF", "tier": 2,
                "plain": "Linux observability spans strace (syscalls), perf (PMU sampling), and eBPF (sandboxed kernel tracing).",
                "why": "Pinpoints performance bottlenecks, latency stalls, and system calls without modifying binaries.",
                "how": ["strace traces system call frequency and latency.", "perf record -g captures call graphs.", "eBPF attaches verified bytecode to kprobes and tracepoints with zero overhead."],
                "try": "strace -c -p <PID>; perf top",
                "gotchas": ["strace introduces significant ptrace overhead (10x-100x slowdown); do not run on high-throughput production servers."],
                "related": ["linux.processes", "linux.networking"],
                "check": {"q": "Which tracing tool executes sandboxed in-kernel bytecode with near-zero overhead?", "a": "eBPF."}
            },
            {
                "id": "linux.crossplatform", "title": "Cross-Platform Command Reference", "tier": 1,
                "plain": "Command guide mapping operations across Linux (GNU), macOS (BSD), and Windows PowerShell.",
                "why": "Enables seamless multi-platform systems engineering.",
                "how": ["Linux ls -la maps to PowerShell Get-ChildItem.", "Linux grep -ri maps to Select-String.", "Linux systemctl maps to Get-Service / launchctl."],
                "try": "PowerShell: Get-Process | Where-Object CPU -gt 10",
                "gotchas": ["PowerShell ls and cat aliases accept cmdlet objects, not Unix flags."],
                "related": ["linux.files", "linux.processes"],
                "check": {"q": "What is the native PowerShell equivalent of grep?", "a": "Select-String (sls)."}
            }
        ]
    }

    with open(os.path.join(OUT_DIR, "linux.json"), "w", encoding="utf-8") as f:
        json.dump(pack, f, indent=2)
    with open(os.path.join(PACK_DIR, "linux.json"), "w", encoding="utf-8") as f:
        json.dump(pack, f, indent=2)
    print("Generated linux.json successfully.")

def main():
    build_go_handbook()
    build_linux_handbook()
    build_go_concepts()
    build_linux_concepts()
    print("All Go and Linux handbooks and concepts generated and copied successfully!")

if __name__ == "__main__":
    main()
