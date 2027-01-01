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

Logs, the app's own identity (it can only pull images), and the app itself, using an image the pipeline has already pushed:

```powershell
az monitor log-analytics workspace create --workspace-name log-docassist --resource-group rg-docassist --location uksouth
$logId = az monitor log-analytics workspace show --workspace-name log-docassist --resource-group rg-docassist --query customerId -o tsv
$logKey = az monitor log-analytics workspace get-shared-keys --workspace-name log-docassist --resource-group rg-docassist --query primarySharedKey -o tsv

az identity create --name id-docassist-app --resource-group rg-docassist --location uksouth
$appIdentity = az identity show --name id-docassist-app --resource-group rg-docassist --query id -o tsv
$appPrincipal = az identity show --name id-docassist-app --resource-group rg-docassist --query principalId -o tsv
az role assignment create --assignee-object-id $appPrincipal --assignee-principal-type ServicePrincipal --role AcrPull --scope $acrId

az containerapp env create --name cae-docassist --resource-group rg-docassist --location uksouth --logs-destination log-analytics --logs-workspace-id $logId --logs-workspace-key $logKey
$sha = git rev-parse HEAD
az containerapp create --name ca-docassist --resource-group rg-docassist --environment cae-docassist --image "acrdocassistmjoy1.azurecr.io/docassist:$sha" --registry-server acrdocassistmjoy1.azurecr.io --user-assigned $appIdentity --registry-identity $appIdentity --ingress external --target-port 8000 --min-replicas 0 --max-replicas 1 --cpu 0.25 --memory 0.5Gi
```

Let GitHub deploy the app:

```powershell
$groupId = az group show --name rg-docassist --query id -o tsv
az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role "Container Apps Contributor" --scope $groupId
az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role "Managed Identity Operator" --scope $appIdentity
```

Keep several versions running, and pin visitors to the current one so a new version gets none until the pipeline has checked it:

```powershell
az containerapp revision set-mode --name ca-docassist --resource-group rg-docassist --mode multiple
$current = az containerapp show --name ca-docassist --resource-group rg-docassist --query properties.latestReadyRevisionName -o tsv
az containerapp ingress traffic set --name ca-docassist --resource-group rg-docassist --revision-weight "$current=100"
```

## Roll back

Find the last good version, then send visitors to it:

```powershell
az containerapp revision list --name ca-docassist --resource-group rg-docassist --query "[].{name:name, traffic:properties.trafficWeight, image:properties.template.containers[0].image}" -o table
az containerapp ingress traffic set --name ca-docassist --resource-group rg-docassist --revision-weight "<revision name>=100"
```

Then revert the bad commit on `main`, or the next merge will ship it again.
