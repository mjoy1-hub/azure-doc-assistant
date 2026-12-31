# Azure doc assistant

A small FastAPI service on Azure, built to practise CI, deployment and rollback. It will answer questions over engineering PDFs; so far it only has a health check.

## Run it

Needs [uv](https://docs.astral.sh/uv/).

```shell
uv run pytest
uv run uvicorn main:app --reload
```

Then open http://localhost:8000/health.

## Azure setup so far

```shell
az group create --name rg-docassist --location uksouth
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.ContainerRegistry
az provider register --namespace Microsoft.OperationalInsights
az provider register --namespace Microsoft.ManagedIdentity
```

Image store, and a passwordless identity that lets GitHub push to it from `main` only (PowerShell):

```powershell
az acr create --name acrdocassistmjoy1 --resource-group rg-docassist --location uksouth --sku Basic --admin-enabled false
az identity create --name id-docassist-github --resource-group rg-docassist --location uksouth
az identity federated-credential create --name github-main --identity-name id-docassist-github --resource-group rg-docassist --issuer "https://token.actions.githubusercontent.com" --subject "repo:mjoy1-hub@182087407/azure-doc-assistant@1518023703:ref:refs/heads/main" --audiences "api://AzureADTokenExchange"

$principalId = az identity show --name id-docassist-github --resource-group rg-docassist --query principalId -o tsv
$acrId = az acr show --name acrdocassistmjoy1 --query id -o tsv
az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role AcrPush --scope $acrId

gh variable set AZURE_CLIENT_ID --body (az identity show --name id-docassist-github --resource-group rg-docassist --query clientId -o tsv)
gh variable set AZURE_TENANT_ID --body (az account show --query tenantId -o tsv)
gh variable set AZURE_SUBSCRIPTION_ID --body (az account show --query id -o tsv)
```
