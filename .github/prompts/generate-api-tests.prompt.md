---
description: Generate backend API tests for Seen.
---

Generate API tests for:

Endpoint or feature: ${input:target}

Include tests for:

1. Authenticated success
2. Unauthenticated rejection
3. Cross-user rejection
4. Validation error
5. Delete/update if applicable
6. Sensitive data exposure checks if applicable

Use pytest and DRF API client patterns.
