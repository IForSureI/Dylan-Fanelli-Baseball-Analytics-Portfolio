# The BigQuery datasets the pipeline writes, for the sandbox project (no billing). The sandbox expires tables and
# partitions at 60 days; the defaults below say so instead of leaving it implicit. dbt creates the staging,
# intermediate and marts datasets on its first run.
#   terraform init && terraform apply -var project=fanelli-baseball
terraform {
  required_version = ">= 1.6"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

variable "project" {
  type        = string
  description = "GCP project ID (the pipeline reads the same value from GCP_PROJECT)"
}

variable "location" {
  type    = string
  default = "US"
}

variable "dataset_prefix" {
  type    = string
  default = "statcast" # BQ_DATASET
}

locals {
  sixty_days_ms = 60 * 24 * 60 * 60 * 1000
}

provider "google" {
  project = var.project
}

resource "google_bigquery_dataset" "raw" {
  dataset_id                      = "${var.dataset_prefix}_raw"
  location                        = var.location
  description                     = "Statcast as Savant published it, one partition per game date (text columns)."
  default_partition_expiration_ms = local.sixty_days_ms
}

resource "google_bigquery_dataset" "pipeline" {
  dataset_id                      = "${var.dataset_prefix}_pipeline"
  location                        = var.location
  description                     = "The pipeline's run log."
  default_partition_expiration_ms = local.sixty_days_ms
}
