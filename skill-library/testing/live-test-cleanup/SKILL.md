---
name: live-test-cleanup
description: Deploy test resources to Azure safely and make sure they are removed. Use when running or designing live tests, or when resources are left behind.
metadata:
  owner: jdm3981
  tags: e2e, destroy, orphaned, resource group, cost, tags, teardown
---
1. Give each run its own resource group, named with the use case, language and run id. Tag it `harness=true` and `expires=<UTC time>`.
2. Deploy, check every live criterion, then deploy again and confirm nothing changes.
3. Clean up in a step that runs even if a test failed or the job was cancelled.
4. Confirm the group is gone. Record that in the evidence.

**What outlives its resource group:** Key Vault, Cognitive Services and API Management keep soft-deleted copies that hold the name. Role assignments and policies made at subscription scope also stay. Remove them explicitly.

**Safety net:** a scheduled job deletes groups tagged `harness=true` whose `expires` time has passed. It must match both tags, and never delete by name alone. An Azure budget only sends alerts; it does not stop spending.
