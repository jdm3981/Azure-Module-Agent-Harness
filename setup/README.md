# Azure setup

Done once, by someone who owns the test subscription and can register applications in its Microsoft Entra directory.

## Read-only sign-in

1. Set a budget on the subscription first, under **Cost Management > Budgets** in the [Azure portal](https://portal.azure.com). $25 a month with an email alert is enough for the prototype. It warns you; it does not stop spending.
2. Open [Azure Cloud Shell](https://shell.azure.com) and choose Bash.
3. Read `azure-preview-identity.sh`, then run it. With no id, it lists your subscriptions.

   ```
   git clone https://github.com/jdm3981/Azure-Module-Agent-Harness
   cd Azure-Module-Agent-Harness
   bash setup/azure-preview-identity.sh
   bash setup/azure-preview-identity.sh <subscription id>
   ```

4. Add the three values it prints as [repository secrets](https://github.com/jdm3981/Azure-Module-Agent-Harness/settings/secrets/actions). They are ids rather than passwords. Secrets keep them out of public logs.
5. Re-run the **Azure read-only check** on the pull request.

The identity can read the subscription and nothing else. The one that can deploy comes with the live tests, behind an approval step.

**To undo it,** delete the `azure-module-harness-preview` app registration in Entra ID, then remove its leftover Reader entry under the subscription's **Access control (IAM)**.
