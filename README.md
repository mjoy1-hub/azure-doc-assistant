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
