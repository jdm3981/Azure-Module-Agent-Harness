---
name: private-endpoint
description: Connect an Azure service privately with a private endpoint and private DNS. Use when a service must not be reachable from the public internet.
metadata:
  owner: jdm3981
  tags: networking, private link, dns, vnet, public access
---
Three parts are needed. Missing any one gives a deployment that succeeds and does not work.

1. **Endpoint** in a subnet, with the right `groupId` for the sub-resource. Storage has one endpoint per sub-resource, such as `blob` or `file`.
2. **Private DNS zone** with the exact name for that sub-resource, such as `privatelink.blob.core.windows.net`, linked to the virtual network. Names are listed at https://learn.microsoft.com/azure/private-link/private-endpoint-dns.
3. **DNS zone group** on the endpoint, which creates and removes the record.

Then turn off public network access on the service itself. The endpoint alone does not do that.

**Design:** many organisations keep private DNS zones in a central subscription. Let the caller pass existing zone ids, and create zones only when none are given.

**Tests:** a public request is refused; from inside the network, the service's normal name resolves to a private address. A pipeline's hosted runner is on the public internet, so the second test needs something running inside the network.

**Cost:** endpoints are charged by the hour and by data. Destroy them after each test.
