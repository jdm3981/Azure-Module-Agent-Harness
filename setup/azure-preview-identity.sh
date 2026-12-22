#!/usr/bin/env bash
# Create the identity that pipelines use to read, and only read, the Azure test subscription.
# No password or key is created. Safe to run again.
#
#   bash setup/azure-preview-identity.sh <subscription id>
set -euo pipefail

APP_NAME="azure-module-harness-preview"
# The token's subject, with the owner and repository ids GitHub adds for repositories created since July 2026.
REPOSITORY="repo:jdm3981@47335428/Azure-Module-Agent-Harness@1507428386"

if [[ $# -ne 1 ]]; then
  echo "Usage: bash setup/azure-preview-identity.sh <subscription id>" >&2
  echo "Your subscriptions:" >&2
  az account list --query "[].{name:name, id:id}" -o table >&2
  exit 2
fi

subscription=$1
name=$(az account show --subscription "$subscription" --query name -o tsv)
tenant=$(az account show --subscription "$subscription" --query tenantId -o tsv)

read -r -p "Give '$APP_NAME' read-only access to '$name'? [y/N] " answer
[[ $answer == [yY] ]] || { echo "Nothing changed."; exit 1; }

# Work in the subscription's own directory, in case the account can reach several.
az account set --subscription "$subscription"

client=$(az ad app list --display-name "$APP_NAME" --query "[?displayName=='$APP_NAME'].appId | [0]" -o tsv)
if [[ -z $client ]]; then
  client=$(az ad app create --display-name "$APP_NAME" --sign-in-audience AzureADMyOrg --query appId -o tsv)
fi

principal=$(az ad sp list --filter "appId eq '$client'" --query "[0].id" -o tsv)
if [[ -z $principal ]]; then
  principal=$(az ad sp create --id "$client" --query id -o tsv)
fi

trust() {
  local credential=$1 subject="$REPOSITORY:$2" current
  current=$(az ad app federated-credential list --id "$client" --query "[?name=='$credential'].subject | [0]" -o tsv)
  [[ $current == "$subject" ]] && return
  local action=(create)
  [[ -n $current ]] && action=(update --federated-credential-id "$credential")
  az ad app federated-credential "${action[@]}" --id "$client" --output none --parameters "{
    \"name\": \"$credential\",
    \"issuer\": \"https://token.actions.githubusercontent.com\",
    \"subject\": \"$subject\",
    \"audiences\": [\"api://AzureADTokenExchange\"]
  }"
}
trust github-pull-request "pull_request"
trust github-main "ref:refs/heads/main"

az role assignment create --assignee-object-id "$principal" --assignee-principal-type ServicePrincipal \
  --role Reader --scope "/subscriptions/$subscription" --output none

cat <<EOF

Done. Add these as repository secrets at
https://github.com/jdm3981/Azure-Module-Agent-Harness/settings/secrets/actions

AZURE_PREVIEW_CLIENT_ID  $client
AZURE_TENANT_ID          $tenant
AZURE_SUBSCRIPTION_ID    $subscription
EOF
