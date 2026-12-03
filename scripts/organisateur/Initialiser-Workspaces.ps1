#Requires -Version 7.2
<#
.SYNOPSIS
    Crée un workspace Fabric par binôme, l'affecte à la capacité et ajoute les membres comme Contributor.

.DESCRIPTION
    Utilise l'API REST Fabric avec un jeton obtenu par az account get-access-token ; le jeton n'est jamais affiché.
    Le fichier de binômes est un CSV local hors dépôt avec les colonnes Binome, ObjectId (une ligne par membre).
    À valider (G6) : droits de l'organisateur, quotas de capacité et noms d'API avec la version figée.

.EXAMPLE
    ./Initialiser-Workspaces.ps1 -FichierBinomes ./binomes.local.csv -CapaciteId <GUID> -Prefixe atelier2 -WhatIf
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [ValidateScript({ Test-Path $_ -PathType Leaf })]
    [string] $FichierBinomes,

    [Parameter(Mandatory)]
    [guid] $CapaciteId,

    [ValidatePattern('^[a-z0-9-]{3,20}$')]
    [string] $Prefixe = 'atelier2'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$apiRoot = 'https://api.fabric.microsoft.com/v1'

function Get-FabricHeaders {
    $token = az account get-access-token --resource 'https://api.fabric.microsoft.com' --query accessToken -o tsv
    if ($LASTEXITCODE -ne 0 -or -not $token) {
        throw 'Jeton Fabric introuvable : exécuter az login avec le compte organisateur.'
    }
    @{ Authorization = "Bearer $token"; 'Content-Type' = 'application/json' }
}

$membres = Import-Csv -Path $FichierBinomes
foreach ($colonne in 'Binome', 'ObjectId') {
    if ($colonne -notin $membres[0].PSObject.Properties.Name) {
        throw "Colonne $colonne absente du fichier de binômes."
    }
}

$headers = Get-FabricHeaders
$existants = (Invoke-RestMethod -Method Get -Uri "$apiRoot/workspaces" -Headers $headers).value

foreach ($groupe in $membres | Group-Object -Property Binome) {
    $nom = '{0}-{1}' -f $Prefixe, $groupe.Name
    $workspace = $existants | Where-Object displayName -EQ $nom | Select-Object -First 1

    if (-not $workspace) {
        if ($PSCmdlet.ShouldProcess($nom, 'Créer le workspace Fabric')) {
            $corps = @{ displayName = $nom; description = "Atelier 2, binôme $($groupe.Name)" } | ConvertTo-Json
            $workspace = Invoke-RestMethod -Method Post -Uri "$apiRoot/workspaces" -Headers $headers -Body $corps
        }
        else {
            continue
        }
    }

    if ($PSCmdlet.ShouldProcess($nom, "Affecter la capacité $CapaciteId")) {
        $corps = @{ capacityId = "$CapaciteId" } | ConvertTo-Json
        Invoke-RestMethod -Method Post -Uri "$apiRoot/workspaces/$($workspace.id)/assignToCapacity" -Headers $headers -Body $corps | Out-Null
    }

    foreach ($membre in $groupe.Group) {
        if ($PSCmdlet.ShouldProcess($nom, "Ajouter le membre $($membre.ObjectId) comme Contributor")) {
            $corps = @{ principal = @{ id = $membre.ObjectId; type = 'User' }; role = 'Contributor' } | ConvertTo-Json
            try {
                Invoke-RestMethod -Method Post -Uri "$apiRoot/workspaces/$($workspace.id)/roleAssignments" -Headers $headers -Body $corps | Out-Null
            }
            catch {
                Write-Warning "Membre non ajouté à $nom : $($_.Exception.Message)"
            }
        }
    }

    [pscustomobject]@{ Binome = $groupe.Name; Workspace = $nom; WorkspaceId = $workspace.id }
}
