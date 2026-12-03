#Requires -Version 7.2
<#
.SYNOPSIS
    Inventorie puis supprime les seuls workspaces Fabric des binômes et annule les jobs Azure ML en cours.

.DESCRIPTION
    Ne touche qu'aux workspaces dont le nom commence par le préfixe suivi d'un tiret. Utiliser -WhatIf pour
    l'inventaire seul. Les jobs Azure ML sont annulés, jamais supprimés.
    À valider (G6) : droits d'administration des workspaces et de l'espace de travail Azure ML.

.EXAMPLE
    ./Nettoyer.ps1 -Prefixe atelier2 -WhatIf
    ./Nettoyer.ps1 -Prefixe atelier2 -GroupeRessources <groupe> -EspaceTravail <espace> -Confirm
#>
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param(
    [ValidatePattern('^[a-z0-9-]{3,20}$')]
    [string] $Prefixe = 'atelier2',

    [string] $GroupeRessources,

    [string] $EspaceTravail
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$apiRoot = 'https://api.fabric.microsoft.com/v1'
$token = az account get-access-token --resource 'https://api.fabric.microsoft.com' --query accessToken -o tsv
if ($LASTEXITCODE -ne 0 -or -not $token) {
    throw 'Jeton Fabric introuvable : exécuter az login avec le compte organisateur.'
}
$headers = @{ Authorization = "Bearer $token" }

$cibles = (Invoke-RestMethod -Method Get -Uri "$apiRoot/workspaces" -Headers $headers).value |
    Where-Object { $_.displayName -like "$Prefixe-*" }

foreach ($workspace in $cibles) {
    if ($PSCmdlet.ShouldProcess($workspace.displayName, 'Supprimer le workspace Fabric')) {
        Invoke-RestMethod -Method Delete -Uri "$apiRoot/workspaces/$($workspace.id)" -Headers $headers | Out-Null
    }
    [pscustomobject]@{ Type = 'Workspace'; Nom = $workspace.displayName }
}

if ($GroupeRessources -and $EspaceTravail) {
    $jobs = az ml job list --resource-group $GroupeRessources --workspace-name $EspaceTravail --output json | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0) {
        throw 'az ml job list a échoué.'
    }
    foreach ($job in $jobs | Where-Object { $_.status -in 'Queued', 'Preparing', 'Starting', 'Running', 'NotStarted' }) {
        if ($PSCmdlet.ShouldProcess($job.name, 'Annuler le job Azure ML')) {
            az ml job cancel --name $job.name --resource-group $GroupeRessources --workspace-name $EspaceTravail --output none
        }
        [pscustomobject]@{ Type = 'Job'; Nom = $job.name }
    }
}
