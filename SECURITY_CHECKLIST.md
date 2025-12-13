# Security Checklist (MCP servers)

1. Input validation: validate all arguments and resource URIs.
2. Authentication: require JWT/OAuth for remote clients.
3. Authorization: fine-grained ACLs per tool/resource.
4. Transport security: prefer TLS for network transports.
5. Secrets management: never store secrets in code; use env or vault.
6. Rate limiting: protect expensive tools with rate limits.
7. Audit logging: record calls, actors, timestamps in append-only logs.
8. Dependency updates: monitor and patch CVEs.
9. Container hardening: minimal base images, non-root user.
10. Pen tests: fuzz the protocol, malformed messages, and timeouts.
