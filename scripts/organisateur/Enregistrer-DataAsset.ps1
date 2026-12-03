#Requires -Version 7.2
<#
.SYNOPSIS
    Enregistre le CSV or partagé comme data asset Azure ML uri_file, à version explicite, avec son empreinte.

.DESCRIPTION
    Calcule l'empreinte SHA-256 du fichier, vérifie qu'elle correspond à data/provenance.md, puis appelle
    az ml data create. Aucun identifiant d'environnement n'est écrit dans le dépôt.
    À valider en répétition (G11) : extension az ml et droits sur l'espace de travail.

.EXAMPLE
    ./Enregistrer-DataAsset.ps1 -GroupeRessources <groupe> -EspaceTravail <espace> -Version 1 -WhatIf
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [string] $GroupeRessources,

    [Parameter(Mandatory)]
    [string] $EspaceTravail,

    [ValidateRange(1, 999)]
    [int] $Version = 1,

    [string] $Nom = 'gold_urgence',

    [string] $Fichier = (Join-Path $PSScriptRoot '..\..\lab\solution\f4\gold_urgence.csv')
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$chemin = (Resolve-Path -Path $Fichier).Path
$empreinte = (Get-FileHash -Path $chemin -Algorithm SHA256).Hash.ToLowerInvariant()
$provenance = Join-Path $PSScriptRoot '..\..\data\provenance.md'
if (-not (Select-String -Path $provenance -SimpleMatch $empreinte -Quiet)) {
    throw "Empreinte $empreinte absente de data/provenance.md : régénérer les points de contrôle."
}

if ($PSCmdlet.ShouldProcess("$Nom version $Version", "Enregistrer le data asset dans $EspaceTravail")) {
    az ml data create `
        --name $Nom `
        --version $Version `
        --type uri_file `
        --path $chemin `
        --description "Or synthétique de l'atelier 2, sha256=$empreinte" `
        --tags "sha256=$empreinte" 'source=urgence_synth' `
        --resource-group $GroupeRessources `
        --workspace-name $EspaceTravail `
        --output none
    if ($LASTEXITCODE -ne 0) {
        throw 'az ml data create a échoué.'
    }
}

[pscustomobject]@{ Nom = $Nom; Version = $Version; Sha256 = $empreinte }
