# Reconnaissance

## Identify the stack from evidence
| Look for | Examples |
| - | - |
| Manifests and lockfiles | package.json, pyproject.toml, requirements*.txt, pom.xml, build.gradle*, go.mod, Cargo.toml, composer.json, Gemfile, *.csproj, Package.swift, CMakeLists.txt, conanfile, pubspec.yaml, mix.exs |
| Entry points | main functions, server bootstrap, route tables, controller directories, serverless config, Procfile, Docker CMD |
| Contracts | OpenAPI, GraphQL SDL, .proto, AsyncAPI |
| Data | migrations, ORM models, schema files, access rules (RLS, Firebase rules) |
| Operations | Dockerfile, compose, k8s, Helm, Terraform, CloudFormation, CI workflows, proxy config |

## Find sources, sinks and guards
Search for concepts using the stack's own names.
- **Sources:** path, query, body, header, cookie, upload, socket message, webhook, queue payload, file content, third-party response, model output.
- **Sinks:** raw query, process spawn, eval, template compile, deserializer, file path, outbound URL, redirect, HTML insertion, reflection or dynamic import.
- **Guards:** auth middleware, policy classes, decorators, annotations, filters, interceptors, database policies.

## Entry point inventory
| Method and path or event | Handler (file:line) | Authn | Role or ownership check | Input validation | Rate limit | Sensitive data |
| - | - | - | - | - | - | - |

Fill every row you inspect. Mark unknown cells "not checked", never "none".

## Large repositories
Order work by risk: internet-facing and unauthenticated code, authentication and authorization, money and personal data, uploads and outbound requests, admin, deployment secrets, then the rest. In a monorepo, inventory every service and state which were reviewed in depth. Vendored, generated and minified code is listed as not reviewed unless the application modified it or it is on a reachable risk path.
