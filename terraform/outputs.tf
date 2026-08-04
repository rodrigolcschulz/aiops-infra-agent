output "demo_mode" {
  value       = var.enable_resources ? "resources-enabled" : "plan-only-no-cost"
  description = "Indicates whether resources are enabled in this plan"
}
